"""Hedged answers on ambiguous questions (Appendix K, Lexical Overlap with and without hedges).

A hedged answer is a correct answer to one interpretation of an ambiguous question that EX
also accepts against the other interpretation's reference, so EX may accept it whichever
interpretation the user holds. For the main part, this script
prints the share of correct ambiguous answers that hedge, per subcategory over all modes,
pooled over every system of the inputs, and, for Lexical Overlap in the Ground
Truth mode, each system's EX with and without its hedged answers and its rank in both
orders. Systems with equal scores share the better rank (5, 5, then 7), and their rows print in name order.

Usage, from the root of the code:
    python -m analysis.paper.hedges --flat FLAT --output hedges.json
FLAT is the folder that analysis.paper.flatten writes (conversations.jsonl.gz and questions.json.gz).
"""
import argparse
import collections
import json

from analysis.paper.common import question_type, read_conversations, read_flat_questions


def shared_ranks(scores: dict) -> dict:
    """Each system's rank: one plus the number of systems with a strictly higher score, so that the systems of a
    tie share the better rank."""
    return {s: 1 + sum(other > score for other in scores.values()) for s, score in scores.items()}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--flat", required=True, help="folder with the tables that analysis.paper.flatten writes")
    parser.add_argument("--output", required=True, help="JSON file for the numbers")
    args = parser.parse_args(argv)

    questions = read_flat_questions(args.flat)
    by_sub = collections.defaultdict(collections.Counter)
    lexical_overlap = collections.defaultdict(collections.Counter)
    total = collections.Counter()
    for c in read_conversations(args.flat, "main"):
        cat = questions[c["dataset"] + "|" + c["qid"]]["category"]
        if question_type(cat) != "ambiguous":
            continue  # ambiguous questions only
        sub = cat["subname"] or cat["name"]
        b = by_sub[sub]
        b["conv"] += 1
        b["hedgeable"] += bool(c["hedgeable"])
        b["scored"] += c["solved"] is not None
        if c["solved"]:
            b["solved"] += 1
            b["hedged"] += bool(c["hedged"])
        total["solved"] += bool(c["solved"])
        total["hedged"] += bool(c["solved"] and c["hedged"])
        if sub == "Lexical Overlap" and c["mode"] == "ground_truth" and c["solved"] is not None:
            lo = lexical_overlap[c["system"]]
            lo["n"] += 1
            lo["ok"] += bool(c["solved"])
            lo["ok_nohedge"] += bool(c["solved"] and not c["hedged"])
            lo["hedged"] += bool(c["solved"] and c["hedged"])

    result = {
        "all_modes_by_subcategory": {
            k: {"hedgeable_pct": 100 * v["hedgeable"] / v["conv"],
                "hedged_pct_of_solved": 100 * v["hedged"] / v["solved"] if v["solved"] else None,
                "solved": v["solved"], "hedged": v["hedged"]}
            for k, v in by_sub.items()},
        "hedged_pct_of_solved_all": 100 * total["hedged"] / total["solved"],
        "lexical_overlap_gt_both": {
            s: {"n": v["n"], "ex": 100 * v["ok"] / v["n"], "ex_without_hedges": 100 * v["ok_nohedge"] / v["n"],
                "hedged": v["hedged"]}
            for s, v in lexical_overlap.items()},
    }
    with open(args.output, "w") as out:
        json.dump(result, out, indent=1)

    print(f"hedged share of solved ambiguous answers: {result['hedged_pct_of_solved_all']:.1f}% "
          f"({total['hedged']} of {total['solved']})")
    for k, v in sorted(result["all_modes_by_subcategory"].items(), key=lambda x: -x[1]["hedged_pct_of_solved"]):
        print(f"{k:24s} hedgeable {v['hedgeable_pct']:5.1f}%  hedged {v['hedged_pct_of_solved']:5.1f}% of solved "
              f"({v['hedged']} of {v['solved']})")
    print("Lexical Overlap, Ground Truth mode, both datasets: EX / EX without hedges, rank")
    lo = result["lexical_overlap_gt_both"]
    rank_with = shared_ranks({s: v["ex"] for s, v in lo.items()})
    rank_without = shared_ranks({s: v["ex_without_hedges"] for s, v in lo.items()})
    for s, v in sorted(lo.items(), key=lambda x: (-x[1]["ex"], x[0])):
        print(f"{rank_with[s]} {s:40s} {v['ex']:.1f} / {v['ex_without_hedges']:.1f}  "
              f"(rank without hedges {rank_without[s]}, hedged {v['hedged']}, n {v['n']})")


if __name__ == "__main__":
    main()
