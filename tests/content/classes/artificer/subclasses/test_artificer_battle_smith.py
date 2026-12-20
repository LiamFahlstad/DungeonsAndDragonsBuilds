"""Features and level builders of the subclass in
content/classes/artificer/subclasses/artificer_battle_smith.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from content.classes.artificer.subclasses.artificer_battle_smith import SteelDefender
from rules.abilities import Ability
from rules.classes import CharacterClass
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from engine.character.character import Character
from engine.character.class_levels import ClassLevels
from content.classes.artificer.subclasses import artificer_battle_smith
from rules.weapons import WeaponProficiency
from tests._grants import apply_level
from engine.character.character_sources import CharacterSources
from tests._summons import cached_build, only_spec


class TestPromisedPassiveBenefits:
    def test_battle_smith_martial_weapons(self, make_sources):
        # battle_smith.txt: "Weapon Knowledge. You gain proficiency with
        # Martial weapons."
        battle_smith_sources = CharacterSources(
            class_levels=ClassLevels(level_per_class={CharacterClass.ARTIFICER: 3}),
            spell_casting_ability=Ability.INTELLIGENCE,
        )
        apply_level(
            artificer_battle_smith.ArtificerBattleSmithLevel3(), battle_smith_sources
        )
        data = Character(battle_smith_sources)
        sources = make_sources(levels={CharacterClass.ARTIFICER: 3})
        for feature in data.iter_features_with_extensions():
            sources.add_effect(feature)
        character = Character(sources)
        assert WeaponProficiency.MARTIAL in character.weapon_proficiencies()


BATTLE_SMITH_BUILD = "Y2024_Artificer_BattleSmith_PetraGearhollow"

# ---------------------------------------------------------------------------
# Steel Defender


def test_the_steel_defender_spec_follows_its_rules_text():
    sheet = cached_build(BATTLE_SMITH_BUILD)
    spec = only_spec(sheet, SteelDefender)
    assert spec.name == "Steel Defender"
    assert spec.choices(sheet) == []
    # "Whenever you finish a Long Rest, you can create a new defender ... If
    # you already have a defender from this feature, the first one vanishes."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.lifetime is SummonLifetime.UNTIL_DISMISSED
    # "If the defender has died within the last hour ... The defender returns
    # to life": it leaves a body.
    assert spec.on_zero_hp is OnZeroHp.DIES
    # "It vanishes if you die."
    assert spec.drops_with_owner is True
    # "In combat, the defender acts during your turn."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # Made at the end of a Long Rest; nothing is spent.
    assert spec.costs == ()
    assert spec.count(sheet, SummonContext()) == 1


def test_the_steel_defender_builds_its_stat_block():
    sheet = cached_build(BATTLE_SMITH_BUILD)
    defender = only_spec(sheet, SteelDefender).build(sheet, SummonContext())
    assert defender.combatant_type == "Steel Defender"
    artificer_level = sheet.get_class_level(CharacterClass.ARTIFICER)
    # "Hit Points 5 + five times your Artificer level", "AC 12 plus your
    # Intelligence modifier".
    assert defender.hp == 5 + 5 * artificer_level
    assert defender.ac == 12 + sheet.get_intelligence_modifier()
    assert [a.name for a in defender.actions or []] == [
        "Force-Empowered Rend",
        "Repair (3/Day)",
    ]
