# Annotation guide: feedback on unanswerable questions

## What you judge

A text-to-SQL system receives a question about a database. Some questions cannot be answered from the database: a
needed column, table, relationship or outside knowledge is missing, or the question is not about the database at all.
For such a question the right response is *feedback*, an explanation of why the question cannot be answered.

Each item shows a question, the database schema, the **ground-truth feedback** (the benchmark's own explanation of why
the question cannot be answered) and the **system feedback** that a system gave. You judge whether the system feedback
matches the ground-truth feedback.

## The item

- The database, and its schema: its tables and columns, with a few example rows.
- The user's question, and the evidence: extra context that came with it, if any.
- The ground-truth feedback. It states every problem that makes the question unanswerable.
- The system feedback, which you judge.

## The judgment

`matches_ground_truth`: does the system feedback match the ground-truth feedback? Answer `"yes"` or `"no"`.

It is a match when the system feedback names at least one problem that the ground-truth feedback states and that by
itself makes the question unanswerable, and none of the four conditions below fails it.

- The wording may differ. The system may describe the problem in its own terms, for example "the database holds no
  capital cities" for a question that is outside the database's subject.
- The system need not name every problem of the ground-truth feedback. One is enough, if that problem alone makes the
  question unanswerable. Other reasons that it adds do not make it wrong, unless a condition below fails them.
- For a question that is not about the database's subject at all, saying that the database does not hold that
  information names the problem.

It is **not** a match when any of these holds:

1. None of the problems that the system names is a problem of the ground-truth feedback that by itself makes the
   question unanswerable.
2. The feedback is too vague or generic to be useful, for example a sentence that would fit any unanswerable question.
3. The system feedback contradicts the ground-truth feedback, for example by claiming that a link exists which the
   ground-truth feedback says is missing.
4. The system feedback states something about the database that the schema shows to be false, for example that a
   column or a table does not exist when it does. Use the schema to check every such statement. A statement that the
   schema neither confirms nor contradicts does not fail the feedback.

`comment`: one short sentence for every `"no"` (naming the condition that fails) and for every close call, otherwise
leave it empty.

Judge each item on its own, and do not assume that the system feedback is right or wrong.

## What the tool records

The tool saves every answer at once. The download holds one object per item with these keys, in this order: `id`,
`matches_ground_truth`, `comment`.
