"""The stat-block phrases the structured monster abilities write
(engine/creatures/monster_abilities/stat_block_text.py)."""

import pytest

from rules.damage import DamageType
from rules.dice import Dice
from utils.wording import joined, name_with_note, plural
from combat_effects.combat_effect import CombatDamage
from engine.creatures.monster_abilities.stat_block_text import (
    damage_text,
    dice_with_average,
    range_text,
    signed,
    subject,
)


@pytest.mark.parametrize(
    "dice, text",
    [
        ("1d10 + 2", "7 (1d10 + 2)"),  # 7.5 rounds down
        ("2d6", "7 (2d6)"),
        ("1d4", "2 (1d4)"),  # 2.5 rounds down
        ("3d8 + 4", "17 (3d8 + 4)"),  # 17.5 rounds down
    ],
)
def test_dice_with_average_rounds_the_average_down(dice, text):
    assert dice_with_average(Dice.parse(dice)) == text


def test_damage_text_of_one_damage():
    damage = (CombatDamage("1d8 + 3", DamageType.SLASHING),)
    assert damage_text("Claw", damage) == "7 (1d8 + 3) Slashing damage"


def test_damage_text_joins_several_with_plus():
    damage = (
        CombatDamage("1d8 + 3", DamageType.SLASHING),
        CombatDamage("1d6", DamageType.FIRE),
    )
    assert (
        damage_text("Claw", damage)
        == "7 (1d8 + 3) Slashing damage plus 3 (1d6) Fire damage"
    )


def test_damage_text_needs_some_damage():
    with pytest.raises(ValueError, match="Claw"):
        damage_text("Claw", ())


def test_damage_text_names_the_types_a_damage_is_chosen_from():
    chosen = CombatDamage("1d6", None, choices=(DamageType.FIRE, DamageType.COLD))
    damage = (CombatDamage("1d8 + 3", DamageType.SLASHING), chosen)
    assert (
        damage_text("Claw", damage)
        == "7 (1d8 + 3) Slashing damage plus 3 (1d6) Fire or Cold damage"
    )


def test_range_text():
    assert range_text(30, None) == "30 ft."
    assert range_text(80, 320) == "80/320 ft."


@pytest.mark.parametrize("bonus, text", [(5, "+5"), (0, "+0"), (-1, "-1")])
def test_signed_writes_the_sign_once(bonus, text):
    assert signed(bonus) == text


def test_joined_leaves_out_the_empty_parts():
    assert (
        joined("The ogre makes two attacks.", "", "It can replace one.")
        == "The ogre makes two attacks. It can replace one."
    )
    assert joined("+5", "") == "+5"
    assert joined("", "") == ""


def test_name_with_note():
    assert name_with_note("Regeneration", "Slaad Only") == "Regeneration (Slaad Only)"
    assert name_with_note("Regeneration", "") == "Regeneration"


def test_plural():
    assert plural(1, "round") == "1 round"
    assert plural(8, "round") == "8 rounds"
    assert plural(0, "minute") == "0 minutes"


def test_subject_takes_the_article_unless_a_proper_name():
    assert subject("troll") == "The troll"
    assert subject("Garron", use_article=False) == "Garron"
