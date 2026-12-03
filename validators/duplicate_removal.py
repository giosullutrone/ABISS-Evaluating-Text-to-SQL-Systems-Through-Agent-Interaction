from validators.validator import Validator
from dataset_dataclasses.council_tracking import EVENT_DUPLICATE, StageEvent, StageResult
from validators.ambiguity_groups import judgment_units
from dataset_dataclasses.question import group_id_of, Question, hidden_knowledge_of
from tqdm import tqdm
import logging
import re

logger = logging.getLogger(__name__)


# A string literal, a quoted name or a number that stands as its own word, matched left to
# right, so that a quote or a digit inside a string or a name is read as part of it
_VALUE_OR_NAME = re.compile(
    r"'(?:[^']|'')*'"                     # string literal
    r'|"(?:[^"]|"")*"'                    # double-quoted name
    r"|`[^`]*`"                           # backtick name
    r"|\[[^\]]*\]"                        # bracketed name
    r"|\b\d+\.?\d*(?:[eE][-+]?\d+)?\b"    # number, with its fraction and exponent
)


def mask_sql_values(sql: str) -> str:
    """
    Return the SQL template of a query: its single-quoted strings and its numbers become [MASK].

    NULL, TRUE and FALSE stay as written. A quoted name ("...", `...` or [...]) stays whole, with
    its digits, as in "col 3"; SQLite reads a double-quoted string as a name when the database
    has one. A number is masked whole, with its fraction and its exponent, as in 1.5e3 -> [MASK].
    A digit inside a word, as in T1, stays.

    Example:
        "SELECT name FROM school WHERE age > 18" -> "SELECT name FROM school WHERE age > [MASK]"
        "SELECT * FROM users WHERE name = 'John'" -> "SELECT * FROM users WHERE name = [MASK]"
    """
    def mask(match: re.Match[str]) -> str:
        text = match.group(0)
        return "[MASK]" if text[0] == "'" or text[0].isdigit() else text
    return _VALUE_OR_NAME.sub(mask, sql)


def _database(question: Question) -> str | None:
    """The database part of a duplicate key: the question's database, or None for a category
    whose questions do not depend on their database, such as an improper question, so that its
    text repeats across the databases of one run."""
    return None if question.category.is_database_independent() else question.db_id


def _describe(question: Question) -> str:
    """Identify a kept question in a removal record: database, ambiguity group and text."""
    return f"db_id={question.db_id}, ambiguity_group_id={group_id_of(question)}, question={question.question!r}"


class DuplicateRemoval(Validator):
    """Stage 1: removes later questions that repeat a kept question on the same database.

    A question is removed when, on the same database, an earlier kept question has
    1. the same text and hidden knowledge (an exact copy),
    2. the same text, or
    3. the same SQL template (values masked as in the OmniSQL paper) and hidden knowledge.
    A category whose questions do not depend on their database (is_database_independent,
    such as Improper Question) compares its questions across all databases of the run, so
    that "What is the capital city of France?" enters a dataset once, not once per database.
    The meanings of one ambiguous question are kept or removed together, so a
    repeated question is removed as a whole. They share their text, so they are compared
    with each other only as exact copies. Only kept questions enter the "seen" sets,
    so a removed candidate never blocks a later one. The questions come in the order of the
    writers in --model_names, so of two repeats the stage keeps the copy of the writer listed
    first, and the counts per writer lean toward that writer.
    """

    stage_name = "duplicate_removal"

    def validate(self, questions: list[Question]) -> StageResult:
        # Seen keys, each mapped to the kept question that introduced it
        seen_exact: dict[tuple[str | None, str, str | None], Question] = {}
        seen_text: dict[tuple[str | None, str], Question] = {}
        seen_sql_templates: dict[tuple[str, str, str | None], Question] = {}

        def find_match(question: Question) -> tuple[str, Question] | None:
            """Return the rule and the kept question that this question repeats, if any.

            The other meaning of the question's own group is never among the kept
            questions here, because the members of a unit enter the seen sets together,
            after the unit passes. So the same-text rule needs no exemption for it.
            """
            exact_key = (_database(question), question.question, hidden_knowledge_of(question))
            if exact_key in seen_exact:
                return "exact copy (same text and hidden knowledge)", seen_exact[exact_key]
            text_key = (_database(question), question.question)
            if text_key in seen_text:
                return "same question text", seen_text[text_key]
            if question.sql is not None:
                template_key = (question.db_id, mask_sql_values(question.sql), hidden_knowledge_of(question))
                if template_key in seen_sql_templates:
                    return "same SQL template", seen_sql_templates[template_key]
            return None

        def add_keys(question: Question) -> None:
            seen_exact.setdefault((_database(question), question.question, hidden_knowledge_of(question)), question)
            seen_text.setdefault((_database(question), question.question), question)
            if question.sql is not None:
                seen_sql_templates.setdefault((question.db_id, mask_sql_values(question.sql), hidden_knowledge_of(question)), question)

        valids: list[bool] = [True] * len(questions)
        events: list[StageEvent] = []
        # Units: an ambiguity group (all its meanings) or a single question
        for unit in tqdm(judgment_units(questions), desc="Check Duplicate Validation"):
            matches: dict[int, tuple[str, Question]] = {}
            # Within a unit, each member is compared with the kept questions and the members before it
            for position, i in enumerate(unit):
                match = find_match(questions[i])
                if match is None:
                    for j in unit[:position]:
                        if (questions[j].question, hidden_knowledge_of(questions[j])) == (questions[i].question, hidden_knowledge_of(questions[i])):
                            match = ("exact copy (same text and hidden knowledge)", questions[j])
                            break
                if match is not None:
                    matches[i] = match
            if not matches:
                for i in unit:
                    add_keys(questions[i])
                continue
            # Remove the whole unit, and record why for each member
            for i in unit:
                valids[i] = False
                question = questions[i]
                if i in matches:
                    rule, kept = matches[i]
                    detail = f"{rule}; matches {_describe(kept)}"
                else:
                    detail = "another interpretation of this question repeats a kept question"
                logger.info("[DuplicateRemoval] Removing %s (%s)", _describe(question), detail)
                events.append(StageEvent.for_question(EVENT_DUPLICATE, question, detail=detail))

        return StageResult(
            stage_name=self.stage_name,
            validities=valids,
            events=events,
        )
