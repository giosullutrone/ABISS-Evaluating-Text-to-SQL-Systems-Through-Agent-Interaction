"""Tests for analysis.paper.human_annotation: the counts and the weighted rates, worked out by hand on small files."""
import json

import pytest

from analysis.paper import human_annotation


def write(folder, name, task, assignment, judgments):
    (folder / f"{name}_annotation.json").write_text(json.dumps(
        {"manifest": {"task": task, "assignment": assignment}, "judgments": judgments}))


def quality(item_id, dataset, question_type, **values):
    judgment = {"item_id": item_id, **{key: None for key, _ in human_annotation.QUALITY}, **values}
    return {"item_id": item_id, "dataset": dataset, "item": {"question_type": question_type}}, judgment


def test_table_9_counts_each_meaning_and_leaves_out_what_does_not_apply():
    entries = [quality("a", "bird_dev", "ambiguous", type_from_text="ambiguous", realistic=True, sql_ok=[True, False]),
               quality("b", "bird_dev", "answerable", type_from_text="ambiguous", realistic=False, sql_ok=[True]),
               quality("c", "spider_test", "unanswerable", type_from_text="unanswerable", feedback_ok=True)]
    rows = dict(human_annotation.quality_rows({"manifest": {"assignment": [entry for entry, _ in entries]},
                                               "judgments": [judgment for _, judgment in entries]}))
    # BIRD has two realism judgments, one of them true, and three reference queries, two of them right.
    assert rows["Question Realism"] == [(1, 2), (0, 0)]
    assert rows["SQL Correctness"] == [(2, 3), (0, 0)]
    assert rows["Assigned Type Recognized"] == [(1, 2), (1, 1)]
    assert rows["Feedback Accuracy"] == [(0, 0), (1, 1)]


def test_a_rate_weights_each_stratum_by_its_population():
    """One of two turns is right in a stratum of 30 and the only one in a stratum of 10: (30 * 1/2 + 10 * 1) / 40."""
    stratum_of = {"t1": ("a",), "t2": ("a",), "t3": ("b",)}
    assert human_annotation.weighted_rate({"t1": True, "t2": False, "t3": True}, stratum_of, {("a",): 30, ("b",): 10}) == 25 / 40
    # A stratum without a judged turn leaves the weights.
    assert human_annotation.weighted_rate({"t1": True, "t2": False}, stratum_of, {("a",): 30, ("b",): 10}) == 1 / 2


def test_the_strata_must_cover_exactly_the_annotated_items(tmp_path):
    (tmp_path / "annotation_strata.json").write_text(json.dumps(
        {"simulator_turns": {"strata": [{"stratum": ["x"], "population": 3}], "items": {"t1": 0}}}))
    assert human_annotation.strata(tmp_path, "simulator_turns", {"t1"}) == ({"t1": ("x",)}, {("x",): 3})
    with pytest.raises(ValueError, match="1 are in only one of them"):
        human_annotation.strata(tmp_path, "simulator_turns", {"t1", "t2"})


def test_the_disagreements_that_the_graders_accept():
    """Two disagreements: the graders accept one answer and the annotators reject it, and the reverse once."""
    stratum_of = {"a": ("bird_dev", 3), "b": ("bird_dev", 2), "c": ("bird_dev", 1), "d": ("bird_dev", 0)}
    assert human_annotation.rejections({"a": True, "b": False, "c": True, "d": False}, stratum_of) == (1, 2)
