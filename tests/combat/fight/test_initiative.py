"""What a combatant adds to its initiative roll (combat/fight/fight.py's
initiative_modifier), which the initiative screen's Roll, Roll for All and a
summon joining mid-fight all roll with.

Expected values are the 2024 rules: Initiative is a Dexterity check, and
Alert's Initiative Proficiency adds your Proficiency Bonus to it; a stat
block's Initiative is its own number."""

from functools import cache

from combat.fight.combatant import INITIATIVE_EXTRA_KEY
from combat.fight.fight import initiative_modifier
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.fight.wild_shape import assume_form
from content.monsters.cr_1.monsters import BrownBear
from tests._snapshot_helpers import build

# Ranger with Alert: Dexterity +3, Proficiency Bonus +2.
HANNA = "Y2024_Ranger_Drakewarden_Hanna"
# Circle of the Moon Druid with Alert: Dexterity +2, Proficiency Bonus +2.
MAGGIE = "Y2024_Druid_Moon_Maggie"


@cache
def _sheet(name: str):
    return build(name).validate()


def test_alert_adds_the_proficiency_bonus_to_a_players_initiative():
    hanna = combatant_from_character(_sheet(HANNA))
    assert initiative_modifier(hanna) == 3 + 2
    assert initiative_modifier(hanna) == _sheet(HANNA).calculate_initiative()


def test_a_monster_without_a_stated_initiative_adds_its_dexterity():
    bear = combatant_from_stat_block(BrownBear())  # DEX 12
    assert INITIATIVE_EXTRA_KEY not in bear
    assert initiative_modifier(bear) == 1


def test_a_stat_blocks_stated_initiative_is_what_it_adds():
    stat_block = BrownBear()
    stat_block.initiative_bonus = 5  # DEX 12: +1, so 4 more
    bear = combatant_from_stat_block(stat_block)
    assert initiative_modifier(bear) == 5


def test_a_wild_shape_form_rolls_with_its_dexterity_and_keeps_alert():
    """Wild Shape: the form's Dexterity replaces the Druid's; Alert is a feat,
    which the Druid keeps."""
    maggie = combatant_from_character(_sheet(MAGGIE))
    assert initiative_modifier(maggie) == 2 + 2
    assume_form(maggie, "Brown Bear")  # DEX 12: +1
    assert initiative_modifier(maggie) == 1 + 2
