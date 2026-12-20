"""Extensions in the combat picker and on the sheet (plan 9.17's bug and
wiring rows, Notes/combat-effects-plan/phase-09-closing-the-gaps.md).

- DI-121: a row of an extension that spends none of its parent's uses
  (`spends_use=False`: Persistent Rage's regain, Frenzy) doesn't cost the
  parent's action either; a use of the parent does (Radiance of the Dawn
  takes Channel Divinity's Magic action).
- DI-122: a fired row whose damage type is left to choose takes the hit
  weapon's type only when that type is one of its choices (Sneak Attack's
  Bludgeoning, Piercing or Slashing), not Divine Fury's Necrotic or Radiant
  on a longsword hit.
- An extension of an extension named by type (Physician's Touch extends Hand
  of Harm, now an extension of Monk's Focus) finds its parent.
"""

from types import SimpleNamespace

from builds.examples.y2024_barbarian_berserker_rurik_bloodfang import (
    Y2024BarbarianBerserkerRurikBloodfangCharacterBuilder as Rurik,
)
from builds.examples.y2024_monk_mercy_amrita_softhand import (
    Y2024MonkMercyAmritaSofthandCharacterBuilder as Amrita,
)
from character_content.features.class_features.barbarian.barbarian_features import (
    PersistentRage,
    Rage,
)
from character_content.features.class_features.monk.monk_features import MonksFocus
from character_content.features.subclass_features.monk.monk_mercy_features import (
    HandOfHarm,
    HandOfHealing,
    PhysiciansTouch,
)
from combat.effects.outcomes import AttackOutcome
from combat.fight.picker.feature_rows import described_feature_options
from combat.fight.monster_actions import DamageRoll
from combat.fight.picked import _typed_like_the_hit
from combat.fight.saves import EffectOption, OptionKind
from combat.fight.new_combatant import combatant_from_character
from core.definitions import DamageType
from model.content.combat_effect import CombatEffect, CombatRegain


def _rurik() -> dict:
    return combatant_from_character(Rurik().build())


def test_an_extensions_free_row_costs_no_action_of_its_parents():
    char = _rurik()
    rage = next(f for f in char["_stat_block"].top_level_features() if f.name == "Rage")
    free = CombatEffect(
        targets_self=True, spends_use=False, regains=(CombatRegain(Rage().name),)
    )
    (row,) = described_feature_options(char, PersistentRage(), free, rage)
    assert row.action_cost is None


def test_a_use_of_the_parent_takes_its_action():
    char = _rurik()
    rage = next(f for f in char["_stat_block"].top_level_features() if f.name == "Rage")
    (row,) = described_feature_options(
        char, PersistentRage(), CombatEffect(targets_self=True), rage
    )
    assert row.action_cost == "Bonus Action"


def _longsword_hit() -> AttackOutcome:
    longsword = SimpleNamespace(name="Longsword", damage_type=DamageType.SLASHING)
    return AttackOutcome(
        attacker={"_weapons_objects": [longsword]},
        target={},
        hit=True,
        row="Longsword",
    )


def _fired(choices: tuple[str, ...]) -> EffectOption:
    return EffectOption(
        name="Row",
        kind=OptionKind.FEATURE,
        rolls=(DamageRoll("1d6 + 2", None),),
        type_choices=choices,
    )


def test_a_type_not_among_the_choices_is_left_to_give():
    option = _fired(("Necrotic", "Radiant"))
    assert _typed_like_the_hit(option, _longsword_hit()).rolls[0].damage_type is None


def test_a_type_among_the_choices_is_the_weapons():
    option = _fired(("Bludgeoning", "Piercing", "Slashing"))
    typed = _typed_like_the_hit(option, _longsword_hit())
    assert typed.rolls[0].damage_type == "Slashing"


def test_with_no_choices_said_any_type_is_the_weapons():
    typed = _typed_like_the_hit(_fired(()), _longsword_hit())
    assert typed.rolls[0].damage_type == "Slashing"


def test_the_picker_row_keeps_its_damage_choices():
    char = _rurik()
    from model.content.combat_effect import CombatDamage

    effect = CombatEffect(
        damage=(CombatDamage("1d6", None, (DamageType.NECROTIC, DamageType.RADIANT)),)
    )
    (row,) = described_feature_options(char, PersistentRage(), effect)
    assert row.type_choices == ("Necrotic", "Radiant")


def test_an_extension_of_an_extension_by_type():
    sheet = Amrita().build()
    focus = next(f for f in sheet.top_level_features() if isinstance(f, MonksFocus))
    under_focus = sheet.extensions_of(focus)
    harm = next(f for f in under_focus if isinstance(f, HandOfHarm))
    assert any(isinstance(f, HandOfHealing) for f in under_focus)
    assert [type(f) for f in sheet.extensions_of(harm)] == [PhysiciansTouch]
