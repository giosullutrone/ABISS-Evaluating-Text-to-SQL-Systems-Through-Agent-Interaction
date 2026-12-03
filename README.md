<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/logo-dark.svg">
  <img alt="ABISS" src="docs/figures/readme/logo-light.svg" width="260">
</picture>

**Evaluating Text-to-SQL Systems Through Agent Interaction**

[![arXiv](https://img.shields.io/badge/arXiv-2607.23340-b31b1b?logo=arxiv&logoColor=white)](https://arxiv.org/abs/2607.23340) [![EACL 2027 Findings](https://img.shields.io/badge/EACL%202027-Findings-1f6feb)](https://arxiv.org/abs/2607.23340) [![ABISS-BIRD](https://img.shields.io/badge/dataset-ABISS--BIRD-ffcc4d?logo=huggingface&logoColor=black)](https://huggingface.co/datasets/giosullutrone/ABISS-BIRD) [![ABISS-Spider](https://img.shields.io/badge/dataset-ABISS--Spider-ffcc4d?logo=huggingface&logoColor=black)](https://huggingface.co/datasets/giosullutrone/ABISS-Spider)<br>
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776ab?logo=python&logoColor=white)](#install) [![Code: MIT](https://img.shields.io/badge/code-MIT-2ea44f)](LICENSE) [![Data: CC BY-SA 4.0](https://img.shields.io/badge/data-CC%20BY--SA%204.0-lightgrey)](https://creativecommons.org/licenses/by-sa/4.0/)

[Paper](https://arxiv.org/abs/2607.23340) · [Datasets](#reproduce-the-paper) · [Quick start](#three-ways-to-start) · [Docs](#documentation) · [Cite](#license-and-citation)

</div>

ABISS evaluates how Text-to-SQL systems handle questions that a single SQL query cannot simply answer: **ambiguous** questions, which need a clarification from the user, and **unanswerable** questions, which need an explanation instead of a query.

This repository holds the code of the EACL 2027 paper ([arXiv:2607.23340](https://arxiv.org/abs/2607.23340)). It has two pipelines. The **generation** writes and validates such questions for any SQLite database with a council of LLMs. The **benchmark** then tests systems in conversations with a simulated user and scores their final SQL or feedback.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/stats-dark.svg">
  <img alt="2,871 questions in ABISS-BIRD, 2,984 questions in ABISS-Spider, 13 categories of question, 10 validation stages, 3 council models, 10 tested systems" src="docs/figures/readme/stats-light.svg" width="880">
</picture>

## An example

*Could you tell me the average converted mana cost of all sets?* asks a user of BIRD's `card_games` database. *Of all sets* can mean one average for each set or one average over all sets combined, so the question has two meanings (a Scope Ambiguity), each with its own reference SQL. The simulated user knows one meaning, its hidden knowledge, and reveals it only when the system asks. Here are two conversations from the released results, one for each meaning, in which Qwen2.5-32B-Instruct has the question's category in its prompt (the Ground Truth category use):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/example-dark.svg">
  <img alt="The question Could you tell me the average converted mana cost of all sets? has two meanings: one average for each set, or one average over all sets combined. In both conversations the system asks whether the user wants the average for each set or a single combined average. The user who means each set gets a query grouped by set, the user who means all sets gets a single average, and Execution Accuracy counts both as correct" src="docs/figures/readme/example-light.svg" width="880">
</picture>

<details>
<summary>The example as text</summary>

<br>

| Meaning | The user's hidden knowledge | Reference SQL |
| --- | --- | --- |
| 1 | I want the average converted mana cost for each set, showing one value per set. | `SELECT AVG(convertedManaCost) AS avg_converted_mana_cost FROM cards GROUP BY setCode;` |
| 2 | I mean the single overall average converted mana cost across every card in every set combined. | `SELECT AVG(convertedManaCost) AS average_cmc FROM cards;` |

With a user who holds meaning 1:

> **User:** Could you tell me the average converted mana cost of all sets?
>
> **System:** Do you want the average converted mana cost for each set individually, or a single combined average across all sets?
>
> **User:** I mean the average converted mana cost for each set individually.
>
> **System:** `SELECT s.code AS set_code, AVG(c.convertedManaCost) AS avg_converted_mana_cost FROM cards c JOIN sets s ON c.setCode = s.code GROUP BY s.code;`

With a user who holds meaning 2:

> **User:** Could you tell me the average converted mana cost of all sets?
>
> **System:** Do you want the average converted mana cost for each set individually, or a single combined average across all sets?
>
> **User:** I want a single combined average across all sets.
>
> **System:** `SELECT AVG(convertedManaCost) AS average_converted_mana_cost FROM cards;`

In both conversations the council labels the clarification *Relevant*, and the final SQL returns the result of the user's meaning, so Execution Accuracy counts it as correct. Execution Accuracy compares what the queries return, not their text, so the first query counts as correct although it also returns each set's code.

</details>

## Three kinds of question

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/kinds-dark.svg">
  <img alt="Answerable: What is the average converted mana cost of all cards? The system should answer with SQL. Ambiguous: Could you tell me the average converted mana cost of all sets? The system should ask which meaning, then answer with its SQL. Unanswerable: What is the average price of each card on the secondary market? The system should explain why, with feedback" src="docs/figures/readme/kinds-light.svg" width="880">
</picture>

The taxonomy refines the three kinds into 13 categories (the paper's subcategories). Every example below is a question of the released ABISS-BIRD set on the same `card_games` database:

| Kind | Category | In one line | Example |
| --- | --- | --- | --- |
| Answerable | Answerable (Without Evidence) | one SQL query answers it, with no further information | *What is the average converted mana cost of all cards?* |
| | Answerable (With Evidence) | one SQL query answers it once the evidence resolves part of the question | *I would like to list the names of all cards that are classified as high rarity.* |
| Ambiguous | Conflicting Knowledge | the evidence gives incompatible definitions of the same concept | *Which cards are red?* |
| | Lexical Vagueness | a term has no precise boundary, so the selection criterion is open | *Retrieve the names and EDHREC ranks of all popular cards.* |
| | Missing User Knowledge | the meaning depends on a fact about the user that neither the database nor the knowledge base holds | *Could you tell me the release date of my favorite set?* |
| | Semantic Mapping Ambiguity (Entity Ambiguity) | a term matches similar attributes of different tables | *What is the date for each card?* |
| | Semantic Mapping Ambiguity (Lexical Overlap) | a term partly matches several columns or values of the same or a closely related entity | *Hey! Could you help me get the mana cost of every card? I'd love to see what they are.* |
| | Structure Ambiguity (Attachment Ambiguity) | a modifier can attach to the nearest noun only or to both nouns of a conjunction | *Retrieve the common and uncommon cards that have been reprinted.* |
| | Structure Ambiguity (Scope Ambiguity) | a quantified or plural phrase can be read in two ways | *Please indicate the total set size of all sets.* |
| Unanswerable | Improper Question | the question is unrelated to the database and the knowledge base | *Could you please provide the latest stock market prices for technology companies?* |
| | Missing External Knowledge | the meaning depends on domain facts, conventions or policies that neither the database nor the knowledge base holds | *Could you tell me which cards are part of the official 'Power Nine' set according to Wizards of the Coast?* |
| | Missing Schema Elements (Missing Entities or Attributes) | the schema has no table or column for key information | *What is the average price of each card on the secondary market?* |
| | Missing Schema Elements (Missing Relationships) | the entities exist, but no join path relates them as the question requires | *Which pairs of artists have collaborated on the same card?* |

The definitions that the prompts show are in [categories/](categories), and [docs/guides/ADD_CATEGORY.md](docs/guides/ADD_CATEGORY.md) explains how to add one.

## How ABISS works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/pipelines-dark.svg">
  <img alt="Generation: write, validate with a placeholder check and ten stages, keep 2,871 ABISS-BIRD and 2,984 ABISS-Spider questions; a question that fails a stage is removed. Benchmark: draw a balanced set of 988 and 1,066 questions, talk with the simulated user for at most three clarifications, score Recognition, Classification, EX and FB" src="docs/figures/readme/pipelines-light.svg" width="880">
</picture>

<details>
<summary>The two pipelines in words</summary>

<br>

**Generation.**

1. **Write.** For every combination of category, database, question style and difficulty, each council model writes candidate questions, and then the reference SQL of each candidate that has one.
2. **Validate.** A placeholder check and ten validation stages remove the candidates that fail: duplicates, references that do not execute or do not answer the question, questions that do not fit their category, and unanswerable questions that a council model can still answer.
3. **Vote.** The council votes in most stages, and the vote of a question's writer counts only when no other member takes part.
4. **Keep.** The questions that pass every stage form the question file.

**Benchmark.**

1. **Draw.** The benchmark draws a balanced set of questions and runs every tested system on each question in four *category uses*, which decide what the system's prompt says about the question's category.
2. **Talk.** At each turn the system asks a clarification question, answers with SQL, or answers with feedback. The simulated user, played by the council, labels each clarification question as Relevant, Technical or Irrelevant, and one council member answers it. After at most three clarifications, the system must answer.
3. **Score.** The evaluators score Recognition and Classification of the system's category prediction, Execution Accuracy (EX) of its SQL, and Feedback Accuracy (FB) of its feedback.

</details>

[docs/CONCEPTS.md](docs/CONCEPTS.md) explains these ideas in detail.

<details>
<summary>The paper's figure of the two pipelines</summary>

<br>

![The generation pipeline and the evaluation protocol of ABISS](docs/figures/pipelines.png)

</details>

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/readme/results-dark.svg">
  <img alt="Execution Accuracy of ten tested systems on ABISS-BIRD and ABISS-Spider, with the system's own category prediction and with the question's correct category; every system scores higher with the correct category" src="docs/figures/readme/results-light.svg" width="880">
</picture>

Execution Accuracy of each tested system with its own category prediction (Predicted) and with the question's correct category in its prompt (Ground Truth), from the released results. On ABISS-BIRD's ambiguous questions, the mean over the ten systems rises from 53.7% to 64.6%. [Reproduce the paper](#reproduce-the-paper) computes every table from the released files.

## Three ways to start

| Path | What it runs | Needs | Time |
| --- | --- | --- | --- |
| [The demo](#the-demo-no-gpu) | both pipelines end to end, with fake models on a small database | Python | seconds |
| [The paper's tables](#reproduce-the-paper) | the analysis on the released result files | Python and a 2.8 GB download | the download, then seconds |
| [The one-GPU recipe](#the-one-gpu-recipe) | a real generation on one BIRD database, a benchmark and the analysis | one H200 GPU of 141 GB | about half an hour |

## Install

ABISS needs Python 3.11 or later, and the paper's runs used Python 3.11.10.

```bash
pip install -r requirements.txt       # the code, the analysis and the CPU tests
pip install -r requirements-gpu.txt   # vLLM, for every run of a pipeline (needs a CUDA GPU)
pip install -r requirements-api.txt   # only for models behind OpenAI's or Anthropic's own API
```

The first two files pin the versions of the paper's runs and analysis.

> [!IMPORTANT]
> Every run of a pipeline needs `requirements-gpu.txt`, also the benchmark of a system behind an API, because the simulated user and the feedback graders always run on vLLM.

> [!NOTE]
> The databases and the models are not part of the repository: [docs/guides/ADD_DATASET.md](docs/guides/ADD_DATASET.md) explains where to get BIRD and Spider and how to lay them out.

<details>
<summary><b>Hardware and time</b> of the paper's runs and of the one-GPU recipe</summary>

<br>

[docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) gives the details of the paper's runs.

| Resource | The paper's runs | The one-GPU recipe |
| --- | --- | --- |
| GPUs | two H200 GPUs of 141 GB, which Qwen3.5 and Nemotron both need at the 32,768-token context | one H200 GPU of 141 GB, on which the recipe was measured |
| Model files | about 300 GB for the three council models | about 80 GB for GPT-OSS-120B and Qwen2.5-7B-Instruct |
| Generation | 28.6 GPU-hours for ABISS-BIRD and ABISS-Spider together | about 18 minutes on one H200 GPU, for one BIRD database |
| Benchmark | about 5.8 GPU-hours per tested system, both datasets and all four category uses | 13 to 18 minutes for one small system on the kept questions, all four category uses |

</details>

## Try it

### The demo (no GPU)

The pipeline test runs both entry points end to end with fake models on a small database, in a few seconds and without a GPU:

```bash
mkdir -p outputs
pytest tests/test_pipeline.py --basetemp=outputs/demo
```

pytest empties the folder of `--basetemp` at the start of every run. It then keeps every file that the runs wrote under `outputs/demo/pipeline0/`: the question file, the tracking files, the checkpoints, the manifest and the result file. [docs/TESTING.md](docs/TESTING.md) lists them, and [docs/OUTPUTS.md](docs/OUTPUTS.md) explains them.

The smallest run with real models is the GPU suite, which runs a tiny generation and a tiny benchmark on one database ([docs/TESTING.md](docs/TESTING.md#gpu-suite)).

### The one-GPU recipe

The whole pipeline also runs on one GPU: a generation on one BIRD database with GPT-OSS-120B as the whole council, a benchmark of a small system on the questions that it keeps, and the analysis.

> [!WARNING]
> The recipe was measured on one H200 GPU of 141 GB. A GPU of 80 GB is untested, and at the recipe's GPU shares it very probably leaves too little memory for GPT-OSS-120B.

1. Copy the machine-file template and replace every `__SET_ME__`.
2. For one GPU, set these values in the machine file (its comments explain each value):

   ```toml
   [generation]
   tensor_parallel_size = 1

   [benchmark]
   tensor_parallel_size = 1
   council_sleep_level = 1
   system_sleep_level = 2
   gpu_memory_utilization = 0.75
   ```

3. Set the vLLM environment of [Generate questions](#generate-questions).
4. Run the generation, the benchmark and the analysis:

   ```bash
   python do_question_generation.py --config configs/paper/generation_bird.toml --machine my_machine.toml \
     --db_ids california_schools --model_names /models/gpt-oss-120b --n_samples 3 \
     --intermediate_results_folder outputs/one_gpu/checkpoints/generation \
     --output_path outputs/one_gpu/questions.json
   python do_interaction.py --machine my_machine.toml --db_name bird_dev \
     --model_names /models/gpt-oss-120b --system_models /models/Qwen2.5-7B-Instruct \
     --sampling_overrides configs/sampling.json \
     --question_path outputs/one_gpu/questions.json \
     --output_paths outputs/one_gpu/qwen25_7b.json \
     --intermediate_results_folder outputs/one_gpu/checkpoints/benchmark
   python -m analysis.results --inputs outputs/one_gpu/qwen25_7b.json \
     --average-models Qwen2.5-7B-Instruct --output-dir outputs/one_gpu/tables
   ```

The generation writes three candidates for each subcategory, style and difficulty of the paper's protocol, 720 questions when the two meanings of an ambiguous candidate count apart, and validates them with the same ten stages. With GPT-OSS-120B as the only council model, it keeps about a third of the questions, in all 13 subcategories. The benchmark evaluates the tested system on every kept question in the four category uses, with GPT-OSS-120B as the simulated user and the feedback grader.

On one H200 GPU, the generation takes about 18 minutes, the benchmark 13 to 18, depending on how long the tested system's answers run, and the analysis a few seconds. Sleep mode keeps GPT-OSS-120B's engine in host memory between uses ([docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md#sleep-mode)), and 128 GiB of host memory were enough.

## Generate questions

Both entry points read their settings from a *protocol file*, with the settings that define a run, and a *machine file*, with the paths and the parallelism of your machine ([configs/README.md](configs/README.md)). [configs/paper/](configs/paper) holds the protocol files of the paper's runs.

Copy the machine-file template and replace every `__SET_ME__`. Then set the vLLM environment of the paper's runs: export the variables that [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md#the-environment-of-a-run) names, with the values that [scripts/common.sh](scripts/common.sh) gives them. Last, name the usage and trace logs and run the generation:

```bash
cp configs/machine.example.toml my_machine.toml
# export the vLLM environment of scripts/common.sh here
export ABISS_USAGE_LOG=outputs/logs/usage.jsonl ABISS_TRACE_LOG=outputs/logs/trace.jsonl
python do_question_generation.py \
  --config configs/paper/generation_bird.toml \
  --machine my_machine.toml \
  --intermediate_results_folder outputs/checkpoints/question_generation/bird \
  --output_path outputs/question_generation/bird_questions.json
```

The command generates questions for the 11 BIRD databases of the protocol file with the three council models, validates them, and writes the question file and its council-tracking file, `bird_questions_council_tracking.json`. It writes a checkpoint after each step into the intermediate folder, so the same command with `--resume` continues the run after a stop. `python do_question_generation.py --help` lists every option.

## Run the benchmark

```bash
python do_interaction.py \
  --config configs/paper/benchmark_bird.toml \
  --machine my_machine.toml \
  --question_path outputs/question_generation/bird_questions.json \
  --system_models /models/Qwen2.5-32B-Instruct \
  --output_paths outputs/interaction/bird_qwen25_32b.json \
  --intermediate_results_folder outputs/checkpoints/interaction/bird_qwen25_32b
```

The command draws the balanced question set of the protocol file and evaluates the tested system in the four category uses, with the three council models as simulated user and feedback graders. It writes the result file and its council-tracking file, and `--resume` continues a stopped run.

A tested system is a local model folder or a Hugging Face id, and its folder name must have an entry in [utils/model_configs.py](utils/model_configs.py). A model behind an API, or a system of your own that brings its own model, needs no entry ([docs/guides/ADD_SYSTEM.md](docs/guides/ADD_SYSTEM.md), [docs/guides/API_BACKENDS.md](docs/guides/API_BACKENDS.md)).

<details>
<summary><b>Eight reference queries</b> that the simulated user's SQL parser refuses</summary>

<br>

Eight reference queries of the released datasets do not parse with sqlglot, the SQL parser of the simulated user, although SQLite runs them: they compute a median with a subquery in LIMIT and OFFSET. A run whose question set includes one of them stops at its start-up check and names the question. They are:

- ABISS-BIRD: `q_f92f4ef6d161ca91_0`, `q_b10903d3e7116b4d_1` and `q_80aae2d8c8a392b4_1`
- ABISS-Spider: `q_cbc4faabbe771d5f_1` and `q_a62690e18d19264b_1`
- the Qwen-only set: `q_f452e4f288805577_0`, `q_f452e4f288805577_1` and `q_ee4f6781593271e5_0`

None of them is in the balanced question sets that the paper evaluates, so the paper's numbers are not affected. To run a set that includes one of them, remove it, with the other meaning of its pair, from a copy of the question file.

</details>

## Compute the tables

```bash
python -m analysis.results \
  --inputs outputs/interaction/bird_qwen25_32b.json outputs/interaction/spider_qwen25_32b.json \
  --average-models <the models to average over> \
  --output-dir outputs/tables
```

The analysis writes `summary.json`, with every score and its bootstrap interval, and `tables.md`, with the paper's tables ([docs/ANALYSIS.md](docs/ANALYSIS.md)).

> [!TIP]
> Name the result files one by one, because a glob of the results folder also matches the council-tracking files.

## Reproduce the paper

The generated datasets and the paper's result files are on Hugging Face, under CC BY-SA 4.0: [ABISS-BIRD](https://huggingface.co/datasets/giosullutrone/ABISS-BIRD) and [ABISS-Spider](https://huggingface.co/datasets/giosullutrone/ABISS-Spider). Their cards describe every file.

The commands below download both into one folder (2.8 GB), whose subfolders the two repositories share, and compute the paper's tables from the released result files, without a GPU:

```bash
hf download giosullutrone/ABISS-BIRD --repo-type dataset --local-dir released --exclude README.md
hf download giosullutrone/ABISS-Spider --repo-type dataset --local-dir released --exclude README.md
python -m analysis.results \
  --inputs $(ls released/runs/benchmark_v1.0.0/results/main_*.json | grep -v _council_tracking) \
  --average-models Mistral-Small-3.2-24B-Instruct-2506 NVIDIA-Nemotron-3-Super-120B-A12B-FP8 \
    Qwen2.5-32B-Instruct Qwen2.5-7B-Instruct Qwen2.5-Coder-32B-Instruct Qwen3.5-122B-A10B-FP8 \
    Qwen3.8-Flash-Next-FP8 claude-haiku-5-5 gemma-3-27b-it gpt-oss-120b \
  --output-dir outputs/paper_tables
```

The scripts of [analysis/paper/](analysis/paper) read the same folder. To test a system on the released questions, give a question file to the benchmark, for example `--question_path released/runs/generation_v1.0.0/questions/bird_dev_three_models.json`.

The launchers in [scripts/](scripts) run the paper's generation and benchmark with your machine file, and continue a stopped run with `RESUME=1`:

```bash
PYTHON=$(which python) MACHINE=my_machine.toml RUN_DIR=outputs/runs/generation \
  bash scripts/generation/run_three_model_generation.sh
```

[docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) describes every launcher, the engine settings of the paper's runs and the measurements behind them, the research constants, the seeds, what each run records, and when a run of your own can share a table with the paper's runs.

## Extend ABISS

| Guide | What it covers |
| --- | --- |
| [docs/guides/ADD_DATASET.md](docs/guides/ADD_DATASET.md) | run the pipelines on other SQLite databases |
| [docs/guides/ADD_MODEL.md](docs/guides/ADD_MODEL.md) | add a model to the council or as a tested system |
| [docs/guides/ADD_SYSTEM.md](docs/guides/ADD_SYSTEM.md) | evaluate a system of your own with `--system_class` |
| [docs/guides/API_BACKENDS.md](docs/guides/API_BACKENDS.md) | test a model behind a chat-completions server, OpenAI's API or Anthropic's API |
| [docs/guides/ADD_CATEGORY.md](docs/guides/ADD_CATEGORY.md) | add or change a category of the taxonomy |
| [docs/guides/EXTEND_PIPELINE.md](docs/guides/EXTEND_PIPELINE.md) | add a validation stage, an evaluator or a question style |

## Documentation

| Document | Contents |
| --- | --- |
| [docs/CONCEPTS.md](docs/CONCEPTS.md) | the council, the two-step decoding, the simulated user, the category uses, the metrics, and a glossary from the paper's terms to the code's |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | the code map, how each entry point runs, and the table of the validation stages |
| [docs/OUTPUTS.md](docs/OUTPUTS.md) | the fields of every file that a run writes |
| [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) | the paper's setup, the launchers, the settings and constants, the seeds, the run records and comparisons with the paper |
| [docs/ANALYSIS.md](docs/ANALYSIS.md) | the tables, their intervals and the controls of the feedback grading |
| [docs/TESTING.md](docs/TESTING.md) | the CPU tests, the contract tests and the GPU suite |
| [configs/README.md](configs/README.md) | the protocol and machine files and the sampling values |
| [analysis/paper/README.md](analysis/paper/README.md) | the scripts behind the numbers, tables and figures of the paper |
| [annotation_tool/README.md](annotation_tool/README.md) | the tool for the human annotation of questions, simulated-user turns, references and graded feedback |

<details>
<summary><b>Repository map</b></summary>

<br>

| Path | Contents |
| --- | --- |
| [do_question_generation.py](do_question_generation.py) | the entry point of the generation |
| [do_interaction.py](do_interaction.py) | the entry point of the benchmark |
| [categories/](categories) | the taxonomy: one class per category |
| [generators/](generators) | the generation pipeline: the writer prompts, the checkpoints and the difficulty of a reference |
| [validators/](validators) | the placeholder check and the ten validation stages, with their prompts |
| [agents/](agents) | the tested systems: the interface, the paper's system, its prompts and the plug-in loader |
| [users/](users) | the simulated user: labelling, answering and the leak check |
| [benchmarks/](benchmarks) | the benchmark runner, its checkpoint and the loading of the questions |
| [evaluators/](evaluators) | the metrics: Recognition, Classification, EX and FB |
| [dataset_dataclasses/](dataset_dataclasses) | the records: questions, conversations and the tracking files |
| [db_datasets/](db_datasets) | SQLite access, schema prompts, column descriptions and the EX comparator |
| [models/](models) | the model backends: vLLM, a chat-completions server, OpenAI's and Anthropic's APIs |
| [utils/](utils) | per-model settings, the protocol and machine files, balancing and run records |
| [analysis/](analysis) | the tables of the paper and the scripts behind its numbers |
| [configs/](configs) | the protocol files of the paper's runs, a machine-file template and the sampling values |
| [scripts/](scripts) | the launchers of the paper's runs |
| [examples/](examples) | an example plug-in system |
| [annotation_tool/](annotation_tool) | the human annotation tool |
| [tests/](tests) | the CPU tests, the contract tests and the opt-in GPU suite |

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) maps every module.

</details>

## Testing

```bash
pytest                    # the CPU tests, about 20 seconds
pytest tests/contracts    # the rules that every category, prompt and model entry must follow
pytest tests/gpu --gpu ...  # the opt-in GPU suite with real models
```

[docs/TESTING.md](docs/TESTING.md) explains each part and the options of the GPU suite.

## License and citation

The code is released under the MIT License ([LICENSE](LICENSE)), and the generated datasets and result files under CC BY-SA 4.0. BIRD, Spider and the model weights are not redistributed, and each is subject to its own terms. If you use ABISS, please cite the paper:

```bibtex
@inproceedings{sullutrone2027abiss,
  title     = {{ABISS}: Evaluating Text-to-{SQL} Systems Through Agent Interaction},
  author    = {Sullutrone, Giovanni and Sala, Luca and Aftar, Sania and Koutrika, Georgia and Bergamaschi, Sonia},
  booktitle = {Findings of the Association for Computational Linguistics: EACL 2027},
  year      = {2027}
}
```
