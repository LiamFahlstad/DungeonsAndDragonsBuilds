"""Features and level builders of the subclass in
content/classes/ranger/subclasses/ranger_beast_master.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from content.classes.ranger.primal_companions import CompanionType
from content.classes.ranger.subclasses.ranger_beast_master import PrimalCompanion
from rules.classes import CharacterClass
from rules.damage import DamageType
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from tests._summons import cached_build, feature_of, only_spec

BEAST_MASTER_BUILD = "Y2024RangerBeastMasterFennWildstriderCharacterBuilder"

# ---------------------------------------------------------------------------
# Primal Companion


def test_the_primal_companion_spec_follows_its_rules_text():
    sheet = cached_build(BEAST_MASTER_BUILD)
    spec = only_spec(sheet, PrimalCompanion)
    assert spec.name == "Primal Companion"
    # "Choose its stat block: Beast of the Land, Beast of the Sea or Beast of
    # the Sky", and the Strike's damage type when it's summoned (the Sky's
    # is always Slashing).
    assert spec.choice_label == "Primal Beast"
    assert spec.choices(sheet) == [
        "Beast of the Land (Bludgeoning)",
        "Beast of the Land (Piercing)",
        "Beast of the Land (Slashing)",
        "Beast of the Sea (Bludgeoning)",
        "Beast of the Sea (Piercing)",
        "Beast of the Sky",
    ]
    # "If you already have a beast from this feature, the old one vanishes
    # when the new one appears."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.lifetime is SummonLifetime.UNTIL_DISMISSED
    # "If the beast has died within the last hour ... The beast returns to
    # life": it leaves a body.
    assert spec.on_zero_hp is OnZeroHp.DIES
    # Nothing says it goes when you die.
    assert spec.drops_with_owner is False
    # "In Combat, the beast acts during your turn."
    assert spec.turn is SummonTurn.AFTER_OWNER
    assert spec.costs == ()


@pytest.mark.parametrize(
    "choice, combatant_type, damage_type",
    [
        ("Beast of the Land (Bludgeoning)", "Beast of the Land", "Bludgeoning"),
        ("Beast of the Land (Piercing)", "Beast of the Land", "Piercing"),
        ("Beast of the Land (Slashing)", "Beast of the Land", "Slashing"),
        ("Beast of the Sea (Bludgeoning)", "Beast of the Sea", "Bludgeoning"),
        ("Beast of the Sea (Piercing)", "Beast of the Sea", "Piercing"),
        ("Beast of the Sky", "Beast of the Sky", "Slashing"),
    ],
)
def test_each_primal_beast_choice_builds_that_beast(
    choice: str, combatant_type: str, damage_type: str
):
    sheet = cached_build(BEAST_MASTER_BUILD)
    beast = only_spec(sheet, PrimalCompanion).build(sheet, SummonContext(choice=choice))
    assert beast.combatant_type == combatant_type
    (strike,) = beast.actions or []
    assert strike.name == "Beast's Strike"
    assert f" {damage_type} damage" in strike.description
    ranger_level = sheet.get_class_level(CharacterClass.RANGER)
    # Land and Sea: "5 + five times your Ranger level"; Sky: "4 + four times".
    per_level = 4 if combatant_type == "Beast of the Sky" else 5
    assert beast.hp == per_level + per_level * ranger_level


def test_no_choice_builds_the_builds_own_primal_beast():
    sheet = cached_build(BEAST_MASTER_BUILD)
    feature = feature_of(sheet, PrimalCompanion)
    assert isinstance(feature, PrimalCompanion)
    (spec,) = feature.summons(sheet)
    own = spec.build(sheet, SummonContext())
    assert own.combatant_type == feature.companion_type.value


def test_a_primal_companion_built_without_a_damage_type_uses_its_first():
    sheet = cached_build(BEAST_MASTER_BUILD)
    (spec,) = PrimalCompanion(CompanionType.BEAST_OF_THE_SEA).summons(sheet)
    (strike,) = spec.build(sheet, SummonContext()).actions or []
    assert f" {DamageType.BLUDGEONING.value} damage" in strike.description
