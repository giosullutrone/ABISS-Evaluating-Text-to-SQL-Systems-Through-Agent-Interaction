"""The paper's tables print each 95% interval as one number: the larger of the two distances from the printed value
to the printed bounds."""
from analysis.paper.latex_tables import cell, dialogue_label


def test_a_cell_prints_the_larger_distance_to_its_bounds():
    # The upper distance (88.1 - 85.8 = 2.3) is larger than the lower one (85.8 - 83.6 = 2.2)
    assert cell(85.84, 83.61, 88.12) == '85.8\\ci{2.3}'
    # The lower distance (54.4 - 51.6 = 2.8) is larger than the upper one (57.1 - 54.4 = 2.7)
    assert cell(54.4, 51.6, 57.1) == '54.4\\ci{2.8}'


def test_a_bold_two_decimal_cell_keeps_its_decimals():
    # Printed 1.00 with bounds 1.00 and 1.01: the distances are 0.01 and 0.00
    assert cell(1.004, 0.996, 1.012, d=2, bold=True) == '\\textbf{1.00}\\ci{0.01}'


def test_a_cell_without_an_interval_prints_a_dash():
    # A system that never reaches a Relevant clarification in a mode has no TTR in any bootstrap round
    assert cell(1.0, None, None, d=2) == '--'
    assert cell(None, None, None) == '--'


def test_the_dialogue_tables_drop_only_the_mark_of_the_api_system():
    assert dialogue_label('Claude Haiku 5.5$^\\ddagger$') == 'Claude Haiku 5.5'
    assert dialogue_label('Qwen3.8-Flash$^\\dagger$') == 'Qwen3.8-Flash$^\\dagger$'
