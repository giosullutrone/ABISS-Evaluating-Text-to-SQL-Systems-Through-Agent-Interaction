"""Write the metadata of a question file: how many other council models reached each reference in Stage 6, and whether
one answer could pass both meanings of an ambiguous pair.

The output is a JSON list with one record per question, in the order of the question file:
- stage6_witnesses: for an answerable question or a meaning of an ambiguous one, the council models other than the
  writer whose own Stage 6 query reached the reference. It is null for an unanswerable question, which has no reference.
- hedgeable: for a meaning of an ambiguous question, whether the references of the two meanings return the same number
  of rows, as EX's hedge flags define it (evaluators/execution_accuracy.py). It is null for every other question.

Usage, from the root of the code:
    python -m analysis.question_metadata --questions QUESTIONS.json --tracking COUNCIL_TRACKING.json \
        --db_name bird_dev --db_root_path DATABASES --output METADATA.json
"""
import argparse
import json
import logging
from pathlib import Path

from benchmarks.run_setup import load_question_files
from dataset_dataclasses.benchmark import CategoryUse, Conversation
from dataset_dataclasses.council_tracking import ModelVote
from dataset_dataclasses.question import Question
from db_datasets.db_dataset import DBDataset
from evaluators.execution_accuracy import ExecutionAccuracy

STAGE_6 = "information_sufficiency"


def stage6_votes(tracking_path: str) -> dict[str, list[ModelVote]]:
    """The Stage 6 votes of each question, by question id.

    Raises:
        ValueError: If the tracking file does not hold exactly one Stage 6 record.
    """
    tracking = json.loads(Path(tracking_path).read_text(encoding="utf-8"))
    stages = [stage for stage in tracking["stages"] if stage["stage_name"] == STAGE_6]
    if len(stages) != 1:
        raise ValueError(f"{tracking_path}: {len(stages)} Stage 6 records instead of one")
    return {entry["question_id"]: [ModelVote.from_dict(vote) for vote in entry["votes"]]
            for entry in stages[0]["question_votes"]}


def hedgeable_flags(questions: list[Question], db: DBDataset) -> list[bool | None]:
    """EX's hedgeable flag of each question, from a conversation without an answer."""
    conversations = [Conversation(question=question, category_use=CategoryUse.GROUND_TRUTH, interactions=[])
                     for question in questions]
    ExecutionAccuracy(db).evaluate(conversations)
    return [conversation.hedgeable for conversation in conversations]


def metadata(questions: list[Question], votes: dict[str, list[ModelVote]], db: DBDataset) -> list[dict]:
    """One record per question.

    Raises:
        ValueError: If a solvable question has no Stage 6 votes.
    """
    records = []
    for question, hedgeable in zip(questions, hedgeable_flags(questions, db)):
        witnesses = None
        if question.category.is_solvable():
            if question.question_id not in votes:
                raise ValueError(f"The tracking file has no Stage 6 votes for {question.question_id}")
            witnesses = sum(vote.vote is True and vote.wrote_question is False for vote in votes[question.question_id])
        records.append({"question_id": question.question_id, "stage6_witnesses": witnesses, "hedgeable": hedgeable})
    return records


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.WARNING)
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--questions", required=True, help="the question file")
    parser.add_argument("--tracking", required=True, help="the council tracking file of its generation")
    parser.add_argument("--db_name", required=True, help="the dataset of the databases (bird_dev or spider_test)")
    parser.add_argument("--db_root_path", required=True, help="the folder of the databases")
    parser.add_argument("--output", required=True, type=Path, help="the metadata file to write, which must not exist")
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"{args.output} exists")
    db = DBDataset(db_root_path=args.db_root_path, db_name=args.db_name)
    records = metadata(load_question_files([args.questions]), stage6_votes(args.tracking), db)
    db.close_connections()
    args.output.write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
