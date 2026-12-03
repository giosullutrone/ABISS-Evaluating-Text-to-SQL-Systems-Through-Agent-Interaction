"""The rubrics of rubrics.py equal the shipped guides: fields, order, values and descriptions.

A description in the tool differs from its guide only by a capital first letter, in the reference
verdict by its first words, and in the feedback task by where the four conditions stand (below in the
guide, in the sidebar on the screen).
"""
import re

from annotation_tool import tasks
from annotation_tool.taxonomy import LABELS
from annotation_tool.tests.guide_text import check_descriptions, guide, numbered, output_keys, section


def test_quality_rubric_equals_the_guide():
    text = guide('quality')
    judged = numbered(section(text, 'The judgments'))
    spec = tasks.QUALITY
    assert [spec.id_key] + [j.key for j in spec.judgments] == output_keys('quality')
    assert list(judged) == [j.key for j in spec.judgments]
    check_descriptions(spec, {key: text for key, (_, text) in judged.items()})
    # Values: true (correct), false (incorrect); null is what the tool records when a judgment does not apply.
    assert 'Answer each with `true` (correct) or `false` (incorrect).' in text
    for j in spec.judgments:
        if j.key not in ('type_from_text', 'better_category', 'notes'):
            assert (j.values, j.names) == ((True, False), ('true (correct)', 'false (incorrect)')), j.key
    assert tasks.judgment_of('quality', 'type_from_text').values == ('answerable', 'ambiguous', 'unanswerable')
    assert 'whether the question is answerable, ambiguous or unanswerable' in judged['type_from_text'][1]
    # The better category is one of the categories, by their labels (taxonomy.json).
    assert tasks.judgment_of('quality', 'better_category').values == tuple(LABELS)
    # "One value per meaning" for the two per-meaning judgments; notes are text.
    assert [j.key for j in spec.judgments if j.form == 'per_meaning'] == \
        [key for key, (_, text) in judged.items() if 'one value per meaning' in text]
    assert tasks.judgment_of('quality', 'notes').form == 'text'


def test_turn_rubric_rules_and_fixed_sentence_equal_the_guide():
    text = guide('turns')
    judged = numbered(section(text, 'What to judge'))
    spec = tasks.TURNS
    assert [spec.id_key] + [j.key for j in spec.judgments] == output_keys('turns')
    assert list(judged) == [j.key for j in spec.judgments]
    check_descriptions(spec, {key: text for key, (_, text) in judged.items()})
    values = re.findall(r'`"([^"]+)"`', re.search(r'answer each dimension with (.*?)\.', text).group(1))
    labels = re.search(r'labels the clarification question as (\w+), (\w+) or (\w+)\.', text).groups()
    for j in spec.judgments:
        if j.form == 'choice':
            expected = labels if j.key == 'correct_label' else tuple(values)
            assert j.values == j.names == expected, j.key
    # The fixed refusal, in its three styles, as the Irrelevant-reply rule writes it.
    rule = next(line for line in section(text, "The benchmark's rules for the simulated user").split('\n- ')
                if line.startswith('Irrelevant reply:'))
    assert tuple(re.findall(r'"([^"]+\.)"', ' '.join(rule.split()))) == tasks.FIXED_REFUSALS
    # The rules that the annotator reads while judging are the guide's, verbatim.
    flat = ' '.join(spec.rules.split())
    for title in ('What you are auditing', "The benchmark's rules for the simulated user", 'Styles'):
        assert ' '.join(section(text, title).split()) in flat, title
    assert ' '.join(section(text, 'What to judge').split('Be strict but fair.')[1].split()) in flat


def test_reference_rubric_equals_the_guide():
    text = guide('reference')
    spec = tasks.REFERENCE
    assert [spec.id_key] + [j.key for j in spec.judgments] == output_keys('reference')
    verdicts = dict(re.findall(r'^- `(\w+)`: (.*)$', section(text, 'Verdicts'), re.M))
    verdict = tasks.judgment_of('reference', 'verdict')
    assert verdict.values == verdict.names == tuple(verdicts)
    assert verdict.captions == tuple(verdicts.values())  # the definitions, verbatim
    form_only = tasks.judgment_of('reference', 'form_only')
    sources = {'form_only': re.search(r'Also answer `form_only`: (.*?Otherwise `no`\.)', ' '.join(section(text, 'Verdicts').split())).group(1),
               'reason': re.search(r'^`reason`: (.*)$', text, re.M).group(1)}
    assert form_only.values == form_only.names == tuple(re.findall(r'`(yes|no)`', sources['form_only']))
    check_descriptions(spec, sources)
    task = re.search(r'Your task is to judge \*\*(.*?)\*\*\. (You do not judge .*? hard\.)', text)
    assert verdict.description == f'Judge {task.group(1)}. {task.group(2)}'
    assert tasks.judgment_of('reference', 'reason').form == 'text'
    assert tasks.judgment_of('reference', 'queries_run').form == 'count'


def test_feedback_rubric_and_rules_equal_the_guide():
    text = guide('feedback')
    spec = tasks.FEEDBACK
    assert [spec.id_key] + [j.key for j in spec.judgments] == output_keys('feedback')
    judgment = section(text, 'The judgment')
    match = re.search(r'`matches_ground_truth`: (does .*?`"no"`\.)\n\n(It is a match .*? fails it\.)', judgment, re.S)
    sources = {'matches_ground_truth': ' '.join((match.group(1) + ' ' + match.group(2)).split()).replace('the four conditions below', 'the four conditions in the sidebar'),
               'comment': ' '.join(re.search(r'`comment`: (.*?leave it empty\.)', judgment, re.S).group(1).split())}
    check_descriptions(spec, sources)
    verdict = tasks.judgment_of('feedback', 'matches_ground_truth')
    assert verdict.values == verdict.names == ('yes', 'no')
    assert tasks.judgment_of('feedback', 'comment').form == 'text'
    # The rules that the annotator reads while judging are the guide's, verbatim.
    flat = ' '.join(spec.rules.split())
    assert ' '.join(section(text, 'What you judge').split()) in flat
    rules = judgment.split('`comment`:')[0].split('fails it.', 1)
    assert ' '.join(('It is a match' + match.group(2).split('It is a match', 1)[1]).split()) in flat
    assert ' '.join(rules[1].split()) in flat
    assert 'Judge each item on its own, and do not assume that the system feedback is right or wrong.' in flat
