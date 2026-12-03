"""EX on ambiguous questions in the floor, the dialogue and the oracle (Section 6.4).

The benchmark has three parts: the main benchmark (the dialogue), the floor, where the system must
answer at once without a clarification, and the oracle, where each ambiguous question
starts with a completed clarification that states the user's interpretation. For each
part, dataset and mode, the script prints EX on ambiguous questions as a plain mean over
the systems of each system's share of correct answers, as the paper's tables average runs.
The mean covers every system of the inputs.

With --compare SYSTEM OTHER [OTHER ...], the script also compares SYSTEM with each OTHER in the oracle and in
the dialogue: the difference SYSTEM minus OTHER of Ground Truth-mode EX on ambiguous questions, both datasets
pooled, with a 95% interval and a two-sided p-value from the paper's paired bootstrap (common.bootstrap_draws, the
same draws for every system), and Holm's correction over all printed comparisons. Section 6.4 compares
Qwen3.8-Flash with GPT-OSS and Nemotron this way.

Usage, from the root of the code:
    python -m analysis.paper.floor_dialogue_oracle --flat FLAT [--questions-dir QUESTIONS_DIR \
        --compare Qwen3.8-Flash-Next-FP8 gpt-oss-120b NVIDIA-Nemotron-3-Super-120B-A12B-FP8]
FLAT is the folder that analysis.paper.flatten writes (conversations.jsonl.gz and questions.json.gz), and
QUESTIONS_DIR holds the generated question files {dataset}_three_models.json, which the bootstrap draws need.
"""
import argparse
import collections

import numpy as np

from analysis.paper.common import (DATASETS, MODES, bootstrap_draws, question_type, ratio_of_sums, read_conversations,
                                   read_flat_questions)
from analysis.results.intervals import holm, percentile_interval, two_sided_p

# The parts that the comparison covers, with their names in the printout
COMPARED_PARTS = {"oracle": "oracle", "main": "dialogue"}


def compare(flat: str, questions_dir: str, system: str, others: list[str]) -> None:
    """Print SYSTEM minus each of OTHERS in Ground Truth-mode ambiguous EX, both datasets pooled, in the oracle and
    the dialogue, with the paired bootstrap's interval and p-value and Holm's correction over all comparisons."""
    questions = read_flat_questions(flat)
    columns, weights = bootstrap_draws(flat, questions_dir)
    names = [system, *others]
    num = {(part, ds): np.zeros((weights[ds].shape[1], len(names))) for part in COMPARED_PARTS for ds in DATASETS}
    den = {key: np.zeros_like(value) for key, value in num.items()}
    for c in read_conversations(flat):
        if (c["part"] not in COMPARED_PARTS or c["mode"] != "ground_truth" or c["system"] not in names
                or c["solved"] is None or question_type(questions[c["dataset"] + "|" + c["qid"]]["category"]) != "ambiguous"):
            continue
        cell = (c["part"], c["dataset"])
        unit, j = columns[c["dataset"]][c["qid"]], names.index(c["system"])
        num[cell][unit, j] += bool(c["solved"])
        den[cell][unit, j] += 1
    missing = [name for j, name in enumerate(names) if not any(den[(part, ds)][:, j].any()
                                                               for part in COMPARED_PARTS for ds in DATASETS)]
    if missing:
        raise SystemExit(f"No scored ambiguous Ground Truth conversation of {', '.join(missing)} in {flat}")
    rows = []
    for part, label in COMPARED_PARTS.items():
        point, draws = ratio_of_sums(weights, {ds: num[(part, ds)] for ds in DATASETS},
                                     {ds: den[(part, ds)] for ds in DATASETS}, scale=100)
        for j, other in enumerate(others, start=1):
            rows.append((label, other, point[0] - point[j], draws[:, 0] - draws[:, j]))
    p_values = [two_sided_p(drawn) for *_, drawn in rows]
    print(f"\n{system} minus each other system, Ground Truth-mode ambiguous EX, both datasets pooled "
          f"(Holm over {len(rows)} comparisons)")
    for (label, other, difference, drawn), p, p_holm in zip(rows, p_values, holm(p_values)):
        low, high = percentile_interval(drawn)
        print(f"{label:8s} minus {other:40s} {difference:+5.1f} [{low:+5.1f}, {high:+5.1f}]  p {p:.4f}  Holm {p_holm:.4f}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--flat", required=True, help="folder with the tables that analysis.paper.flatten writes")
    parser.add_argument("--questions-dir", help="folder of the generated question files, for --compare")
    parser.add_argument("--compare", nargs="+", metavar="SYSTEM",
                        help="a system and the systems to compare it with, by the names of the flat tables")
    args = parser.parse_args(argv)
    if args.compare is not None and (len(args.compare) < 2 or args.questions_dir is None):
        parser.error("--compare needs a system, at least one other system and --questions-dir")
    questions = read_flat_questions(args.flat)
    counts = collections.defaultdict(lambda: [0, 0])  # (part, dataset, mode, system) -> [correct, scored]
    for c in read_conversations(args.flat):
        if question_type(questions[c["dataset"] + "|" + c["qid"]]["category"]) != "ambiguous" or c["solved"] is None:
            continue  # ambiguous questions with a scored answer only
        cell = counts[(c["part"], c["dataset"], c["mode"], c["system"])]
        cell[0] += bool(c["solved"])
        cell[1] += 1
    for part in ["floor", "main", "oracle"]:
        for ds in DATASETS:
            for mode in MODES:
                runs = [100 * a / n for (p, d, m, _), (a, n) in counts.items() if (p, d, m) == (part, ds, mode)]
                if runs:
                    print(f"{part:6s} {ds:12s} {mode:13s} ambiguous EX {sum(runs) / len(runs):.1f} "
                          f"(mean over {len(runs)} systems)")
    if args.compare is not None:
        compare(args.flat, args.questions_dir, args.compare[0], args.compare[1:])


if __name__ == "__main__":
    main()
