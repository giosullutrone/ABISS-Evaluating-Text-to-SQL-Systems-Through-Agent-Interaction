# Where each number of the paper comes from

One row per number or group of numbers, in the order of the paper. A command in code font is a script of this folder (`python -m analysis.paper.<command>`) or the main analysis. Derived numbers (a difference, a share of two printed counts) cite the script that prints their inputs.

## Abstract

| Numbers | What they measure | Source |
| --- | --- | --- |
| 8 categories | Categories of the taxonomy | stated in the text (design of the method or cited work) |
| ten-stage; ten validation stages; ten validators | Number of validation stages | stated in the text (design of the method or cited work) |
| ten models (abstract); nine open-source models and Claude Haiku 5.5 (introduction); Nine / ninth / tenth (Section 6.1) | Evaluated system models | `python -m analysis.results` (main analysis) with `latex_tables` |

## Introduction

| Numbers | What they measure | Source |
| --- | --- | --- |
| past 80% execution accuracy | Literature figure for Spider (cited Gao et al., 2024) | stated in the text (design of the method or cited work) |
| 7B to 125B | Size range of the system models | `latex_tables` |
| about half (of ambiguous questions called answerable; 46.8% over the ten systems) | Share of ambiguous questions that the system's own classifier predicts answerable, Predicted mode | `interaction.a1_interaction_stats` |
| 53.7% to 64.6% | Ambiguous EX, Predicted to Ground Truth mode, ABISS-BIRD, mean over 10 systems | `python -m analysis.results` (main analysis) with `latex_tables` |
| 82.4% to 89.7% | FB, Predicted to Ground Truth mode, ABISS-BIRD | `python -m analysis.results` (main analysis) with `latex_tables` |
| within 3 points of this oracle over both datasets | Oracle minus main EX after a Relevant reply, on the same conversations, both datasets pooled per system, mean over the ten systems: the largest over the four modes is 2.8 (Tax.-Only; 2.9 over the nine open systems). The four large systems as a group reach 3.3 (Pred.) and 3.7 (Tax.-Only) | `interaction.a2_decomposition`; group values `size_groups` |

## Related Work / Synthetic Data Generation

| Numbers | What they measure | Source |
| --- | --- | --- |
| fixed four-turn conversation | PractiQ's conversation length (related work) | stated in the text (design of the method or cited work) |

## Taxonomy / Taxonomy

| Numbers | What they measure | Source |
| --- | --- | --- |
| eight; eleven; two (Answerable); thirteen | Problematic categories, problematic subcategories, answerable subcategories, all subcategories | `python -m analysis.results` (main analysis) with `latex_tables` |

## Automated Generation Pipeline

| Numbers | What they measure | Source |
| --- | --- | --- |
| four fields; three question styles; four SQL difficulty levels; four modes | Design counts of the pipeline and the protocol | stated in the text (design of the method or cited work) |

## Automated Generation Pipeline / Multi-Stage Validation Pipeline

| Numbers | What they measure | Source |
| --- | --- | --- |
| 27.9% (ABISS-BIRD), 33.2% (ABISS-Spider) | Stage 2: questions removed / questions entering Stage 2 | `stage_funnel` |
| 25.4% and 19.6% | Stage 6: removed / entering | `stage_funnel` |
| 36.3% and 37.7% | Questions retained by the whole cascade / candidate questions | `stage_funnel` |

## Automated Generation Pipeline / Dataset Generation and Analysis

| Numbers | What they measure | Source |
| --- | --- | --- |
| three large models; all 13 subcategories; 11 databases (BIRD dev); 11 company-related databases (Spider release) | Generation setup | `dataset_stats` |
| one candidate (per combination) | Candidates per model × subcategory × style × difficulty × database | a setting in the code or the run, or text |
| covers all databases, styles, and difficulty levels (implicitly 11, 3 and 4) | Coverage of every subcategory | `dataset_stats` |
| 2,871; 2,984; 5,855; 11 databases | Validated questions per dataset and in total | `dataset_stats` |
| 53.8% / 52.3%; 36.7% / 38.4%; 9.4% / 9.2% | Type shares (ambiguous, unanswerable, answerable), with the two interpretations of an ambiguous question counted as two questions, ABISS-BIRD / ABISS-Spider | `dataset_stats` |
| 5 per subcategory and dataset (130); 100%; 95.0%; 92.5%; 90.8%; 87.9%; 83.1%; 84.3% | Human evaluation, both datasets: style conformance, question realism, feedback accuracy, category correctness, disambiguation correctness, SQL correctness, both readings natural (Section 4.3) | `human_annotation` |

## ABISS: Interaction-Based Simulation / Evaluation Protocol

| Numbers | What they measure | Source |
| --- | --- | --- |
| the three question types | Types described in every system prompt | the prompts in `agents/prompts/` and `users/prompts/`, not a script |

## Experiments / Interaction Evaluation

| Numbers | What they measure | Source |
| --- | --- | --- |
| 3 clarification turns | Clarification limit | a setting in the code or the run, or text |
| five families; three large models (council); a tenth (Claude Haiku 5.5) | Model families of the 9 systems; council size; the system that answers through Anthropic's API and enters every mean except four statistics (size groups, repeated-prompt bound, feedback check and simulator audit, cost per system) | `python -m analysis.results` (main analysis) with `latex_tables` |
| 220 simulated-user turns; 94.6% | Simulator audit (weighted back to all 31,891 turns on answerable and ambiguous questions of the nine open systems' runs): audited turns; relevancy-label correctness (Section 6.1) | `human_annotation` |
| 988; 1,066 | Balanced evaluated set sizes | `dataset_stats` |
| 76 and 82 | Questions per subcategory in the balanced sets | `dataset_stats` |
| 95% | Interval level of the paired bootstrap | `python -m analysis.results` (main analysis) with `latex_tables` |
| Table 1: all Rec., Cls., EX Pred./GT, FB Pred./GT cells of the ten systems, the Claude Haiku 5.5 row (79.0 to 95.0) included, the larger of their two distances to the 95% interval bounds (`ci`) and the bold marks | Overall results; the bold marks compare all ten systems | `python -m analysis.results` (main analysis) with `latex_tables` |
| Size column: 122B, 120B, 120B, 125B, 32B, 32B, 27B, 24B, 7B | Model sizes | `latex_tables` |

## Experiments / Overall Results

| Numbers | What they measure | Source |
| --- | --- | --- |
| about 90% | Cls./Rec.: correct subcategory among questions with a correct type, mean over systems | `diagnosis.a02_claims` |
| about half | Ambiguous questions called answerable | `interaction.a1_interaction_stats` |
| far smaller | A council model's gain from the questions that it alone let in, against the single-model pipeline's gain (Appendix K): 0.4 to 0.9 against 8.4 and 11.2 points | `witness_check` and `qwen_only.qwen_only_test` |

## Experiments / Impact of Category Knowledge

| Numbers | What they measure | Source |
| --- | --- | --- |
| Table 2: EX Ans., EX Amb., FB, Clar., Rel., Tech., Irrel., AIR, Reach, TTR cells and the larger of their two `ci` distances | Category usage modes and dialogue statistics, mean over 10 systems | `latex_tables` |
| for every model (ambiguous EX); seven of the ten (FB); answerable EX unchanged | Systems whose GT − Pred. difference is positive and Holm-significant | `mode_contrasts` |
| about half | Ambiguous questions called answerable | `interaction.a1_interaction_stats` |
| 15% versus 80% | Ask rate on ambiguous questions that the classifier calls answerable: Pred. vs GT, pooled over systems and datasets | `interaction.a1_interaction_stats` |
| ρ = −0.67; 0.8% and 3.0%; 89.5% and 59.6% | Ask rate in Predicted mode on the ambiguous questions that the system's own classifier calls answerable, per system, both datasets: Spearman correlation with Rec. over the ten systems (−0.57 over the nine open systems); Qwen3.8-Flash and Claude Haiku 5.5, and their ask rate on the same questions in Ground Truth mode | `interaction.a1_interaction_stats` |
| raises FB over the Taxonomy-Free mode | Table 1 FB, Pred. minus Tax.-Only and minus Tax.-Free, per dataset, group means with the 95% bootstrap interval: the four large systems +1.7 [−0.1, +3.6] and +0.8 [−0.8, +2.5] over Tax.-Only, +5.6 and +5.1 over Tax.-Free; the other five +9.3 and +8.6 over Tax.-Only, +8.4 and +7.8 over Tax.-Free | `size_groups` |

## Experiments / Interaction Analysis

| Numbers | What they measure | Source |
| --- | --- | --- |
| from 20.3% to 64.6% and 72.4% (ABISS-BIRD); from 24.8% to 78.9% and 84.6% (ABISS-Spider) | GT-mode ambiguous EX of the floor part, the main part (dialogue) and the oracle part, mean over 10 systems | `floor_dialogue_oracle` |
| 1.8 to 2.8 points | Oracle − main EX after a Relevant reply, on the same conversations, mean over systems, range over the modes (GT 1.8, Pred. 2.7, Tax.-Only 2.8, Tax.-Free 2.6) | `interaction.a2_decomposition` |
| 96% | Qwen3.8-Flash ask rate on ambiguous questions, GT, both datasets pooled | `interaction.a1_interaction_stats` |
| below GPT-OSS and Nemotron in the oracle, above both in the dialogue (Qwen3.8-Flash) | Ground Truth-mode ambiguous EX, both datasets pooled, Qwen3.8-Flash minus GPT-OSS and minus Nemotron with paired 95% intervals: oracle −3.3 and −4.2 points, dialogue +4.3 and +3.3 points, all four significant after Holm's correction over the four | `floor_dialogue_oracle` with `--compare` |
| at least five models; 94.0% | Agreement of systems on the default reading (259 pairs) | `interaction.a6_guesses` |
| 64.0% | The same share if each leaning system chose its reading at random (the mean over the 259 pairs of the expected share of the more common reading) | `interaction.a6_guesses` |
| TTR is 1.01 in every mode | Turns to Relevant | `interaction.a1_interaction_stats` |
| 7% and 17% | First clarification labelled Technical / Irrelevant later followed by a Relevant reply, all modes pooled | `interaction.a3_labels` |
| a quarter | SQL right after a first Technical / Irrelevant reply that is in the other interpretation | `interaction.a3_labels` |

## Conclusion

| Numbers | What they measure | Source |
| --- | --- | --- |
| 8 categories and 11 subcategories | Problematic categories and subcategories of the taxonomy | `python -m analysis.results` (main analysis) with `latex_tables` |
| 2,871 and 2,984 | Validated questions per dataset | `dataset_stats` |
| ten models | Evaluated system models | `python -m analysis.results` (main analysis) with `latex_tables` |
| 83.1% | Limitations: share of the sampled Ground Truth SQL queries that the human annotators judged correct (SQL correctness, both datasets; Table 9) | `human_annotation` |

## Appendix A (Comparison with Related Benchmarks)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 3,007 dialogues; ~2,800 conv.; 600 tasks | sizes of CoSQL, PractiQ, BIRD-Interact (literature) | stated in the text (design of the method or cited work) |
| 5,855 questions | ABISS size, both datasets, each interpretation counted | `dataset_stats` |

## Appendix B (Models, Decoding, and Compute)

| Numbers | What they measure | Source |
| --- | --- | --- |
| two NVIDIA H200 NVL GPUs | hardware of generation and benchmark | run record (launch script or run metadata), not a script |
| vLLM 0.32.0 | engine version | run record (launch script or run metadata), not a script |
| tensor parallelism 2 | engine setting | run record (launch script or run metadata), not a script |
| 32,768 tokens | context length of every engine | a setting in the code, not a script |
| 85% of each GPU's memory per engine; 75% for every engine in the runs of the five smaller tested systems | `gpu_memory_utilization` | run record (launch script or run metadata), not a script |
| 8,192 tokens for every role | free-answer budget | run record (launch script or run metadata), not a script |
| up to three attempts; a single attempt per turn | council tries; tested-system tries | a setting in the code, not a script |
| GPT-OSS 1.0/1.0; Qwen3.5 1.0/0.95/20/pres. 1.5; Nemotron 1.0/0.95; Qwen3.8-Flash 1.0/0.95/20 | sampling of the free answer (temperature/top-p/top-k/penalty) | run record (launch script or run metadata), not a script |
| Qwen2.5-32B and Coder-32B 0.7/0.8/20/rep. 1.05; Gemma 1.0/0.95/64; Mistral-Small 0.15; Qwen2.5-7B 0.7/0.8/20/rep. 1.05 | sampling of the free answer (temperature/top-p/top-k/penalty) | run record (launch script or run metadata), not a script |
| Claude Haiku 5.5: -- (no sampling values) | sampling of the API system, which Anthropic's API does not take | run record (launch script or run metadata), not a script |
| 6B of 125B core; 51B n-gram tables; 4B MTP head | Qwen3.8-Flash parameter counts | a setting in the code or the run, or text |
| 216 of its 8,216 conversations (2.6%) | Qwen3.8-Flash conversations with a budget hit | `crosscuts.operations` |
| 0.3 (GT) to 3.5 points (Taxonomy-Free) | FB loss on unanswerable questions, vs its other conversations of the same subcategory | `crosscuts.operations` |
| 0.8 to 1.2 points | EX cost of Qwen3.8-Flash's budget hits, answerable and ambiguous questions together, vs its other conversations of the same subcategory | `crosscuts.operations` |
| tenth system; one request per answer; effort "high" | Claude Haiku 5.5's protocol: Anthropic's Messages API, output constrained to the step's JSON format, requested reasoning effort | run record (launch script or run metadata), not a script |
| 1.6% to 2.8%; 5% to 6% | Claude Haiku 5.5's answers that record zero reasoning tokens (refused requests, which give no answer, left out): main part and floor per dataset (1.6, 2.0, 2.2, 2.8); oracle (5.0, 6.1) | `api_requests` on Claude Haiku 5.5's result files |
| six requests, all on ABISS-BIRD; one classification and two responses in the main part and in the floor | Claude Haiku 5.5's requests that Anthropic's safety classifier refused (finish reason "refusal") | `api_requests` on Claude Haiku 5.5's result files |
| seven other tested systems | roles table caption: the tested systems outside the council, Claude Haiku 5.5 included | a setting in the code or the run, or text |
| 3-second scoring limit | SQL time limit of scoring and of the challengers of Stages 5-7 | a setting in the code, not a script |

## Appendix C (Validation Stage Details)

| Numbers | What they measure | Source |
| --- | --- | --- |
| ten stages / "The ten validation stages" | number of validation stages | stated in the text (design of the method or cited work) |
| "1--1 tie" | a tie between the two council members other than the writer | stated in the text (design of the method or cited work) |
| 3-second scoring limit | SQL time limit of scoring and of the challengers of Stages 5-7 | a setting in the code, not a script |
| 1.5 seconds, half of the scoring limit | Stage 2 time limit of Ground Truth SQL | a setting in the code, not a script |
| at most 25 columns | Stage 2 column limit | the default of the generation's `--max_reference_columns`, not a script |
| "top 10%", "three rows" | illustrative example, not a measurement | a setting in the code, not a script |
| first five rows | rows shown in the result preview | a setting in the code, not a script |
| longer than 100 characters | truncation of text values in the preview | a setting in the code, not a script |
| 2.1/2.6, 27.9/33.2, 7.4/7.4, 15.2/13.7, 2.5/2.2, 25.4/19.6, 4.7/3.1, 1.5/1.3, 2.3/2.1, 2.0/1.6 | questions a stage removes / questions entering it, BIRD/Spider | `stage_funnel` |
| 2.1/2.6, 34.7/41.2, 7.4/7.4, 20.5/19.1, 46.0/47.9, 36.9/29.5, 11.3/7.5, 4.0/3.3, 2.5/2.3, 2.0/1.6 | questions removed / questions the stage checks (length of the stage's `validities`), BIRD/Spider | `stage_funnel` |
| at most 2.8% (Stages 3, 7 to 10); higher at Stage 4; highest at Stages 5 and 6 | divergence: share of a council member's units (those it did not write) on which it alone would decide otherwise than the council, range over members | `council_disagreement` |
| no number: the strictest member changes with the stage (GPT-OSS alone would keep the largest share of the council's removals at Stage 3 and the smallest at Stage 4, Qwen3.5 the reverse) | Removals kept column of Table 7 | `council_disagreement` |
| 647 of the 921 (Stage 4) | removed units that rest on one counted member, because the two counted members decide differently | `council_disagreement` |
| four of six intervals above zero (Stage 4); all six above zero (Stage 6); two of 30 intervals exclude zero (Stages 3, 7 to 10); none excludes zero (Stage 5) | adjusted gap: the gap minus the two members' difference on the third member's units, with 95% bootstrap intervals | `council_disagreement` |
| 1,587 of the 33,938 | decisions of Stages 3 to 10 that the rule of each stage, applied to all three votes or SQL attempts, the writer's included, would change | `council_disagreement` |
| 268 Conflicting Knowledge questions | Stage 9 questions without a competitor, kept without votes (text) | `council_disagreement` |
| 95%; 10,000 rounds | interval level and bootstrap rounds of the council table (caption) | `council_disagreement` |
| Top part: Units, Removed, Changed, Removals kept and Divergence (three members), Stages 3 to 10 | the council table's top part, both datasets together | `council_disagreement` |
| Bottom part: Own and the adjusted gap to each other member (the gap minus the two members' difference on the third member's units), with its 95% interval, Stages 3 to 10 | the council table's bottom part, both datasets together | `council_disagreement` (the 48 adjusted gaps and their intervals from its "Adjusted gap" section; the 24 Own values from "The writer's own votes") |

## Appendix D (Dataset Composition and Human Evaluation)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 2,098 and 2,203 | distinct questions (ambiguous pair counted once) | `dataset_stats` |
| 50.2% and 52.1%; 36.8% and 35.5%; 12.9% and 12.5% | type shares over distinct questions | `dataset_stats` |
| 1,175 and 1,191 of the 1,716 combinations | filled (subcategory, database, style, level) cells / all cells | `dataset_stats` |
| all 11 databases, all three styles, all four requested difficulty levels | coverage of each subcategory in each dataset | `dataset_stats` |
| between 211 and 332; between 192 and 319 | questions per database (each interpretation counted) | `dataset_stats` |
| GPT-OSS 34.1/33.7, Qwen3.5 31.5/33.9, Nemotron 34.4/32.4 | writer shares of all questions (interpretations counted) | `dataset_stats` |
| 35.6, 31.7, 32.7 (BIRD); 35.8, 37.3, 26.8 (Spider) | writer shares of the balanced subsets (988 and 1,066 questions) | `dataset_stats` |
| 55.0% and 58.1%; 25.9% and 25.7%; 19.2% and 16.1% | measured level equal to / lower than / higher than the requested level, evaluated solvable questions | `dataset_stats` |
| 1,980 candidates per level and dataset | candidates written per requested level (7,920 written questions per dataset over the four levels) | `stage_funnel` |
| 49.8/53.3, 38.0/36.6, 30.4/33.4, 26.9/27.4 | share of the 1,980 candidates per requested level that pass | `dataset_stats` |
| 39.0/45.3, 45.2/40.1, 7.2/5.7, 8.6/8.9 | measured-level distribution, solvable questions of the balanced subsets | `dataset_stats` |
| bar heights per subcategory | questions per subcategory and dataset (each interpretation counted) | `category_figure` |
| BIRD / Spider / both, n per dataset: realism 93.3/96.7/95.0 (60); style 100.0/100.0/100.0 (65); category 93.8/87.7/90.8 (65); disambiguation 88.6/87.1/87.9 (70); SQL 73.8/92.5/83.1 (80); feedback 85.0/100.0/92.5 (20); both readings natural 91.4/77.1/84.3 (35); ambiguity matches category 94.3/97.1/95.7 (35); truly unanswerable 95.0/100.0/97.5 (20); assigned type recognized 93.8/87.7/90.8 (65) | Human evaluation of 130 questions (Table 9) | `human_annotation` |

## Appendix E (Simulated User Agent)

| Numbers | What they measure | Source |
| --- | --- | --- |
| "two stages", "all three labels", "the same three large models" | design of the simulated user | a setting in the code, not a script |
| after three leaking attempts | leak retries before the next council member answers | a setting in the code, not a script |
| 220 turns; 51 strata, at least one turn each; 31,891 turns; 112 written replies | audit of the simulated user: judged turns, strata, all turns of the nine open systems' main part on answerable and ambiguous questions, replies judged for grounding, completeness, leakage and style | `human_annotation` |
| six dimensions | judged dimensions: the label on each turn, the five others on the 112 Relevant and Technical replies | `human_annotation` |
| 70.2% vs 98.4%; 13.6% of the turns, 4.0 of the 5.4 points of label error | label correctness, split vs unanimous council votes (weighted); the split votes' share of the turns and of the label error | `human_annotation` |
| 62.9% (Irrelevant), 8.3% of the turns, 3.1 points; 83.8% (Technical), 7.6% of the turns, 1.2 points; 99.0% (Relevant); 66.7% (Technical label turned Irrelevant), 0.7% of the turns, 0.2 points | label correctness by label (weighted); each label's share of the turns and of the label error | `human_annotation` |
| none | answers that leak SQL or schema details (0 of the 112 written replies) | `human_annotation` |
| 94.6, 97.9, 99.0, 100.0, 99.8, 100.0 | weighted shares: label, grounding, completeness, no leakage, natural style, consistent style (Table 10) | `human_annotation` |

## Appendix F (Relaxed SQL Equivalence Criteria)

| Numbers | What they measure | Source |
| --- | --- | --- |
| ten significant digits | float rounding of the equivalence check | a setting in the code, not a script |

## Appendix G (Metric Definitions and Intervals)

| Numbers | What they measure | Source |
| --- | --- | --- |
| (no measured number; indicator 1/0, positions counted from 1) | Formal definitions of Rec., Cls., EX, FB, AIR, TTR | definition in analysis/results/metrics.py |
| 10,000; 95%; ten systems | Bootstrap rounds, interval level, Holm family example | `python -m analysis.results` (main analysis) |

## Appendix H (Token Use and Cost)

| Numbers | What they measure | Source |
| --- | --- | --- |
| two H200 GPUs | Hardware of the generation (caption) | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 2,871; 455.1M (179.8M); 84.3M; 158,527; 29,353; 20.7 | Generation, ABISS-BIRD | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 2,984; 213.6M (57.8M); 79.4M; 71,584; 26,599; 14.5 | Generation, ABISS-Spider | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 5,855; 668.7M (237.6M); 163.6M; 114,217; 27,949; 17.6 | Generation, both | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 3,046; 180.8M (61.9M); 68.6M; 59,349; 22,506; 14.6 | Qwen-only generation | `cost.generation_cost` (needs the usage logs, which do not ship) |
| about twice | BIRD vs Spider input per retained question | `cost.generation_cost` (needs the usage logs, which do not ship) |
| $0.15/$0.60; $0.26/$2.08; $0.08/$0.45 | Provider prices per million input/output tokens: GPT-OSS, Qwen3.5, Nemotron | the price file `analysis/paper/cost/prices_2026-11-15.json` |
| $350; $0.060 | Generation cost of both datasets through API providers, total and per retained question | `cost.generation_cost` (needs the usage logs, which do not ship) |
| $268 | Qwen3.5's share of the generation cost | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 100.1M of the 163.6M | Qwen3.5's output tokens vs all output tokens | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 28.6 H200 GPU-hours; $5.99; $171; $0.029 | Own-hardware time and cost of the generation | `cost.generation_cost` (needs the usage logs, which do not ship) |
| $0.022; $0.43; $0.86 | Per-question cost at Haiku 5.5 / GPT-6 Luna, Sonnet 5.5 / GPT-6.1 Sol, Opus 5.5 prices | `cost.generation_cost` (needs the usage logs, which do not ship) |
| $0.062; $0.069 | Per-question provider cost: Qwen-only generation vs three-model BIRD generation | `cost.generation_cost` (needs the usage logs, which do not ship) |
| 8,216 | Conversations per evaluated system | `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| 36.0M and 17.0M; 4,380 and 2,063 | Simulated user + graders tokens per evaluated system and per conversation | `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| $35.5; $11; $219; $438 | Cost of that side at council, Haiku/Luna, Sonnet/Sol, Opus prices | `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| 66M to 97M; 1.6M to 16.2M | An open tested system's own input and output tokens, range over the 9 systems | `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| $26.62; 202.5M and 12.7M; $13.82, 105.2M and 6.6M (main part alone) | Claude Haiku 5.5 as a tested system: cost through Anthropic's API of the main part, the floor and the oracle of both datasets, and their input and output tokens (of the main part alone: 63.8M + 41.4M input, 3.32M + 3.28M output) | `api_requests` on Claude Haiku 5.5's result files, at the Haiku price of `cost/prices_2026-11-15.json` |
| about 5.8 GPU-hours | Main benchmark part per evaluated system, own inference included | `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| $302 to $558; $32.9 to $55.7 | Generation of both datasets, and ABISS's side (simulated user and graders) of one evaluated system, at each council model's lowest and highest listed input and output prices (the `range` field of the price file) | `cost.generation_cost` and `cost.benchmark_cost` (needs the usage logs, which do not ship) |
| 15 November 2026 | Price reading date (Caveats) | the date in `cost/prices_2026-11-15.json` |

## Appendix I (Per-Subcategory Analysis)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 95% | interval level of Figure 4's error bars | `python -m analysis.results` (main analysis) with `latex_tables` |
| all bars and error bars (13 subcategories x GT/Pred x 2 datasets) | per-subcategory EX (answerable, ambiguous) and FB (unanswerable), mean of 10 systems, with 95% bootstrap intervals | `python -m analysis.results` (main analysis) with `latex_tables` |
| 95% (caption) | same | `python -m analysis.results` (main analysis) with `latex_tables` |
| "a quarter ... or fewer" | Predicted-mode type recall (recognized as ambiguous) of Attachment and Scope Ambiguity: mean over 10 systems: BIRD 13.7 and 10.3, Spider 12.4 and 24.6 | `diagnosis.a04_confusions` |
| 13 to 25 points | GT minus Predicted EX of Attachment and Scope Ambiguity, both datasets | `python -m analysis.results` (main analysis) with `latex_tables` |
| GPT-OSS, Qwen3.5, Nemotron and Qwen3.8-Flash; the open systems of 7B to 32B | the four large systems and the other five (Claude Haiku 5.5, whose size is not public, in neither) | `size_groups` (its groups) |
| 14% to 51%; 5% to 20% | Predicted-mode share recognized as ambiguous of Attachment, Scope, Entity Ambiguity and Lexical Overlap, both datasets, range over the four: the four large systems (14.4 to 51.1); the other five (4.6 to 20.4) | `size_groups` |
| 13% to 38% | Type recall (recognized as ambiguous), Predicted mode, mean over 10 systems: Attachment 13.0, Scope 17.7, Lexical Overlap 18.6, Entity 37.5 | `diagnosis.a04_confusions` |
| 3 to 4 points; 18 to 19 points | GT minus Predicted FB of Missing Relationships, per dataset: the four large systems (4.3 and 2.7); the other five (17.9 and 19.3) | `size_groups` |
| 17% (ABISS-BIRD) and 11% (ABISS-Spider) | share of Missing Relationships conversations in GT mode that end in SQL (mean over 10 systems) | `unanswerable.analysis` |
| about a third | Taxonomy-Free share of Missing External Knowledge and Missing Relationships conversations that end in SQL, the two datasets together | `unanswerable.analysis` |
| 64% | share of SQL answers to MEK questions (main part, all modes, both datasets) that use a number, in a comparison or a LIMIT, absent from the question and its evidence | `unanswerable.exec_unans_sql` |
| 1,000 (in "a reputation of at least 1,000 for a gold badge") | example of an invented threshold in a system's SQL | the SQL of one conversation in the tables that `flatten` writes |
| 78% | share of the Missing External Knowledge SQL answers with an invented number that return rows (544 of 696) | `unanswerable.exec_unans_sql` |
| 62.4% to 74.1% (ABISS-BIRD), 74.8% to 83.5% (ABISS-Spider) | MEK FB in Taxonomy-Free (`no_taxonomy`) and Taxonomy-Only (`no_category`) | `python -m analysis.results` (main analysis): `summary.json`, field `per_subcategory/<dataset>/no_taxonomy|no_category/Missing External Knowledge/average/value` |
| 93.9% and 94.1% | MEK FB in GT mode | `python -m analysis.results` (main analysis) with `latex_tables` |

## Appendix J (Further Results)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 90.0% (BIRD) and 90.2% (Spider) | Cls/Rec: correct subcategory given a correct type, mean over systems | `diagnosis.a02_claims` |
| 26% (Section 6.2); 26% to 27% (Appendix J) | Cls/Rec of a uniform choice among the subcategories of the recognized type, mean over systems: BIRD 26.7, Spider 26.2 | `diagnosis.a02_claims` |
| 94% to 95% (ambiguous), 83% to 84% (unanswerable), 96% to 97% (answerable); 14%, 25%, 50% | Subcategory accuracy among the questions whose type was recognised, pooled over models, on each dataset, and the uniform choice within each type | `diagnosis.a02_claims` (table "Subcategory accuracy among questions whose type was recognised, by true type") |
| 98% to 99%; 85% to 89% | Type recall (Predicted, pooled): answerable, unanswerable | `diagnosis.a02_claims` |
| 58% and 59%; 36% and 42% | Type recall of ambiguous questions (Predicted), ABISS-BIRD and ABISS-Spider: the four large systems (57.5, 58.8); the other five (36.4, 41.6) | `size_groups` |
| 53.8% (twice) | Ambiguous share of each evaluated set = Rec. of a constant "ambiguous" | `diagnosis.a02_claims` |
| 64%; 60% | Ambiguous: conversations that open with a clarification without a label (Taxonomy-Free), both datasets: the other five (64.2); the four large systems (60.1); compared in words with the classifier recall of the row above | `size_groups` |
| 0.8% to 28.4% | Ask rate in Predicted mode on the ambiguous questions that the system's own classifier calls answerable, range over the ten systems, both datasets | `interaction.a1_interaction_stats` |
| 10%, against 15% to 20%; 18%, against 45% to 47% | Same ask rate in Pred. (in Tax.-Only and Tax.-Free), both datasets, plain means over systems: the four large systems; the other five | `size_groups` (Appendix J, Diagnosis) |
| ρ = −0.57; −0.67 | Spearman correlation between the Predicted-mode ask rate on the ambiguous questions that the system's own classifier calls answerable and Rec., per system: over the nine open systems; over the ten systems | `interaction.a1_interaction_stats` |
| for the smaller systems, over both label-free modes; for the large ones, over the Taxonomy-Free mode | Table 1 FB, Pred. minus Tax.-Only and minus Tax.-Free, per dataset, group means with the 95% bootstrap interval: the four large systems +1.7 [−0.1, +3.6] and +0.8 [−0.8, +2.5] over Tax.-Only, +5.6 and +5.1 over Tax.-Free; the other five +9.3 and +8.6 over Tax.-Only, +8.4 and +7.8 over Tax.-Free | `size_groups` |
| 70% | Unanswerable: conversations that open with feedback (Taxonomy-Free), compared in words with the classifier recall of the type-recall row | `diagnosis.a05_systems` |
| three of the four; the best open system in the fourth | GPT-OSS's bold marks in the Predicted EX and FB columns of Table 1, and its ABISS-Spider Predicted EX (75.6), the highest of the 9 open systems | `python -m analysis.results` (main analysis) with `latex_tables` |
| 83.9% vs 84.3% | Qwen3.8-Flash EX after a Relevant reply in the Ground Truth mode vs its oracle on the same conversations | `interaction.a2_decomposition` |
| 9 to 24 EX points; 14 to 24 and 9 to 12 | Spider − BIRD ambiguous EX in GT, range over systems (the open systems of 7B to 32B parameters 13.5 to 23.8, the others 9.4 to 12.2) | `crosscuts.dataset_differences` |
| 92.5% and 73.8% | SQL correctness of the annotated sample, ABISS-Spider and ABISS-BIRD (Table 9), quoted in the paragraph on the datasets | `human_annotation` |
| for any system in the GT and Predicted modes | FB (as in Table 1), Spider − BIRD per system: after Holm's correction over the ten systems, no difference in either mode | `crosscuts.dataset_differences` |
| 0.5% to 1.5% | SQL errors + time-outs, share of solvable conversations, four large systems | `crosscuts.operations` |
| 4.3% to 15.7% | Same, other five systems | `crosscuts.operations` |
| 88% versus 73% | Simple or moderate SQL: ambiguous interpretations vs answerable questions, evaluated sets of both datasets | `crosscuts.difficulty_style` |
| 9.4 vs 5.2 points | Ambiguous − answerable EX, GT, BIRD, reweighted vs raw | `crosscuts.difficulty_style` |
| 3 of 28 comparisons; better once | Qwen2.5-Coder-32B vs Qwen2.5-32B, Holm over 28 | `paired_comparison` |
| 77.1% and 77.9% | Ambiguous EX, Pred. vs GT, on conversations whose own classification is ambiguous, pooled over systems and datasets (5,533 per mode) | `interaction.a1_interaction_stats` |
| 10.5% vs 2.0% | SQL on unanswerable questions the own classifier calls unanswerable, TaxFree vs Pred, both datasets | `unanswerable.analysis` |
| up to 18 points more or 15 less | Taxonomy-Only − Taxonomy-Free ask rate per system, on the ambiguous questions of both datasets together (Qwen2.5-7B +17.9, Mistral −15.3) | `interaction.a1_interaction_stats` |
| 50% and 41%; 3% | GT conversations ending in SQL on misread unanswerable questions: GPT-OSS, Nemotron; Qwen2.5-32B | `label_overrule` |
| r = 0.95 | Correlation across systems of the FB gain from the correct label with misread share × followed share | `label_overrule` |
| 58% to 60%; 30% to 32% | Floor, GT: feedback on ambiguous questions, ABISS-BIRD and ABISS-Spider: the four large systems (58.4, 59.8); the other five (29.7, 32.1) | `size_groups` |
| 4.0 of 6.7 points | GT oracle − main gap and the part from conversations without a clarification | `interaction.a2_decomposition` |
| 13 to 15 of 16 to 18 points | Same, other modes | `interaction.a2_decomposition` |
| 1 to 2 points | Part from conversations with no Relevant reply | `interaction.a2_decomposition` |
| 5.5 of its 8.1 points | Claude Haiku 5.5's GT oracle − main gap and the part from conversations without a clarification, over both datasets | `interaction.a2_decomposition` on Claude Haiku 5.5's flattened result files (unrounded sums of its paths) |
| 2.3 to 3.7 points; 1.0 to 2.9 points | Oracle − main EX after a Relevant reply, on the same conversations, range over the modes: the four large systems (GT 2.8, Pred. 3.3, Tax.-Only 3.7, Tax.-Free 2.3); the other five (1.0, 1.9, 2.2, 2.9) | `size_groups` |
| 4.0 to 8.6 of 8.7 to 12.0 points | Their no-ask contribution on each dataset and their gap to their own oracle | `interaction.a8_robustness` |
| 65% to 95%; 15% to 37% | First clarification uses a word that distinguishes the two interpretations' hidden knowledge: Relevant vs non-Relevant first clarifications, Attachment, Entity, Lexical Overlap and Scope questions | `interaction.a8_robustness` |
| 3% to 4% | Ask rate on answerable questions with a label (GT, Pred), per dataset, mean over systems | `interaction.a5_overasking` |
| 4% to 7%; 22% to 27% | Same without a label (Tax.-Only, Tax.-Free), per dataset: the four large systems (4.4 to 6.7); the other five (22.1 to 26.6) | `size_groups` |
| from 2% for Qwen3.8-Flash to 42% for Qwen2.5-7B | Same, Taxonomy-Free, per system | `interaction.a5_overasking` |
| at least three; at least five; 259; 94.0% | A model leans to one reading of a pair when at least three of its SQL answers without a clarification (floor and dialogue, all modes) take one reading and they are not tied; pairs where at least five models lean; the mean share of those models that lean to the pair's common reading | `interaction.a6_guesses` |
| 51% vs 22%; at least 90% | No-ask rate on strong-default pairs vs other pairs, among the pairs with at least ten floor answers that take either reading, all modes | `interaction.a8_robustness` |
| 1.7%; about half Qwen2.5-7B's | Ambiguous conversations that reach the three-clarification limit | `interaction.a4_turns` |
| 51% against 24% | SQL on unanswerable questions where the system asked: main vs floor on the same system, mode and question, all modes and both datasets, mean over the 10 systems | `size_groups` (`unanswerable.analysis` prints the per-system shares and the pooled 45.2 versus 30.2) |
| 0.1% and 0.3% | floor, Ground Truth mode: ambiguous pairs resolved for both users (both conversations right, a hedge not), ABISS-BIRD and ABISS-Spider, mean over systems (their floor EX is in Section 6.4) | `pair_resolution` |
| 8.7% and 10.5%; 40.3% and 47.7% | Predicted mode: resolved Attachment and Scope Ambiguity pairs (mean of the two datasets); their EX (mean of the two datasets); mean over systems | `pair_resolution` |
| about half; a quarter or less | resolved pairs over the independence null (pairs that two independently answered interpretations would resolve at each system's share of right conversations), Attachment and Scope Ambiguity, mean of the two datasets: the four large systems (0.50, 0.53); the other five (0.21, 0.25) | `size_groups` (`pair_resolution` prints the null over the 10 systems, 17.7% and 23.2%) |
| at most 0.9%; 31% to 37% | main part: conversations that take the other interpretation after a Relevant reply / without a clarification, per dataset and mode, mean over systems (the ten-system output prints 0.9% and 31.2% to 37.3%) | `pair_resolution` |

## Appendix K (Checks of the Scores)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 97.1% and 98.6% | Graders' acceptance of feedback given on unanswerable questions, min and max over the 8 dataset × mode cells, pooled over the ten systems | `diagnosis.a03_conditional` |
| 80.9% to 94.0% (ABISS-BIRD) | Share of unanswerable questions that end in feedback, Taxonomy-Free vs Ground Truth | `diagnosis.a03_conditional` |
| 83.9% to 96.0% (ABISS-Spider) | Same, ABISS-Spider | `diagnosis.a03_conditional` |
| 200; 25; 19,751; 95.0% | Graded feedback answers checked by the two annotators (25 per dataset and number of accepting graders), weighted to the 19,751 graded feedbacks of the nine open systems; agreement with the graders' majority | `human_annotation` |
| most disagreements | Answers that the graders accept and the annotators reject, of all disagreements: 35 of 42 | `human_annotation` |
| 99.5% | Share of grader verdicts that a second run repeats (weighted) | reruns of the graders (not released) |
| 97.4% (BIRD) and 96.3% (Spider) | Generic sentence accepted on Improper Questions | `checks.controls` |
| 34.2% and 19.5% | Generic sentence accepted on Missing External Knowledge | `checks.controls` |
| at most 9.2% | Generic sentence accepted on Missing Schema Elements (MEA 9.2/4.9, MR 5.3/1.2) | `checks.controls` |
| 1.6% and 2.7% of the nine open systems' pairs; 0.7% and 1.7% of Claude Haiku 5.5's | Feedback of a random other question accepted (donor control): the accepted share of the nine open systems' pairs, and of the pairs of Claude Haiku 5.5's feedback, ABISS-BIRD (1,133 pairs) and ABISS-Spider (1,263 pairs) | `checks.controls`, on the donor-control files of the nine open systems and of Claude Haiku 5.5 |
| 6.8% and 7.2%; 5.5% and 7.8% for Claude Haiku 5.5 | Feedback of another question on the same database accepted (donor control with the donor of the same database), the same pairs' counts, ABISS-BIRD and ABISS-Spider | `checks.controls` on the files `donor_db_id_*.json` of the nine open systems and of Claude Haiku 5.5 |
| 11,286 pairs (the nine open systems' runs); 1,542 pairs, +0.6 and −0.4 points (Claude Haiku 5.5, no seed) | pairs of main-part conversations whose Predicted and Ground Truth modes ran the same prompt (correct classification) | `repeated_prompts` |
| 4.1% | pairs whose two scores differ | `repeated_prompts` |
| at most 2.4 points | largest difference between the two runs' scores of a system on a dataset, on these pairs | `repeated_prompts` |
| 61% vs 45% (Qwen3.5), 60% vs 63% (GPT-OSS), 22% vs 32% (Nemotron) | When the two other members disagree and one of them votes Relevant, share of the member's deciding votes that are Relevant, own system vs the other nine systems | `checks.self_votes` on the main council-tracking files of the ten systems |
| about 19 of 3,143 | Qwen3.5 turns that would get another label at its rate on the other systems (its 120 deciding votes × (73/120 − 938/2,076) = 18.8) | `checks.self_votes` on the main council-tracking files of the ten systems |
| 97% to 100% | Feedback votes favourable, own system and others (97.3% to 99.7%) | `checks.self_votes` on the main council-tracking files of the ten systems |
| +1.8, −0.2, −1.1 | Own-question advantage vs the seven outside systems: GPT-OSS, Qwen3.5, Nemotron | `own_question_check` |
| 95% intervals all include zero | Per-system intervals | `own_question_check` |
| +0.2 (−0.8 to +1.1) | Mean of the three advantages | `own_question_check` |
| +0.2 (−1.0 to +1.5) | Same with the other three large systems as baseline | `own_question_check` |
| −2.0 (−4.5 to +0.6) | Qwen3.8-Flash on Qwen3.5's questions | `own_question_check` |
| about one point | Upper end of the mean interval | `own_question_check` |
| 24.8% and 17.9% | Solvable questions kept by a single Stage 6 witness, BIRD and Spider | `witness_check` |
| the easiest for every system | EX on ambiguous BIRD GT interpretations is highest with 3 reproducing council models, for each of the 10 systems | `size_groups` |
| 81.1%, 56.5%, 41.2% | Council systems' EX on ambiguous BIRD GT by 3, 2, 1 reproducing council models | `witness_check` |
| 71.9%, 39.8%, 36.1% | Same for the seven outside systems | `witness_check` |
| +4.5, +1.9, +0.0 | Witness advantage net of the outside systems' gap: GPT-OSS, Qwen3.5, Nemotron | `witness_check` |
| +2.1 (−4.5 to +9.0) | Mean of the three | `witness_check` |
| +5.2 (+1.9 to +8.4) | The same mean over both datasets and all four modes of the main part | `witness_check` |
| 0.2 to 1.0 points; leads of 4.7 to 17.0 points | Change of a council system's EX lead over the seven outside systems without the questions that it alone let in (only witness), Predicted and Ground Truth, per dataset, and the leads with all questions | `witness_check` |
| 0.4 to 0.9 points; far less than the 8.4 and 11.2 points | The same change in the Ground Truth mode only, against Qwen3.5's Ground Truth EX gain over GPT-OSS and Nemotron in the Qwen-only comparison (Table 13) | `witness_check` (its Ground Truth lines) and `qwen_only.qwen_only_test` |
| 69 of the 79 | Hedgeable Lexical Overlap pairs, both datasets | `hedges` (hedgeable share per subcategory, times the 79 pairs) |
| 34 to 47 of the 79 | Hedgeable pairs in Conflicting Knowledge (34), Entity Ambiguity (36), Missing User Knowledge (47) | `hedges` (hedgeable share per subcategory, times the 79 pairs) |
| at most 3 | Hedgeable pairs in Attachment (3), Lexical Vagueness (2), Scope (0) | `hedges` (hedgeable share per subcategory, times the 79 pairs) |
| 4.7% (1,340 of 28,387) | Hedges among correct ambiguous answers, all modes | `hedges` |
| 29.9% (1,295 of 4,333) | Hedges among correct Lexical Overlap answers | `hedges` |
| at most 0.8% | Hedge share in every other subcategory (max Attachment 24/2,883) | `hedges` |
| 97% | Hedges in conversations without a Relevant reply | `hedge_effects` |
| second to eighth; rises to second (ten systems, with Claude Haiku 5.5: 80.4, 66.5, 22 hedges) | Ranks of Qwen3.5 and Qwen2.5-32B without hedges | `hedges` |
| 5.8 to 6.6; 2.2; at most 0.9 | Hedge effect on mean ambiguous EX: Spider outside GT, Spider GT, BIRD | `hedge_effects` |
| 15.2 instead of 10.9 | Spider GT − Pred ambiguous EX without and with hedges | `hedge_effects` |
| 158 | Lexical Overlap conversations per system in GT, both datasets | `hedges` |
| 83.5, 75.3, 13 | Qwen3.8-Flash: LO EX, w/o hedges, hedges | `hedges` |
| 82.9, 64.6, 29 | Qwen3.5 | `hedges` |
| 77.2, 68.4, 14 | GPT-OSS | `hedges` |
| 75.3, 65.2, 16 | Nemotron | `hedges` |
| 75.3, 73.4, 3 | Qwen2.5-32B | `hedges` |
| 73.4, 68.4, 8 | Gemma-3-27B | `hedges` |
| 72.8, 66.5, 10 | Qwen2.5-Coder-32B | `hedges` |
| 70.9, 59.5, 18 | Mistral-Small-24B | `hedges` |
| 51.3, 44.3, 11 | Qwen2.5-7B | `hedges` |

## Appendix L (Qwen-Only Comparison)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 988 | Qwen-only evaluated set | `qwen_only.qwen_only_test` |
| three samples per generation request | Qwen-only generation setting | a setting of the Qwen-only generation (three samples per request) |
| 95% | Interval level of the fixed test | `qwen_only.qwen_only_test` |
| 988 | Questions in each set (caption) | `qwen_only.qwen_only_test` |
| −1.6, +6.8, −4.3; +8.4 [+3.5, +13.1]; +11.2 [+6.2, +16.1]; holds | EX, GT: changes and Qwen3.5's change minus others' | `qwen_only.qwen_only_test` |
| −2.0, +0.3, −3.3; +2.3 [−2.5, +7.1]; +3.6 [−1.2, +8.6]; undecided | EX, Pred | `qwen_only.qwen_only_test` |
| −3.0, −2.2, −7.0; +0.8 [−3.7, +5.2]; +4.8 [−0.5, +10.0]; undecided | FB, GT | `qwen_only.qwen_only_test` |
| −5.3, −3.6, −8.5; +1.7 [−3.1, +6.5]; +4.8 [−0.5, +10.1]; undecided | FB, Pred | `qwen_only.qwen_only_test` |
| eight differences; both GT EX differences pass (corrected p 0.010 and 0.002) | Holm's correction over the eight differences of Table 13 | `qwen_only.qwen_only_test` |
| 73.7% → 87.5%; 86.2% → 80.3%; 84.9% → 77.0% | Answerable EX, GT, main → Qwen-only: Qwen3.5, GPT-OSS, Nemotron | `qwen_only.qwen_only_test` |
| more than half | Ambiguous part of Qwen3.5's EX gain in GT | `qwen_only.qwen_only_test` |
| 73.7% vs 79.6% | Qwen3.5 main answerable EX, GT vs Pred | `python -m analysis.results` (main analysis): `summary.json` under `runs`; also printed by `crosscuts.dataset_differences` and `qwen_only.qwen_only_test` |
| 145 of the 152; 73.8% and 80.7% | Qwen3.5's answerable ABISS-BIRD questions on which both modes ran the same prompt; EX of the Ground Truth and the Predicted run on them | `repeated_prompts` |
| 92.6% | Relevant share of the three systems' clarifications on ambiguous questions, GT: Qwen3.5 alone (1,328 of 1,434) and the council on the main set (1,284 of 1,387) | `qwen_only.qwen_only_test` |
| −3.7, +5.4, −2.6; +9.0 [+4.1, +14.0]; +8.0 [+2.8, +13.2]; yes | EX GT data step | `qwen_only.data_and_user_steps` |
| +2.1, +1.5, −1.7; −0.7 [−5.0, +3.6]; +3.2 [−1.3, +7.8]; undecided | EX GT user step | `qwen_only.data_and_user_steps` |
| −3.9, +0.7, −0.6; +4.6 [−0.2, +9.5]; +1.3 [−3.5, +6.1]; undecided | EX Pred data step | `qwen_only.data_and_user_steps` |
| +1.9, −0.4, −2.7; −2.3 [−5.9, +1.4]; +2.3 [−1.6, +6.3]; undecided | EX Pred user step | `qwen_only.data_and_user_steps` |
| −5.5, +0.3, −5.2; +5.8 [+1.1, +10.5]; +5.6 [+0.7, +10.4]; yes | FB GT data step | `qwen_only.data_and_user_steps` |
| +2.5, −2.5, −1.7; −5.0 [−8.9, −1.5]; −0.8 [−5.2, +3.4]; undecided | FB GT user step | `qwen_only.data_and_user_steps` |
| −6.7, −1.0, −8.6; +5.6 [+0.9, +10.4]; +7.5 [+2.1, +12.7]; yes | FB Pred data step | `qwen_only.data_and_user_steps` |
| +1.4, −2.6, +0.1; −3.9 [−8.1, +0.3]; −2.7 [−7.0, +1.7]; undecided | FB Pred user step | `qwen_only.data_and_user_steps` |
| 16 differences; only the two of the GT EX data step remain | Holm's correction over the 16 differences of Table 14 (adjusted p 0.006 and 0.033; the FB data step 0.11 to 0.26; the user step's interval below zero 0.084) | `qwen_only.data_and_user_steps` (its check after the result) |

## Appendix M (Detailed Dialogue Statistics)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 95% intervals | interval level of Tables 15 and 16 | `python -m analysis.results` (main analysis) with `latex_tables` |
| Table 15 (ABISS-BIRD), all cells, the Claude Haiku 5.5 rows included: Turns, Clar., Rel., Tech., Irrel., AIR, Reach, TTR and the larger of their two `ci` distances | dialogue statistics on ambiguous questions, per system and mode | `python -m analysis.results` (main analysis) with `latex_tables` |
| Table 16 (ABISS-Spider), all cells, the Claude Haiku 5.5 rows included: the columns of Table 15 and the larger of their two `ci` distances | dialogue statistics on ambiguous questions, per system and mode | `python -m analysis.results` (main analysis) with `latex_tables` |

## Appendix N (Prompts)

| Numbers | What they measure | Source |
| --- | --- | --- |
| 13 | number of subcategories | stated in the text (design of the method or cited work) |
| "here two" | turns in the shown example | the prompts in `agents/prompts/` and `users/prompts/`, not a script |
| five rows; 100 characters | result preview limits | a setting in the code, not a script |
| three clarification questions | clarification limit (`max_steps`) | run record (launch script or run metadata), not a script |
