"""Systems that write SQL for unanswerable questions that their own classifier misreads (Appendix J).

For each system on the main part: the share of unanswerable questions that its own
classification phase (Predicted mode) calls answerable or ambiguous ("misread"), and the
share of those on which its Ground Truth conversation still ends in SQL ("override"),
although the Ground Truth mode names the question's unanswerable subcategory. The gap is
the accepted feedback on unanswerable questions, Ground Truth minus Predicted, both
datasets pooled; r is the Pearson correlation, over every system of the inputs, between
that gap and the share of its unanswerable questions that are misread and whose Ground
Truth conversation does not end in SQL (the misread share times one minus the override).

Usage, from the root of the code:
    python -m analysis.paper.label_overrule --flat FLAT
FLAT is the folder that analysis.paper.flatten writes (conversations.jsonl.gz and questions.json.gz).
"""
import argparse
import collections

import numpy as np

from analysis.paper.common import question_type, read_conversations, read_flat_questions


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--flat", required=True, help="folder with the tables that analysis.paper.flatten writes")
    args = parser.parse_args(argv)

    questions = read_flat_questions(args.flat)

    rows = collections.defaultdict(dict)  # (system, dataset|qid) -> mode -> summary of the conversation
    for c in read_conversations(args.flat, "main"):
        key = c["dataset"] + "|" + c["qid"]
        if question_type(questions[key]["category"]) != "unanswerable":
            continue
        predicted = c.get("predicted_category")
        rows[(c["system"], key)][c["mode"]] = {
            "sql": c["predicted_sql"] is not None, "acc": bool(c["explained"]),
            "pred_type": question_type(predicted) if predicted else None}

    xs, ys = [], []
    for system in sorted({s for s, _ in rows}):
        items = [(k, m) for (s, k), m in rows.items() if s == system]
        misread = [m for _, m in items if m["predicted"]["pred_type"] in ("answerable", "ambiguous")]
        override = np.mean([m["ground_truth"]["sql"] for m in misread])
        gap = 100 * (np.mean([m["ground_truth"]["acc"] for _, m in items])
                     - np.mean([m["predicted"]["acc"] for _, m in items]))
        share = len(misread) / len(items)
        xs.append(share * (1 - override))
        ys.append(gap)
        print(f"{system[:28]:28s} n={len(items)} misread={len(misread)} ({100 * share:.1f}%) "
              f"override={100 * override:.1f}% gap={gap:.1f}")
    print("r =", round(float(np.corrcoef(xs, ys)[0, 1]), 3))


if __name__ == "__main__":
    main()
