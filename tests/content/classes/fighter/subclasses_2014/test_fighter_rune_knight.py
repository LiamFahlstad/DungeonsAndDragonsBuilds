"""Features and level builders of the 2014 subclass in
content/classes/fighter/subclasses_2014/fighter_rune_knight.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from engine.character.class_levels import ClassLevels
from content.classes import class_builder
from content.classes.fighter.subclasses_2014.fighter_rune_knight import (
    FighterRuneKnightLevel3,
    FighterRuneKnightLevel7,
    FighterRuneKnightLevel10,
    FighterRuneKnightLevel15,
    FighterRuneKnightLevel18,
)
from content.classes.fighter.subclasses_2014 import fighter_rune_knight
from rules.classes import CharacterClass
from engine.character.character_sources import CharacterSources


class TestLimitedUseResourcesNotWired:
    """A feature with a fixed number of uses per rest should set
    uses=FeatureUses(...) in __init__ (as e.g. RunicShield right next to
    GiantsMight does) so number_of_uses()/regained_on() reflect it generically,
    not just describe it in prose."""

    def test_giants_might_uses_equal_proficiency_bonus(self, make_character):
        character = make_character(levels={CharacterClass.FIGHTER: 3})  # PB +2
        feature = fighter_rune_knight.GiantsMight()
        assert feature.number_of_uses(character) == 2

    def test_runic_shield_uses_correctly_equal_proficiency_bonus(self, make_character):
        # Control: the very next Rune Knight feature does wire this correctly.
        character = make_character(levels={CharacterClass.FIGHTER: 7})  # PB +3
        feature = fighter_rune_knight.RunicShield()
        assert feature.number_of_uses(character) == 3


# ── Extensions: a feature learned later augments an earlier one ─────────────


class TestExtendFeatureWiring:
    """Rune Knight layers Great Stature (level 10) and Runic Juggernaut (level
    18) onto the original Giant's Might feature object, and Master of Runes
    (level 15) onto Rune Carver, as declared extensions (add_feature(...,
    extends=...)) - not as new top-level features. Verify both the wiring and BaseClassLevelFeatures'
    level-gating: a level-10 Rune Knight has Great Stature but not Runic
    Juggernaut yet."""

    def _build_up_to(self, fighter_level: int) -> Character:
        sources = CharacterSources(
            class_levels=ClassLevels(
                level_per_class={CharacterClass.FIGHTER: fighter_level}
            )
        )
        blf = class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={},
            subclass_features_by_level={
                3: FighterRuneKnightLevel3(),
                7: FighterRuneKnightLevel7(),
                10: FighterRuneKnightLevel10(),
                15: FighterRuneKnightLevel15(),
                18: FighterRuneKnightLevel18(),
            },
        )
        blf.add_features(
            sources, CharacterClass.FIGHTER, class_builder.AppliedLevelFeatures()
        )
        return Character(sources)

    def test_giants_might_has_no_extensions_before_level_10(self):
        data = self._build_up_to(7)
        giants_might = data.get_features_by_type(fighter_rune_knight.GiantsMight)[0]
        assert data.extensions_of(giants_might) == []

    def test_giants_might_gains_great_stature_at_level_10(self):
        data = self._build_up_to(10)
        giants_might = data.get_features_by_type(fighter_rune_knight.GiantsMight)[0]
        extension_types = [type(f) for f in data.extensions_of(giants_might)]
        assert extension_types == [fighter_rune_knight.GreatStature]

    def test_giants_might_gains_runic_juggernaut_at_level_18(self):
        data = self._build_up_to(18)
        giants_might = data.get_features_by_type(fighter_rune_knight.GiantsMight)[0]
        extension_types = [type(f) for f in data.extensions_of(giants_might)]
        assert extension_types == [
            fighter_rune_knight.GreatStature,
            fighter_rune_knight.RunicJuggernaut,
        ]

    def test_rune_carver_gains_master_of_runes_at_level_15_not_before(self):
        data_before = self._build_up_to(14)
        rune_carver = data_before.get_features_by_type(fighter_rune_knight.RuneCarver)[
            0
        ]
        assert data_before.extensions_of(rune_carver) == []

        data_after = self._build_up_to(15)
        rune_carver = data_after.get_features_by_type(fighter_rune_knight.RuneCarver)[0]
        assert [type(f) for f in data_after.extensions_of(rune_carver)] == [
            fighter_rune_knight.MasterOfRunes
        ]
