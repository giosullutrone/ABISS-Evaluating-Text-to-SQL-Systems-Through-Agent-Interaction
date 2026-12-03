"""The numbers of the human annotation: the quality of the questions (Table 9), the audit of the simulated user
(Table 10 and Appendix E) and the check of the feedback graders' verdicts (Appendix K).

ANNOTATION is the folder with the three annotation files and annotation_strata.json:
- Table 9 counts the judgments of question_quality_annotation.json. A judgment that does not apply to an item is null
  and leaves its row, and a judgment per meaning counts once per meaning. The type of an item is recognized when the
  type that the annotators read from the text equals the assigned one.
- The sample of turns is stratified, so each rate of Table 10 is the rate of every stratum weighted by its number of
  turns in the runs of the nine open systems. A turn judged "n/a" leaves the rate.
- The sample of graded feedback answers is stratified by dataset and by the number of graders that accept the answer.
  The agreement compares the annotators' verdict with the graders' majority, weighted in the same way, and the script
  counts the disagreements in which the graders accept an answer and the annotators reject it.

Usage, from the root of the code:
    python -m analysis.paper.human_annotation --annotation ANNOTATION
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from .common import DATASETS

QUALITY = (("realistic", "Question Realism"), ("style_ok", "Style Conformance"), ("category_ok", "Category Correctness"),
           ("type_from_text", "Assigned Type Recognized"), ("ambiguity_matches_category", "Ambiguity Matches Category"),
           ("truly_unanswerable", "Truly Unanswerable"), ("disambiguation_ok", "Disambiguation Correctness"),
           ("both_readings_natural", "Both Readings Natural"), ("sql_ok", "SQL Correctness"),
           ("feedback_ok", "Feedback Accuracy"))
TURNS = (("label_correct", "Relevancy-label correctness"), ("answer_grounded", "Answer-grounding correctness"),
         ("answer_complete", "Answer completeness"), ("no_leakage", "Absence of leakage"),
         ("style_natural", "Natural style"), ("style_consistent", "Consistency with the requested style"))
MAJORITY = 2  # accepting graders, of three, that accept an answer


def load(folder: Path, name: str) -> dict:
    return json.loads((folder / f"{name}_annotation.json").read_text(encoding="utf-8"))


def strata(folder: Path, name: str, ids: set[str]) -> tuple[dict[str, tuple], dict[tuple, int]]:
    """The stratum of each annotated item and the population of each stratum.

    Raises:
        ValueError: If the strata file does not give a stratum to exactly the annotated items.
    """
    data = json.loads((folder / "annotation_strata.json").read_text(encoding="utf-8"))[name]
    names = [tuple(row["stratum"]) for row in data["strata"]]
    stratum_of = {item: names[index] for item, index in data["items"].items()}
    if set(stratum_of) != ids:
        raise ValueError(f"annotation_strata.json gives strata to {len(stratum_of)} items of {name}, and the "
                         f"annotation has {len(ids)}; {len(set(stratum_of) ^ ids)} are in only one of them")
    return stratum_of, {stratum: row["population"] for stratum, row in zip(names, data["strata"])}


def quality_rows(data: dict) -> list[tuple[str, list[tuple[int, int]]]]:
    """Per row of Table 9, (judged true, judged) on each dataset."""
    items = {entry["item_id"]: entry for entry in data["manifest"]["assignment"]}
    counts: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    for judgment in data["judgments"]:
        entry = items[judgment["item_id"]]
        for key, _ in QUALITY:
            value = judgment[key]
            if key == "type_from_text":
                value = value == entry["item"]["question_type"]
            for one in value if isinstance(value, list) else [value]:
                if one is not None:
                    counts[key, entry["dataset"]][0] += one
                    counts[key, entry["dataset"]][1] += 1
    return [(label, [tuple(counts[key, dataset]) for dataset in DATASETS]) for key, label in QUALITY]


def weighted_rate(values: dict[str, bool], stratum_of: dict[str, tuple], population: dict[tuple, int]) -> float:
    """The share of true values, each stratum's share weighted by its population; a stratum without a value is left out."""
    cells: dict[tuple, list[int]] = defaultdict(lambda: [0, 0])
    for item, value in values.items():
        cells[stratum_of[item]][0] += value
        cells[stratum_of[item]][1] += 1
    return (sum(population[s] * true / judged for s, (true, judged) in cells.items())
            / sum(population[s] for s in cells))


def turn_values(data: dict, key: str) -> dict[str, bool]:
    return {j["turn_id"]: j[key] == "yes" for j in data["judgments"] if j[key] in ("yes", "no")}


def print_quality(data: dict) -> None:
    print("## Table 9: the quality of the questions\n\n| Dimension | BIRD | Spider | Both | n per dataset |\n|---|---|---|---|---|")
    for label, cells in quality_rows(data):
        both = [sum(cell[i] for cell in cells) for i in (0, 1)]
        rates = " | ".join(f"{100 * true / judged:.1f}" for true, judged in (*cells, both))
        print(f"| {label} | {rates} | {', '.join(str(n) for n in sorted({judged for _, judged in cells}))} |")


def print_turns(data: dict, stratum_of: dict[str, tuple], population: dict[tuple, int]) -> None:
    total = sum(population.values())
    written = len(turn_values(data, "answer_grounded"))
    print(f"\n## Table 10: the simulated user ({len(stratum_of)} turns in {len(population)} strata, {written} written "
          f"replies, weighted to {total:,} turns)\n\n| Dimension | Accuracy (%) |\n|---|---|")
    for key, label in TURNS:
        print(f"| {label} | {100 * weighted_rate(turn_values(data, key), stratum_of, population):.1f} |")
    print("\n| Turns | Share of the turns (%) | Label correct (%) | Points of label error |\n|---|---|---|---|")
    values = turn_values(data, "label_correct")
    for position in (3, 2):  # the council's vote, then the final label
        for group in sorted({s[position] for s in population}):
            chosen = {item: v for item, v in values.items() if stratum_of[item][position] == group}
            share = sum(n for s, n in population.items() if s[position] == group) / total
            rate = weighted_rate(chosen, stratum_of, population)
            print(f"| {group} | {100 * share:.1f} | {100 * rate:.1f} | {100 * share * (1 - rate):.1f} |")


def rejections(accepted: dict[str, bool], stratum_of: dict[str, tuple]) -> tuple[int, int]:
    """The answers that the graders accept and the annotators reject, and all disagreements."""
    disagreements = [value for item, value in accepted.items() if value != (stratum_of[item][1] >= MAJORITY)]
    return disagreements.count(False), len(disagreements)


def print_feedback(data: dict, stratum_of: dict[str, tuple], population: dict[tuple, int]) -> None:
    accepted = {j["id"]: j["matches_ground_truth"] == "yes" for j in data["judgments"]}
    agreement = weighted_rate({item: value == (stratum_of[item][1] >= MAJORITY) for item, value in accepted.items()},
                              stratum_of, population)
    print(f"\n## The graders' verdicts ({len(accepted)} answers, weighted to {sum(population.values()):,})\n\n"
          f"Agreement with the graders' majority: {100 * agreement:.1f}%\n"
          f"Disagreements: the graders accept and the annotators reject {rejections(accepted, stratum_of)[0]} of "
          f"{rejections(accepted, stratum_of)[1]}")
    for stratum in sorted(population):
        chosen = [value for item, value in accepted.items() if stratum_of[item] == stratum]
        print(f"  {stratum[0]}, {stratum[1]} accepting graders: the annotators accept {sum(chosen)} of {len(chosen)}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--annotation", type=Path, required=True, help="folder with the annotation files and annotation_strata.json")
    args = parser.parse_args(argv)
    print_quality(load(args.annotation, "question_quality"))
    turns = load(args.annotation, "simulator_turns")
    print_turns(turns, *strata(args.annotation, "simulator_turns", {j["turn_id"] for j in turns["judgments"]}))
    feedback = load(args.annotation, "feedback_grading")
    print_feedback(feedback, *strata(args.annotation, "feedback_grading", {j["id"] for j in feedback["judgments"]}))


if __name__ == "__main__":
    main()
