"""The sheet's hit-chance and save tables share one AC range, one set of roll
modes and one colour bucket (CS-021). These pin the pieces that have to
agree with each other but can't be checked by a type: the bucket a cell
gets and the CSS selectors that colour it."""

import pytest

from Model.Content.Weapon import HIT_TABLE_ACS, HIT_TABLE_ROLL_MODES, hit_probabilities
from Presentation import Html


def test_every_bucket_has_a_colour_selector():
    """Every data-pct value pct_cell can write is coloured by the CSS; a
    bucket size the selectors don't list would leave cells uncoloured."""
    for percent in range(0, 101):
        cell = Html.pct_cell(percent / 100)
        bucket = cell.split("data-pct='")[1].split("'")[0]
        assert (
            f'td.whit-pct[data-pct="{bucket}"]' in Html.BASE_CHARACTER_SHEET_CSS
        ), f"{percent}% falls in bucket {bucket}, which no CSS selector colours"


@pytest.mark.parametrize(
    "probability, expected",
    [
        (0.0, "<td class='whit-pct' data-pct='0'>0%</td>"),
        (0.5525, "<td class='whit-pct' data-pct='55'>55%</td>"),
        (0.0975, "<td class='whit-pct' data-pct='10'>10%</td>"),
        (1.0, "<td class='whit-pct' data-pct='100'>100%</td>"),
    ],
)
def test_pct_cell(probability, expected):
    assert Html.pct_cell(probability) == expected


def test_every_roll_mode_has_a_label():
    assert set(HIT_TABLE_ROLL_MODES) == set(Html.ROLL_MODE_LABELS)


@pytest.mark.parametrize("condition", HIT_TABLE_ROLL_MODES)
def test_hit_probabilities_cover_the_table_acs(condition):
    rows = hit_probabilities(5, condition)
    assert [ac for ac, _ in rows] == list(HIT_TABLE_ACS)
    chances = [chance for _, chance in rows]
    assert chances == sorted(chances, reverse=True)  # a higher AC is never easier
