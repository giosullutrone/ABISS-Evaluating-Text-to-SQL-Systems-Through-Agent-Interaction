"""Tests for analysis.question_metadata: the Stage 6 witnesses and the hedgeable flag, on the shop database."""
import json

import pytest

from analysis import question_metadata
from categories import AnswerableWithoutEvidenceCategory, ImproperQuestionCategory, LexicalVaguenessCategory
from dataset_dataclasses.council_tracking import ModelVote
from dataset_dataclasses.question import Question, QuestionDifficulty, QuestionStyle, QuestionUnanswerable

COMMON = dict(db_id="shop", question="Which items are expensive?", evidence=None, question_style=QuestionStyle.FORMAL,
              question_difficulty=QuestionDifficulty.SIMPLE)


def meaning(question_id: str, group: str, sql: str) -> QuestionUnanswerable:
    return QuestionUnanswerable(sql=sql, hidden_knowledge="Expensive means a high price.", is_solvable=True,
                                category=LexicalVaguenessCategory(), question_id=question_id, ambiguity_group_id=group, **COMMON)


def vote(wrote_question: bool, reached: bool | None) -> ModelVote:
    return ModelVote(model_name="m", vote=reached, wrote_question=wrote_question)


def test_the_metadata_counts_the_other_members_and_compares_the_references_row_counts(db):
    questions = [Question(sql="SELECT name FROM items", category=AnswerableWithoutEvidenceCategory(), question_id="q0", **COMMON),
                 # Two rows against one, so no answer passes both meanings.
                 meaning("q1_0", "q1", "SELECT name FROM items WHERE price >= 7"),
                 meaning("q1_1", "q1", "SELECT name FROM items WHERE price >= 9"),
                 # One row each.
                 meaning("q2_0", "q2", "SELECT name FROM items WHERE price >= 9"),
                 meaning("q2_1", "q2", "SELECT name FROM items WHERE price < 5"),
                 QuestionUnanswerable(sql=None, hidden_knowledge="The database holds no weather.", is_solvable=False,
                                      category=ImproperQuestionCategory(), question_id="q3", **COMMON)]
    # The writer's own vote never counts, and a query that did not reach the reference (False or None) does not either.
    votes = {"q0": [vote(True, True), vote(False, True), vote(False, True)],
             "q1_0": [vote(True, True), vote(False, True), vote(False, False)],
             "q1_1": [vote(True, True), vote(False, None), vote(False, True)],
             "q2_0": [vote(True, True)], "q2_1": [vote(True, True)]}
    records = question_metadata.metadata(questions, votes, db)
    assert [r["question_id"] for r in records] == ["q0", "q1_0", "q1_1", "q2_0", "q2_1", "q3"]
    assert [r["stage6_witnesses"] for r in records] == [2, 1, 1, 0, 0, None]
    assert [r["hedgeable"] for r in records] == [None, False, False, True, True, None]
    del votes["q1_1"]
    with pytest.raises(ValueError, match="no Stage 6 votes for q1_1"):
        question_metadata.metadata(questions, votes, db)


def test_a_tracking_file_needs_one_stage_6_record(tmp_path):
    path = tmp_path / "tracking.json"
    path.write_text(json.dumps({"stages": []}))
    with pytest.raises(ValueError, match="0 Stage 6 records"):
        question_metadata.stage6_votes(str(path))
