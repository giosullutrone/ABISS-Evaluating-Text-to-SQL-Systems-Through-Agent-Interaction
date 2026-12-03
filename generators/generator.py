"""Question generation (Phases 1 and 2) and the validation pipeline that filters the generated questions."""
from dataset_dataclasses.question import (
    Question, QuestionUnanswerable, QuestionStyle, QuestionDifficulty, is_ambiguous, is_answerable, is_unanswerable, EXPECTED_GROUP_SIZE, hidden_knowledge_of,
)
from dataset_dataclasses.council_tracking import (
    GenerationAnswerRecord, GenerationTrackingReport, answer_try_records, StageResult,
)
from collections.abc import Callable
from categories.category import Category
from db_datasets.db_dataset import DBDataset
from models.model import Model
from hashlib import sha256
import logging
import os
from typing import Any
from utils.run_records import input_hashes
from generators.prompts.generator_prompt import get_generation_prompt
from utils.prompt_utils import SCHEMA_ROWS
from generators.prompts.sql_prompt import SQLGenerationResponse, get_sql_generation_prompt
from generators.checkpoint import has_checkpoint, load_checkpoint, load_manifest, prepare_run_folder, save_checkpoint
from generators.sql_difficulty import classify_sql_difficulty
from pydantic import BaseModel
from validators.placeholder_check import PlaceholderCheck
from validators.sql_executability import MAX_REFERENCE_COLUMNS, SQLExecutability
from validators.gt_satisfaction import GTSatisfaction
from validators.duplicate_removal import DuplicateRemoval
from validators.unsolvability_verification import UnsolvabilityVerification
from validators.category_consistency import CategoryConsistency
from validators.style_conformance import StyleConformance
from validators.feedback_quality_check import FeedbackQualityCheck
from validators.evidence_necessity import EvidenceNecessity
from validators.category_conformance import CategoryConformance
from validators.information_sufficiency import InformationSufficiency
from validators.ambiguity_groups import drop_incomplete_groups
from validators.validator import Validator
from utils.model_configs import model_folder_name

logger = logging.getLogger(__name__)


def model_tag(model: Model) -> str:
    """Return the model's folder name, used in checkpoint labels and as generator_model.

    It is the folder-name rule by which the validators find a question's writer among the
    council models (validators.validator.writer_flags).
    """
    return model_folder_name(model.model_name)


def answer_hash(model_name: str, seed: int, category: Category, db_id: str,
                style: QuestionStyle, difficulty: QuestionDifficulty, sample_index: int) -> str:
    """Return a stable hash of one Phase 1 answer, the base of its questions' ids.

    The hash covers everything that identifies the answer: model, seed, recipe (category,
    database, style, requested difficulty) and sample index. It is the same when a run is
    resumed, and differs between models, samples and rounds with other seeds. model_name is
    the path given with --model_names, so the same run with the models in another folder
    gives other ids: the published ids hash the model paths of the paper's machine. The answer's
    ambiguity group id is "amb_<hash>", and the question_id of its j-th question is
    "q_<hash>_<j>", so the two meanings of an ambiguous question share the group id
    and have distinct question ids.
    """
    key = "\0".join([model_name, str(seed), category.__class__.__name__, db_id,
                     style.value, difficulty.value, str(sample_index)])
    return sha256(key.encode("utf-8")).hexdigest()[:16]


def quantization(model: Model) -> str | None:
    """Return the quantization of a model's vLLM engine, or None for a model without engine
    settings, such as one behind an API."""
    return (getattr(model, "model_kwargs", None) or {}).get("quantization")


def any_required_text_empty(response: BaseModel) -> bool:
    """Return True when a required text field of a generated output is empty or only whitespace.

    Such an output is an empty answer, a model error that is sampled again and stops the
    run after MAX_TRIES tries. One empty required text is enough, so an empty
    question, evidence, hidden knowledge, feedback or SQL never reaches validation. The
    rule reads the fields from the output's own class, so it covers every category and the
    SQL writers. Optional fields do not count: an empty unrelated evidence of Answerable
    With Evidence is treated as missing instead.
    """
    texts = [getattr(response, name) for name, field_info in type(response).model_fields.items()
             if field_info.is_required() and isinstance(getattr(response, name), str)]
    return any(not text.strip() for text in texts)


def has_evidence(question: Question) -> bool:
    """Whether the question is answerable and comes with evidence, which Stage 5 checks."""
    return is_answerable(question) and bool(question.evidence)


Route = Callable[[Question], bool]


class Generator:
    """The generation pipeline: the writers write candidate questions and their references, and
    the council validates them through the steps of validation_steps.

    run() records the run settings, generates and validates; each step writes a checkpoint, so a
    stopped run resumes after its last finished step.
    """

    def __init__(self,
                 db: DBDataset,
                 writer_models: list[Model],
                 council_models: list[Model],
                 competitor_categories: list[Category],
                 n_samples: int,
                 seed: int,
                 intermediate_results_folder: str | None,
                 attempt_info: dict[str, Any] | None = None,
                 decoding_settings: dict[str, Any] | None = None,
                 schema_rows: int = SCHEMA_ROWS,
                 max_reference_columns: int = MAX_REFERENCE_COLUMNS) -> None:
        """
        Args:
            db: The databases, with the scoring limit as their time limit. Stage 2 runs
                reference SQL with REFERENCE_SQL_TIME_LIMIT_SECONDS.
            writer_models: The models that write the candidates (Phase 1) and their references
                (Phase 2), each with its sampling values of the writer's role.
            council_models: The models that validate the candidates, with the sampling values
                of the validator's role. In the paper they are the writers themselves.
            competitor_categories: The competitor categories of Stage 9 (category consistency).
            n_samples: The candidates that each writer writes per recipe.
            intermediate_results_folder: The folder of the checkpoints and of the run manifest,
                or None for a run that keeps neither and cannot resume.
            seed: The base seed of every model's sampling in this run, also part
                of the question ids and the ambiguity group ids. Sample i of a request's
                first try samples with this seed + i, and its retry r after a model error
                with this seed + r * n + i (see Model.answer_batch).
                Stage 6's challengers add SUFFICIENCY_SEED_OFFSET to it, when the model has a seed.
            attempt_info: The environment of this attempt (code, libraries and hardware),
                recorded in the run manifest of the intermediate folder.
            decoding_settings: The decoding settings that the models' sampling values do not
                show, for the run settings: the copy allowance and, for a council behind an
                API, its backend settings.
            schema_rows: Sample rows per table in every prompt of this run that shows the schema:
                the writers', the challengers' and the judges' (SCHEMA_ROWS, the paper's 5, by default).
            max_reference_columns: The most columns that Stage 2 lets a reference return
                (MAX_REFERENCE_COLUMNS, the paper's 25, by default).
        """
        self.db: DBDataset = db
        self.writer_models: list[Model] = writer_models
        self.council_models: list[Model] = council_models
        self.competitor_categories: list[Category] = competitor_categories
        self.n_samples: int = n_samples
        self.seed: int = seed
        self.intermediate_results_folder = intermediate_results_folder
        self.attempt_info: dict[str, Any] | None = attempt_info
        self.decoding_settings: dict[str, Any] | None = decoding_settings
        self.schema_rows: int = schema_rows
        self.max_reference_columns: int = max_reference_columns

        # The validation steps in order, as (validator, question types that it checks); a step with
        # no types checks every question
        steps: list[tuple[Validator, tuple[Route, ...]]] = [
            # Template copies are removed before Stage 1
            (PlaceholderCheck(), ()),
            # Stage 1
            (DuplicateRemoval(), ()),
            # Stage 2: each reference runs and returns values, and the meanings of
            # each ambiguous question have references that EX tells apart
            (SQLExecutability(db, max_reference_columns), (is_ambiguous, is_answerable)),
            # Stage 3
            (CategoryConformance(db, council_models, schema_rows), ()),
            # Stage 4
            (GTSatisfaction(db, council_models, schema_rows), (is_ambiguous, is_answerable)),
            # Stage 5
            (EvidenceNecessity(db, council_models, schema_rows), (has_evidence,)),
            # Stage 6: with the withheld information, a council model other than the
            # writer reaches the reference of every solvable question
            (InformationSufficiency(db, council_models, schema_rows), (is_ambiguous, is_answerable)),
            # Stage 7
            (UnsolvabilityVerification(db, council_models, schema_rows), (is_unanswerable,)),
            # Stage 8
            (FeedbackQualityCheck(db, council_models, schema_rows), (is_unanswerable,)),
            # Stage 9
            (CategoryConsistency(db, council_models, competitor_categories, schema_rows),
             (is_ambiguous, is_unanswerable)),
            # Stage 10
            (StyleConformance(db, council_models, schema_rows), ()),
        ]
        # Each step's checkpoint is intermediate_after_<stage_name>.json in the intermediate folder
        self.validation_steps: list[tuple[Validator, str, tuple[Route, ...]]] = [
            (validator, f"after_{validator.stage_name}", routes) for validator, routes in steps]

    def run_settings(self, db_ids: list[str], categories: list[Category], styles: list[QuestionStyle],
                     difficulties: list[QuestionDifficulty]) -> dict:
        """Return the settings that a resumed run must share with the original run.

        They are the values of the options that change the questions, and the hashes of the
        data and the models. The model paths as given and the absolute database root are part
        of the settings, so a resume needs the same paths. Engine settings such as the GPU memory
        share or tensor parallelism are left out, so a run can resume on other hardware with the
        same paths; they are recorded with each attempt in the run manifest and in the usage
        log. Quantization is the exception, because it changes the models' outputs. Each model's
        sampling values are its resolved free-step settings with the role's budget, the base seed
        and the number of samples; with the copy allowance in the decoding settings they make up
        the decoding of the run.
        """
        model_names = list(dict.fromkeys([m.model_name for m in self.writer_models] + [m.model_name for m in self.council_models]))
        hashes = input_hashes(self.db, list(db_ids), model_names)
        return {
            "db_name": self.db.db_name,
            "db_root_path": os.path.abspath(self.db.db_root_path),
            "db_ids": list(db_ids),
            "database_sha256": hashes["database_sha256"],
            "column_descriptions_sha256": hashes["column_descriptions_sha256"],
            "categories": [c.__class__.__name__ for c in categories],
            "styles": [s.value for s in styles],
            "difficulties": [d.value for d in difficulties],
            "validation_categories": [c.__class__.__name__ for c in self.competitor_categories],
            "generator_models": [m.model_name for m in self.writer_models],
            "generator_sampling": [m.sampling_kwargs for m in self.writer_models],
            "validator_models": [m.model_name for m in self.council_models],
            "validator_sampling": [m.sampling_kwargs for m in self.council_models],
            "generator_quantization": [quantization(m) for m in self.writer_models],
            "validator_quantization": [quantization(m) for m in self.council_models],
            "model_files_sha256": hashes["model_files_sha256"],
            "n_samples": self.n_samples,
            "seed": self.seed,
            "decoding": self.decoding_settings,
            "schema_rows": self.schema_rows,
            "max_reference_columns": self.max_reference_columns,
        }

    def start_run(self, settings: dict, resume: bool) -> None:
        """Record the run settings and this attempt's environment in the intermediate folder,
        or check the settings before a resume."""
        if self.intermediate_results_folder is None:
            logger.warning("No intermediate results folder: this run records neither its settings "
                           "nor its environment, and it cannot resume.")
            return
        prepare_run_folder(self.intermediate_results_folder, settings, resume, attempt_info=self.attempt_info)

    def _save(self, questions: list[Question], label: str, tracking: list[StageResult],
              generation_answers: list[GenerationAnswerRecord] | None = None) -> None:
        if self.intermediate_results_folder is not None:
            save_checkpoint(self.intermediate_results_folder, label, questions, tracking, generation_answers)

    def _load(self, label: str) -> tuple[list[Question], list[StageResult], list[GenerationAnswerRecord]] | None:
        if self.intermediate_results_folder is None:
            return None
        return load_checkpoint(self.intermediate_results_folder, label)

    def run_manifest(self) -> dict[str, Any] | None:
        """Return the run manifest of the intermediate folder (settings and attempts), or None for a run without one."""
        if self.intermediate_results_folder is None:
            return None
        return load_manifest(self.intermediate_results_folder)

    def write_questions(self, model: Model, db_ids: list[str], categories: list[Category], styles: list[QuestionStyle],
                        difficulties: list[QuestionDifficulty]) -> tuple[list[Question], list[GenerationAnswerRecord]]:
        """Phase 1: the model's questions, without SQL, and one record per sample.

        Phase 1 and Phase 2 are council calls: an answer whose copy fails, or that has an
        empty required text (see any_required_text_empty), is sampled again, and an answer
        without a valid try after MAX_TRIES tries stops the run. An over-long request stops the run
        too. So every request gives its questions, and no question is lost here. Each question
        gets its question_id (see answer_hash). The model stays loaded for Phase 2 (write_sql),
        which closes it.
        """
        questions: list[Question] = []
        generation_answers: list[GenerationAnswerRecord] = []
        tag = model_tag(model)

        # --- Phase 1: Question-only generation (no SQL) ---
        prompts: list[str] = []
        constraints: list[type[BaseModel]] = []
        metadata: list[tuple[Category, str, QuestionStyle, QuestionDifficulty]] = []

        for category in categories:
            for db_id in db_ids:
                for style in styles:
                    for difficulty in difficulties:
                        prompt = get_generation_prompt(
                            db=self.db,
                            category=category,
                            db_id=db_id,
                            question_style=style,
                            question_difficulty=difficulty,
                            schema_rows=self.schema_rows,
                        )
                        prompts.append(prompt)
                        constraints.append(category.get_output())
                        metadata.append((category, db_id, style, difficulty))

        # A recipe listed twice, such as a category given twice on the command line, would
        # give two answers the same question_id and ambiguity group id
        recipes = [(category.__class__.__name__, db_id, style, difficulty) for category, db_id, style, difficulty in metadata]
        if len(set(recipes)) != len(recipes):
            raise ValueError("A generation recipe repeats: a category, database, style or difficulty is listed twice.")

        with model.log_tag("question_generation"):
            model.init()
            results = model.generate_batch_with_retries(prompts, constraints, is_empty=any_required_text_empty)

        # Convert answers into Question instances (sql=None for answerable/ambiguous)
        if len(results) != len(prompts) * self.n_samples:
            raise RuntimeError(f"Phase 1: expected {len(prompts) * self.n_samples} answers "
                               f"({len(prompts)} prompts times {self.n_samples} samples), got {len(results)}.")
        for idx, result in enumerate(results):
            category, db_id, style, difficulty = metadata[idx // self.n_samples]
            generated = category.get_question(db_id, result.response, style, difficulty)
            key = answer_hash(model.model_name, self.seed, category, db_id, style, difficulty,
                              sample_index=idx % self.n_samples)
            # The meanings of one ambiguous question share a group id
            group_id: str | None = None
            if not category.is_answerable() and category.is_solvable():
                if len(generated) != EXPECTED_GROUP_SIZE:
                    raise RuntimeError(f"{category.get_label()} yielded {len(generated)} meanings, "
                                       f"expected {EXPECTED_GROUP_SIZE}.")
                group_id = f"amb_{key}"
            # The position in the answer keeps the two meanings apart
            question_ids = [f"q_{key}_{position}" for position in range(len(generated))]
            for question, question_id in zip(generated, question_ids):
                # The category that was asked for, also when it subclasses a category whose get_question names its own class
                question.category = category
                question.question_id = question_id
                question.requested_difficulty = difficulty  # Kept next to the measured level
                question.generator_model = tag              # The model's folder name
                if group_id is not None:
                    assert isinstance(question, QuestionUnanswerable)
                    question.ambiguity_group_id = group_id
            questions.extend(generated)
            generation_answers.append(GenerationAnswerRecord(model_name=model.model_name, step="question",
                                                             question_ids=question_ids,
                                                             tries=answer_try_records(result)))
        return questions, generation_answers

    def write_sql(self, model: Model, questions: list[Question],
                  generation_answers: list[GenerationAnswerRecord]) -> tuple[list[Question], list[GenerationAnswerRecord]]:
        """Phase 2: the SQL of the solvable questions, then the measured difficulty.

        It loads the model when Phase 1 came from its checkpoint, and closes it at the end.
        Returns the questions and the records, with one record per SQL appended.
        """
        # --- Phase 2: SQL generation for solvable questions ---
        # The requested level shaped the question in Phase 1 and is not passed here,
        # so the question alone decides the SQL. The writer's prompt is then the prompt that
        # Stage 6 gives the other council models for the same information.
        sql_questions = [q for q in questions if q.category.is_solvable()]
        if sql_questions:
            sql_prompts = []
            for q in sql_questions:
                hidden_knowledge = hidden_knowledge_of(q)
                sql_prompts.append(get_sql_generation_prompt(
                    db=self.db,
                    db_id=q.db_id,
                    question=q.question,
                    evidence=q.evidence,
                    hidden_knowledge=hidden_knowledge,
                    schema_rows=self.schema_rows,
                ))
            sql_constraints: list[type[BaseModel]] = [SQLGenerationResponse] * len(sql_prompts)

            # One SQL per question: the n candidates per recipe come from Phase 1
            with model.sampling_override(n=1), model.log_tag("sql_generation"):
                # A no-op after Phase 1 in the same attempt
                model.init()
                sql_results = model.generate_batch_with_retries(sql_prompts, sql_constraints,
                                                                is_empty=any_required_text_empty)

            if len(sql_results) != len(sql_prompts):
                raise RuntimeError(f"Phase 2: expected {len(sql_prompts)} SQL answers, got {len(sql_results)}.")
            for q, result in zip(sql_questions, sql_results):
                assert isinstance(result.response, SQLGenerationResponse)
                assert q.question_id is not None, "Phase 1 gives every question its id."
                q.sql = result.response.sql
                generation_answers.append(GenerationAnswerRecord(model_name=model.model_name, step="sql",
                                                                 question_ids=[q.question_id],
                                                                 tries=answer_try_records(result)))

        model.close()

        # --- Difficulty measured from the SQL ---
        # Solvable questions get the level measured from their SQL; unanswerable ones,
        # which have no SQL, keep the requested level. The request stays in requested_difficulty.
        for q in questions:
            if q.sql is not None:
                q.question_difficulty = classify_sql_difficulty(q.sql)

        return questions, generation_answers

    def run(self, db_ids: list[str], categories: list[Category], styles: list[QuestionStyle],
            difficulties: list[QuestionDifficulty], resume: bool = False) -> tuple[list[Question], GenerationTrackingReport]:
        """Record the run settings (or check them on a resume), generate the questions and validate them.

        Returns:
            The kept questions, and the tracking report: the validation stages, every writer
            answer and the run manifest, so that the tracking file describes its own run.
        """
        self.start_run(self.run_settings(db_ids, categories, styles, difficulties), resume)
        questions, answers = self.generate(db_ids, categories, styles, difficulties, resume=resume)
        questions, report = self.validate(questions, resume=resume)
        report.generation_answers = answers
        report.run_manifest = self.run_manifest()
        return questions, report

    def generate(self, db_ids: list[str], categories: list[Category], styles: list[QuestionStyle], difficulties: list[QuestionDifficulty],
                 resume: bool = False) -> tuple[list[Question], list[GenerationAnswerRecord]]:
        """Generate the questions of every model, or load them from each model's checkpoint on a resume.

        Returns:
            The questions of every model, and every model's writer answers.
        """
        all_questions: list[Question] = []
        all_answers: list[GenerationAnswerRecord] = []

        for model_index, model in enumerate(self.writer_models):
            # The index keeps the labels of two models with the same folder name apart
            checkpoint_label = f"gen_{model_index}_{model_tag(model)}"
            # The written questions have their own checkpoint, so that a failure in Phase 2
            # does not discard them and a resume writes only the SQL
            questions_label = f"{checkpoint_label}_questions"

            if resume:
                cached = self._load(checkpoint_label)
                if cached is not None:
                    # The model's questions and writer answers. Generation has no stage
                    # tracking, because it removes no question.
                    questions, _, answers = cached
                    all_questions.extend(questions)
                    all_answers.extend(answers)
                    continue

            written = self._load(questions_label) if resume else None
            if written is not None:
                questions, _, answers = written
            else:
                questions, answers = self.write_questions(model, db_ids, categories, styles, difficulties)
                self._save(questions, questions_label, [], answers)
            questions, answers = self.write_sql(model, questions, answers)
            self._save(questions, checkpoint_label, [], answers)
            all_questions.extend(questions)
            all_answers.extend(answers)

        return all_questions, all_answers

    def apply_validator(self, questions: list[Question], validator: Validator,
                        routes: tuple[Route, ...] = ()) -> tuple[list[Question], StageResult | None]:
        """Apply one validation step to the questions of its types, and return the kept questions and the stage.

        The step checks the questions that each test of routes selects, in the order of the tests,
        or every question when routes is empty. The checked questions that pass follow the
        unchecked ones, and the meanings of an ambiguous question are kept or dropped together.
        """
        questions_before = questions
        to_check = [q for route in routes for q in questions if route(q)] if routes else list(questions)
        if not to_check:
            return questions, None
        checked = {id(q) for q in to_check}
        questions = [q for q in questions if id(q) not in checked]

        result: StageResult = validator.validate(questions=to_check)
        questions.extend(q for q, valid in zip(to_check, result.validities) if valid)

        questions, group_events = drop_incomplete_groups(questions, questions_before, result.stage_name)
        result.events.extend(group_events)
        return questions, result

    def validate(self, questions: list[Question], resume: bool = False) -> tuple[list[Question], GenerationTrackingReport]:
        validation_steps = self.validation_steps
        tracking_stages: list[StageResult] = []

        # If resuming, find the latest completed validation checkpoint and skip to it.
        # Each checkpoint holds the questions and the tracking up to that step.
        resume_from_idx = -1
        if resume:
            for i in range(len(validation_steps) - 1, -1, -1):
                _, label, _ = validation_steps[i]
                cached = self._load(label)
                if cached is not None:
                    questions, tracking_stages, _ = cached
                    resume_from_idx = i
                    logger.info("Resuming validation after '%s' (%d questions)", label, len(questions))
                    break
            # Every step writes its checkpoint, so a gap before the last one means that the list of
            # steps changed since the run started, and a resume would skip the steps of the gap
            missing = [label for _, label, _ in validation_steps[:max(resume_from_idx, 0)]
                       if not has_checkpoint(self.intermediate_results_folder, label)]
            if missing:
                raise ValueError(
                    f"Refusing to resume: {self.intermediate_results_folder} holds the checkpoint of "
                    f"'{validation_steps[resume_from_idx][1]}' but not those of the earlier steps {missing}. "
                    f"The validation steps changed since the run started, or a checkpoint was deleted, so the "
                    f"resume would skip these steps. Start a new intermediate folder.")

        if resume_from_idx < 0:
            self._save(questions, "initial", [])

        for i, (validator, label, routes) in enumerate(validation_steps):
            if i <= resume_from_idx:
                continue

            questions, result = self.apply_validator(questions, validator, routes)
            if result is not None:
                tracking_stages.append(result)
            self._save(questions, label, tracking_stages)

        report = GenerationTrackingReport(stages=list(tracking_stages))
        return questions, report
