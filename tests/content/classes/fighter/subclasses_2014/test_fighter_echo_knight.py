"""Features and level builders of the 2014 subclass in
content/classes/fighter/subclasses_2014/fighter_echo_knight.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.fighter.subclasses_2014.fighter_echo_knight import ManifestEcho
from rules.abilities import Ability
from rules.conditions import Condition
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from tests._summons import cached_build, only_spec

ECHO_KNIGHT_BUILD = "Y2014FighterEchoKnightLucianMirrorstrikeCharacterBuilder"

# ---------------------------------------------------------------------------
# Manifest Echo


def test_the_echo_spec_follows_its_rules_text():
    sheet = cached_build(ECHO_KNIGHT_BUILD)
    spec = only_spec(sheet, ManifestEcho)
    assert spec.name == "Echo"
    assert spec.choices(sheet) == []
    # It "lasts until it is destroyed, until you dismiss it as a bonus action,
    # until you manifest another echo, or until you're incapacitated."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.lifetime is SummonLifetime.UNTIL_DISMISSED
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    assert spec.drops_with_owner is True
    # No turn of its own: it stays beside its owner's.
    assert spec.turn is SummonTurn.AFTER_OWNER
    # Only the Bonus Action.
    assert spec.costs == ()


def test_the_echo_builds_its_card():
    sheet = cached_build(ECHO_KNIGHT_BUILD)
    echo = only_spec(sheet, ManifestEcho).build(sheet, SummonContext())
    assert echo.combatant_type == "Echo"
    # "Your echo has AC 14 + your proficiency bonus, 1 hit point, and immunity
    # to all conditions. If it has to make a saving throw, it uses your saving
    # throw bonus for the roll."
    assert echo.ac == 14 + sheet.get_proficiency_bonus()
    assert echo.hp == 1
    assert set(echo.condition_immunities or []) == set(Condition)
    # (A stat block keys its saves by the ability's short name.)
    assert echo.saving_throws == {
        ability.short_name: sheet.get_saving_throw_modifier(ability)
        for ability in Ability
    }
    assert echo.actions == []
