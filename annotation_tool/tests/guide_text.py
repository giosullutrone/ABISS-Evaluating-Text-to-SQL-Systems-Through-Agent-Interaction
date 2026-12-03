"""Parse the shipped guides (guides/*.md) for the tests: sections, numbered judgments and output keys."""
import re

from annotation_tool.rubrics import GUIDES

GUIDE_FILES = {'quality': GUIDES / 'guide_quality.md', 'turns': GUIDES / 'guide_turns.md',
               'reference': GUIDES / 'guide_reference.md', 'feedback': GUIDES / 'guide_feedback.md'}


def guide(task):
    return GUIDE_FILES[task].read_text(encoding='utf-8')


def section(text, title):
    """The body of the guide's section '## title'."""
    start = text.index(f'## {title}\n') + len(title) + 4
    end = text.find('\n## ', start)
    return text[start:] if end < 0 else text[start:end]


def numbered(body):
    """The guide's numbered judgments, '1. `key` (scope): text' with indented continuation lines."""
    items, current = {}, None
    for line in body.splitlines():
        match = re.match(r'\d+\. `(\w+)`(?: \(([^)]*)\))?: (.*)', line)
        if match:
            current = match.group(1)
            items[current] = [match.group(2), match.group(3)]
        elif current and line.startswith('   ') and line.strip():
            items[current][1] += ' ' + line.strip()
        else:
            current = None
    return {key: tuple(value) for key, value in items.items()}


def check_descriptions(spec, sources):
    """Each description is the guide's text, with a capital first letter."""
    for judgment in spec.judgments:
        if judgment.key in sources:
            text = sources[judgment.key]
            assert judgment.description == text[0].upper() + text[1:], judgment.key


def output_keys(task):
    """The keys of one judgment object, in order, as the guide's last section gives them."""
    return re.findall(r'`(\w+)`', section(guide(task), 'What the tool records'))
