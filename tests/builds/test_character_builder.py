"""
End-to-end tests for CharacterBuilder.build() and the resulting
Character / Character.

The builders under test are the hand-written scenario builds in builds/test_characters/
(legacy scripts, not pytest files themselves). Each is built once per module.
"""

import pytest

from builds.character_builder import CharacterBuilder
from model.character import Character
from builds.test_characters.multiclass_test import MulticlassTestCharacterBuilder
from builds.test_characters.spell_slot_test_paladin4_wizard3 import (
    SpellSlotTestPaladin4Wizard3CharacterBuilder,
)
from builds.test_characters.spell_slot_test_paladin5 import (
    SpellSlotTestPaladin5CharacterBuilder,
)
from builds.test_characters.spell_slot_test_wizard3_warlock3 import (
    SpellSlotTestWizard3Warlock3CharacterBuilder,
)
from builds.test_characters.spell_slot_test_wizard5 import (
    SpellSlotTestWizard5CharacterBuilder,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import items, weapons
from core.definitions import Ability, CharacterClass, Skill

ALL_BUILDERS = [
    MulticlassTestCharacterBuilder,
    SpellSlotTestPaladin4Wizard3CharacterBuilder,
    SpellSlotTestPaladin5CharacterBuilder,
    SpellSlotTestWizard3Warlock3CharacterBuilder,
    SpellSlotTestWizard5CharacterBuilder,
]


@pytest.fixture(scope="module")
def built():
    """Build every scenario once: {builder_class: (sheet_data, stat_block)}."""
    results = {}
    for builder_class in ALL_BUILDERS:
        data = builder_class().build()
        results[builder_class] = (data, data.validate())
    return results


class TestBuildBasics:
    @pytest.mark.parametrize("builder_class", ALL_BUILDERS)
    def test_build_returns_complete_sheet(self, built, builder_class):
        data, character = built[builder_class]
        assert isinstance(data, Character)
        assert data.character_name
        assert data.character_subclass
        assert data.base_class is not None
        assert data.features
        assert character is not None

    @pytest.mark.parametrize("builder_class", ALL_BUILDERS)
    def test_non_example_builds_not_flagged_as_example(self, built, builder_class):
        data, _ = built[builder_class]
        assert data.is_example is False

    def test_stat_block_is_cached(self, built):
        data, character = built[SpellSlotTestWizard5CharacterBuilder]
        assert data.validate() is character

    def test_builder_is_character_builder(self):
        for builder_class in ALL_BUILDERS:
            assert issubclass(builder_class, CharacterBuilder)


class TestLevels:
    @pytest.mark.parametrize(
        "builder_class,expected_levels",
        [
            (SpellSlotTestWizard5CharacterBuilder, {CharacterClass.WIZARD: 5}),
            (SpellSlotTestPaladin5CharacterBuilder, {CharacterClass.PALADIN: 5}),
            (
                SpellSlotTestPaladin4Wizard3CharacterBuilder,
                {CharacterClass.PALADIN: 4, CharacterClass.WIZARD: 3},
            ),
            (
                SpellSlotTestWizard3Warlock3CharacterBuilder,
                {CharacterClass.WIZARD: 3, CharacterClass.WARLOCK: 3},
            ),
            (
                MulticlassTestCharacterBuilder,
                {CharacterClass.FIGHTER: 1, CharacterClass.WIZARD: 3},
            ),
        ],
    )
    def test_level_per_class(self, built, builder_class, expected_levels):
        data, _ = built[builder_class]
        assert data.level_per_class == expected_levels
        assert data.character_level == sum(expected_levels.values())

    def test_base_class_is_starter_class(self, built):
        data, _ = built[SpellSlotTestPaladin4Wizard3CharacterBuilder]
        assert data.base_class == CharacterClass.PALADIN

    @pytest.mark.parametrize(
        "builder_class,expected_bonus",
        [
            (MulticlassTestCharacterBuilder, 2),  # level 4
            (SpellSlotTestWizard5CharacterBuilder, 3),  # level 5
            (SpellSlotTestPaladin4Wizard3CharacterBuilder, 3),  # level 7
        ],
    )
    def test_proficiency_bonus_uses_total_level(
        self, built, builder_class, expected_bonus
    ):
        _, character = built[builder_class]
        assert character.get_proficiency_bonus() == expected_bonus


class TestSpellSlots:
    @pytest.mark.parametrize(
        "builder_class,expected_slots",
        [
            # Full caster 5.
            (SpellSlotTestWizard5CharacterBuilder, {1: 4, 2: 3, 3: 2}),
            # Half caster 5 -> caster level 3.
            (SpellSlotTestPaladin5CharacterBuilder, {1: 4, 2: 2}),
            # Paladin 4 (-> 2) + Wizard 3 -> caster level 5 (PHB multiclass example).
            (SpellSlotTestPaladin4Wizard3CharacterBuilder, {1: 4, 2: 3, 3: 2}),
            # Warlock levels don't count toward shared slots.
            (SpellSlotTestWizard3Warlock3CharacterBuilder, {1: 4, 2: 2}),
            # Fighter (non-Eldritch-Knight) adds nothing.
            (MulticlassTestCharacterBuilder, {1: 4, 2: 2}),
        ],
    )
    def test_spell_slots(self, built, builder_class, expected_slots):
        _, character = built[builder_class]
        assert character.spell_slots == expected_slots

    def test_warlock_pact_magic_slots_separate(self, built):
        _, character = built[SpellSlotTestWizard3Warlock3CharacterBuilder]
        assert character.pact_magic_slots == {2: 2}

    def test_non_warlock_has_no_pact_magic(self, built):
        _, character = built[SpellSlotTestWizard5CharacterBuilder]
        assert character.pact_magic_slots == {}


class TestAbilitiesAndDerivedStats:
    def test_background_and_asi_bonuses_applied(self, built):
        # Paladin 5: STR 15 +2 background; CHA 14 +1 background +2 ASI.
        _, character = built[SpellSlotTestPaladin5CharacterBuilder]
        assert character.get_ability_score(Ability.STRENGTH) == 17
        assert character.get_ability_score(Ability.CHARISMA) == 17

    @pytest.mark.parametrize(
        "builder_class,expected_ability",
        [
            (SpellSlotTestWizard5CharacterBuilder, Ability.INTELLIGENCE),
            (SpellSlotTestPaladin5CharacterBuilder, Ability.CHARISMA),
        ],
    )
    def test_spell_casting_ability(self, built, builder_class, expected_ability):
        data, _ = built[builder_class]
        assert data.spell_casting_ability == expected_ability

    def test_spell_save_dc(self, built):
        # 8 + prof 3 + CHA mod 3.
        _, character = built[SpellSlotTestPaladin5CharacterBuilder]
        assert character.calculate_difficulty_class() == 14

    def test_skill_modifier_with_proficiency(self, built):
        # Athletics: STR mod 3 + prof 3.
        _, character = built[SpellSlotTestPaladin5CharacterBuilder]
        assert character.is_proficient_in_skill(Skill.ATHLETICS)
        assert character.get_skill_modifier(Skill.ATHLETICS) == 6

    def test_class_saving_throw_proficiencies(self, built):
        _, character = built[SpellSlotTestPaladin5CharacterBuilder]
        assert character.is_proficient_in_saving_throw(Ability.WISDOM)
        assert character.is_proficient_in_saving_throw(Ability.CHARISMA)
        assert not character.is_proficient_in_saving_throw(Ability.STRENGTH)


class TestHitPoints:
    def test_single_class_hit_points(self, built):
        # Wizard 5, CON 13 (+1): 6+1 at level 1, then 4 * (4+1).
        _, character = built[SpellSlotTestWizard5CharacterBuilder]
        assert character.calculate_hit_points() == 27

    def test_multiclass_hit_points_with_tough(self, built):
        # Paladin 4 / Wizard 3, CON 14 (+2):
        #   Paladin: 10+2 + 3 * (6+2) = 36
        #   Wizard:  3 * (4+2)        = 18
        #   Tough:   2 * 7            = 14
        _, character = built[SpellSlotTestPaladin4Wizard3CharacterBuilder]
        assert character.calculate_hit_points() == 68


class TestRebuildIsIdempotent:
    """Building or re-deriving the stat block must not change the result."""

    def test_same_builder_built_twice(self):
        builder = SpellSlotTestPaladin5CharacterBuilder()
        first = builder.build().validate()
        first_scores = {a: first.get_ability_score(a) for a in Ability}
        second = builder.build().validate()
        assert {a: second.get_ability_score(a) for a in Ability} == first_scores

    def test_rebuilt_with_more_gear(self):
        data = SpellSlotTestPaladin5CharacterBuilder().build()
        before = data.validate().get_ability_score(Ability.STRENGTH)
        sources = data.sources
        sources.add_item(items.Torch(), 1)
        after = Character(sources).validate().get_ability_score(Ability.STRENGTH)
        assert after == before

    def test_built_sheet_has_its_own_inventory(self):
        # Gear dropped from the builder after a build, or added to a built
        # character's sources, never reaches the other.
        builder = SpellSlotTestPaladin5CharacterBuilder()
        torch = items.Torch()
        builder.add_adventuring_gear("Loot", items=[(torch, 1)])
        first = builder.build()
        builder.drop_item(torch)
        first.sources.add_weapon(weapons.Longbow())
        second = builder.build()
        assert any(item is torch for item, _ in first.items)
        assert not any(item is torch for item, _ in second.items)
        assert not any(isinstance(w, weapons.Longbow) for w in second.weapons)

    def test_archery_does_not_stack_on_rebuild(self):
        sources = SpellSlotTestWizard5CharacterBuilder().build().sources
        bow = weapons.Longbow()
        sources.add_weapon(bow)
        sources.add_fighting_style(fighting_styles.Archery())
        Character(sources).validate()
        sources.add_item(items.Torch(), 1)
        character = Character(sources).validate()
        assert sum(b for b, _ in bow.get_attack_roll_bonuses(character)) == 2
