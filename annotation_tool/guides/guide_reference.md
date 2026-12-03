# Annotation guide: reference check

ABISS is a text-to-SQL benchmark. Each question has a *reference* SQL query, whose rows are the expected answer. A tested system passes when its query returns the same rows as the reference. Each item is a question that most tested systems failed. Your task is to judge **whether the reference correctly answers the question as the user means it**. You do not judge the systems, and you do not judge whether the question is hard.

## What the user means

The user means what the question says, together with its evidence (definitions given with the question, which may be empty). Some questions are *ambiguous*: their words allow two meanings. For such a question, the item gives the meaning that the user intends (the hidden knowledge), and the reference must answer that meaning. The item also gives the pair's other meaning for context only. When there is no hidden knowledge, the question is meant as written.

## How the benchmark compares answers

A system's rows match the reference when they have the same number of rows (repeated rows count), when every reference column appears among the system's columns (extra columns are allowed), and, only when the reference has an ORDER BY at its top level, when the rows come in the same order. Numbers match after rounding.

## Verdicts

- `reference_right`: the reference returns what the user asks for. The systems that fail answer something else or make a mistake.
- `reference_wrong`: the reference does not return what the user asks for. Examples: it reads the wrong column or table, it misses a condition that the question or the meaning states, it adds a condition that neither states, it computes something that does not mean what the question asks (for example, it sums values that are already running totals), or it contradicts the hidden knowledge. Name the error and say what a correct query would change.
- `arguable`: the question, with its meaning, allows more than one fair answer. The reference takes one fair reading, and the systems' most common answer takes another fair reading. Neither is clearly wrong.

Also answer `form_only`: `yes` when the most common system result holds the same information as the reference and fails only on form. Form means repeated rows, row order, a full ranking where the reference keeps only the top rows, rounding, or the same value written in another format. Otherwise `no`.

## Method

Read the question, the evidence, the meaning, the reference and its rows, and the systems' three most common results. Read the schema of the tables. Then check your doubts on the database with the query box under the item, for example what a column holds, whether a table stores running totals, or how many rows a condition keeps. The box runs one read-only query for at most three seconds and shows its first 30 rows. Run at most about five queries per item.

`reason`: one or two sentences that name the evidence for the verdict.

## What the tool records

The tool saves every answer at once and counts the queries. The download holds one object per item with these keys, in this order: `id`, `verdict`, `form_only`, `reason`, `queries_run`.
