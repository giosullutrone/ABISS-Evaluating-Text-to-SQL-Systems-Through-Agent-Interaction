"""Spider against BIRD per system and mode: each system's score on the two datasets, the difference with its
interval and its Holm-adjusted p-value, and how many systems score significantly higher on Spider.

The scores are EX on the answerable and on the ambiguous questions, and FB as Table 1 defines it
(analysis/results/metrics.py): the share of explained conversations among those whose `explained` flag is set, over
every question type, so feedback given to a solvable question counts as a failure. Each difference has an unpaired
cluster-bootstrap interval and a two-sided bootstrap p-value. Holm's correction adjusts the p-values over the systems
of one score and mode, the comparisons that a statement about all systems makes. The counts are printed with the
unadjusted intervals and again after Holm's correction.

Run, from the root of the code: python -m analysis.paper.crosscuts.dataset_differences --flat FLAT --questions-dir QUESTIONS_DIR
"""
from analysis.results.intervals import holm, two_sided_p

from ..common import DATASETS, MODE_LABEL, MODES, bootstrap_draws, interval, parse_args, table_systems
from .common import fmt_ci, load, mean_draws, row_weights

# score -> (flag of the conversation, question type that it covers, or None for every type)
METRICS = {"EX ans": ("solved", "answerable"), "EX amb": ("solved", "ambiguous"), "FB": ("explained", None)}
ALPHA = 0.05


def spider_minus_bird(weights, Q, wide, is_ds, systems):
    """Spider minus BIRD per system and mode."""
    print("# Spider minus BIRD per system (points), unpaired cluster bootstrap 95% CI, Holm-adjusted p over the systems\n")
    for mode in ["ground_truth", "predicted"]:
        print(f"## {MODE_LABEL[mode]}\n")
        print("| System | " + " | ".join(f"{k}: BIRD | Spider | Δ [CI] | p Holm" for k in METRICS) + " |")
        print("|---" * (1 + 4 * len(METRICS)) + "|")
        rows, draws = {}, {}  # (system, score) -> (BIRD, Spider, per-round difference)
        for k, (flag, kind) in METRICS.items():
            tm = (Q["type"] == kind).values if kind else True
            bird, spider = is_ds["bird_dev"] & tm, is_ds["spider_test"] & tm
            for s in systems:
                vals = wide[mode][flag][s].values * 100
                dist = mean_draws(weights, vals, spider) - mean_draws(weights, vals, bird)
                rows[(s, k)] = (point_mean(vals, bird), point_mean(vals, spider), dist)
                draws[(s, k)] = dist
            # The mean over the systems averages their scores, as Table 2 does
            rows[("mean", k)] = tuple(sum(rows[(s, k)][i] for s in systems) / len(systems) for i in range(3))
        adjusted = {}
        for k in METRICS:
            for s, q in zip(systems, holm([two_sided_p(draws[(s, k)]) for s in systems])):
                adjusted[(s, k)] = q
        for s in systems + ["mean"]:
            cells = []
            for k in METRICS:
                b, sp, dist = rows[(s, k)]
                q = adjusted.get((s, k))
                cells.append(f"{b:.1f} | {sp:.1f} | {fmt_ci(sp - b, dist)} | {'' if q is None else f'{q:.3f}'}")
            print(f"| {s} | " + " | ".join(cells) + " |")
        print()
        for k in METRICS:
            unadjusted, corrected = [0, 0, 0], [0, 0, 0]  # significant +, n.s., significant −
            for s in systems:
                b, sp, dist = rows[(s, k)]
                lo, hi = interval(dist)
                unadjusted[0 if lo > 0 else (2 if hi < 0 else 1)] += 1
                q = adjusted[(s, k)]
                corrected[1 if q is None or q >= ALPHA else (0 if sp > b else 2)] += 1
            for label, (pos, ns, neg) in (("95% interval", unadjusted), ("after Holm's correction", corrected)):
                print(f"{MODE_LABEL[mode]} {k}, {label}: Spider significantly higher for {pos}/{len(systems)}, "
                      f"no clear difference {ns}/{len(systems)}, BIRD higher {neg}/{len(systems)}")
        print()


def point_mean(values, mask):
    """The mean of the values over the rows in mask, leaving out NaN values (a flag that is not set)."""
    picked = values[mask]
    picked = picked[picked == picked]
    return float(picked.mean())


def main(argv=None):
    args = parse_args(argv, writes=False)
    df = load(args.flat, args.questions_dir)
    systems = table_systems(df["system"])
    Q = df.drop_duplicates(["dataset", "qid"]).set_index(["dataset", "qid"]).sort_index()
    wide = {m: {flag: df[df["mode"] == m].assign(value=df[flag].astype(float))
                .pivot_table(index=["dataset", "qid"], columns="system", values="value", dropna=False)
                .reindex(Q.index)[systems] for flag in ("solved", "explained")} for m in MODES}
    weights = row_weights(bootstrap_draws(args.flat, args.questions_dir), Q.index)
    is_ds = {ds: Q.index.get_level_values(0) == ds for ds in DATASETS}
    spider_minus_bird(weights, Q, wide, is_ds, systems)


if __name__ == "__main__":
    main()
