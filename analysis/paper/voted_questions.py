"""Write the table of the questions that the council voted on, which council_disagreement reads (Appendix C).

A generation's council tracking file records every vote and the text of each voted question, but not the question's
category, subcategory and ambiguity group, which council_disagreement needs for its bootstrap. The generation's
checkpoint after duplicate removal records them for every question that reaches the council. The table has one row
per question that a stage voted on, in the checkpoint's order, with the fields question_id, generator_model,
category, subcategory and ambiguity_group_id as the checkpoint gives them. The released data ships this table next
to each tracking file, because the checkpoints do not ship.

Usage, from the root of the code:
    python -m analysis.paper.voted_questions --checkpoint CHECKPOINT --tracking TRACKING --output TABLE
CHECKPOINT is intermediate_after_duplicate_removal.json in the generation's intermediate folder, TRACKING the
generation's council tracking file, and TABLE the new table; the released data names it
{dataset}_three_models_validation_categories.json. The script stops if a voted question is missing from the
checkpoint, which happens when the two files come from different generations.
"""
import argparse
import json


def table(checkpoint_path: str, tracking_path: str) -> list[dict]:
    """Return the rows of the voted questions, in the order of the checkpoint."""
    with open(tracking_path, encoding="utf-8") as fh:
        voted = {r["question_id"] for s in json.load(fh)["stages"] for r in s.get("question_votes", [])}
    with open(checkpoint_path, encoding="utf-8") as fh:
        questions = json.load(fh)["questions"]
    rows = [{"question_id": q["question_id"], "generator_model": q["generator_model"],
             "category": q["category"]["name"], "subcategory": q["category"].get("subname"),
             "ambiguity_group_id": q.get("ambiguity_group_id")}
            for q in questions if q["question_id"] in voted]
    missing = voted - {r["question_id"] for r in rows}
    if missing:
        raise SystemExit(f"{checkpoint_path} lacks {len(missing)} of the voted questions, "
                         f"for example {sorted(missing)[0]}")
    return rows


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--checkpoint", required=True,
                        help="the generation's checkpoint intermediate_after_duplicate_removal.json")
    parser.add_argument("--tracking", required=True, help="the generation's council tracking file")
    parser.add_argument("--output", required=True, help="JSON file for the table")
    args = parser.parse_args(argv)
    rows = table(args.checkpoint, args.tracking)
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump({"questions": rows}, fh, indent=1)
        fh.write("\n")
    print(f"{args.output}: {len(rows)} questions")


if __name__ == "__main__":
    main()
