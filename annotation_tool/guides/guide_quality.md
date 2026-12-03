# Annotation guide: question quality

## What you are judging

A benchmark for text-to-SQL systems asks questions about real SQLite databases. Language models wrote
every question, and a validation pipeline then checked them. You judge a sample of these questions. Judge
each item on its own merits.

There are three kinds of question:

- **answerable**: one correct SQL query answers it from the database (and from the evidence, if any).
- **ambiguous**: the question can reasonably be read in two different ways, and a short clarification
  from the user would select one reading. Each reading comes with its own reference SQL.
- **unanswerable**: no SQL query on this database can answer it, even after clarification. The item
  gives the feedback that explains why.

Each item names a finer **category** of its kind. The category definitions define every category with
examples, and define the three styles. The schema of each database shows its tables, columns and a few
sample rows. Read both before you start, and look up the schema of every item.

## The item

The screen first shows the question, its evidence and the database schema, and asks the kind of question.
The rest appears once the kind has an answer.

- The question is the natural-language question (NLQ). The evidence is extra context that comes with it, if
  any.
- The assigned category and the assigned style are the ones that the writer intended.
- An answerable question has one meaning with its reference SQL. An ambiguous question has two meanings, one
  per reading: the hidden knowledge states the reading that the user means, in the user's own words, and the
  reference SQL answers that reading. An unanswerable question has one meaning whose hidden knowledge is the
  feedback that explains why it cannot be answered.
- Each SQL comes with its row count and up to 10 rows, run on the real database (none when the query failed).

## The judgments

Answer each with `true` (correct) or `false` (incorrect). A judgment that does not apply to the item's kind
is not asked, and the tool records `null`. Judge from the schema, the evidence and the rows, not from how
fluent a text sounds. A query that runs is not necessarily right.

1. `type_from_text`: before you read the assigned category, decide from the question, the schema and the evidence
   alone whether the question is answerable, ambiguous or unanswerable. Choose the kind.
2. `realistic`: would a real user plausibly ask this question of this database, with this wording? Mark
   false for a contrived, nonsensical or self-contradictory request. The tool records null for
   Improper Question, which by design asks something unrelated to the database.
3. `style_ok`: does the question's wording fit the assigned style in the style definitions? Ignore small slips.
4. `category_ok`: does the assigned category describe this question better than any other category of
   the category definitions? Judge the specific category, not only the kind. If false, choose the better
   category.
5. `better_category`: if false, choose the better category. The tool records null when the assigned category
   is correct.
6. `sql_ok` (answerable and ambiguous): one value per meaning, in order. Does the reference
   SQL return exactly what the question asks, under that meaning: the right tables, columns, joins,
   filters, aggregation, grouping and ordering? Extra identifier columns are acceptable. A wrong join, a
   missing filter, a wrong aggregation or a hard-coded answer is false. The tool records null
   for an unanswerable item.
7. `disambiguation_ok` (ambiguous only): one value per meaning. Does the hidden knowledge
   pick one specific, plausible reading of the question, without changing what the user asks for, and
   precisely enough that a careful SQL writer would produce this reference SQL? The tool records null otherwise.
8. `both_readings_natural` (ambiguous only): do both readings follow naturally from the question as
   written, so that a reasonable reader could mean either one? False when one reading is far-fetched or
   when the question already settles the choice. The tool records null otherwise.
9. `ambiguity_matches_category` (ambiguous only): does the difference between the two readings match the
   kind of ambiguity that the assigned category defines? The tool records null otherwise.
10. `feedback_ok` (unanswerable only): does the feedback correctly explain why the question cannot be
   answered, agree with the schema, and name what is missing? The tool records null otherwise.
11. `truly_unanswerable` (unanswerable only): is it true that no SQL query on this schema, with the
    evidence, can answer the question without inventing a value, a threshold or a definition that
    neither the question nor the evidence gives? False when you can write such a query. The tool records null otherwise.
12. `notes`: one or two short sentences for every `false`, naming the concrete problem (for example the
    missing filter, or the column that the feedback wrongly calls missing). Empty when nothing is false.

## What the tool records

The tool saves every answer at once. The download holds one object per item with these keys, in this order:
`item_id`, `type_from_text`, `realistic`, `style_ok`, `category_ok`, `better_category`, `sql_ok`,
`disambiguation_ok`, `both_readings_natural`, `ambiguity_matches_category`, `feedback_ok`,
`truly_unanswerable`, `notes`.
