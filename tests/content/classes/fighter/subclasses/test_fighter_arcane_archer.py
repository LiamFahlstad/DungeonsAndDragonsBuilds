"""Features and level builders of the subclass in
content/classes/fighter/subclasses/fighter_arcane_archer.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from rules.dice import Dice
from engine.character.character import Character
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from content.classes.fighter.subclasses import (
    fighter_arcane_archer,
    fighter_arcane_archer as ArcherF,
)
from tests._grants import apply_level
from content.spells import spell_classes as Spells
from building.character_builder import CharacterBuilder
from builds.examples.y2024_fighter_arcane_archer_sylvaine_farshot import (
    Y2024FighterArcaneArcherSylvaineFarshotCharacterBuilder,
)
from tests._example_builds import build_example, feature_names


class TestArcanaUnleashedSubclasses:
    """Subclasses from Arcana Unleashed (SourceTexts/SubclassTexts2024/)."""

    def test_arcane_archer_lore_grants_arcana_and_nature(self, make_sources):

        sources = make_sources()
        sources.add_effect(
            fighter_arcane_archer.ArcaneArcherLore(
                Spells.Druidcraft, Skill.ARCANA, Skill.NATURE
            )
        )
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.ARCANA)
        assert character.is_proficient_in_skill(Skill.NATURE)
        # A replacement must come from the Fighter's level 1 skills.
        with pytest.raises(ValueError):
            fighter_arcane_archer.ArcaneArcherLore(
                Spells.Druidcraft, Skill.ARCANA, Skill.STEALTH
            )

    def test_arcane_archer_lore_cantrip_is_druidcraft_or_prestidigitation(self):
        # arcane_archer.txt: "You know either the Druidcraft or the
        # Prestidigitation cantrip."
        from content.classes.fighter.subclasses import fighter_arcane_archer

        with pytest.raises(ValueError):
            fighter_arcane_archer.FighterArcaneArcherLevel3(
                cantrip=Spells.ControlFlames,
                arcane_shot_option_1=fighter_arcane_archer.BurstingShot(),
                arcane_shot_option_2=fighter_arcane_archer.ShadowShot(),
            )

    @pytest.mark.parametrize("intelligence, uses", [(16, 3), (8, 1)])
    def test_arcane_shot_uses_and_save_dc(self, make_character, intelligence, uses):

        character = make_character(
            intelligence=intelligence, levels={CharacterClass.FIGHTER: 18}
        )
        arcane_shot = fighter_arcane_archer.ArcaneShot()
        assert arcane_shot.number_of_uses(character) == uses
        modifier = (intelligence - 10) // 2
        assert arcane_shot.calculate_dc(character) == 8 + modifier + 6

    def test_arcane_shot_die_by_fighter_level(self):
        # arcane_archer.txt: "Your Arcane Shot Die is a d6 ... The die becomes
        # a d8 at level 10, a d10 at level 15, and a d12 at level 18."
        from content.classes.fighter.subclasses.fighter_arcane_archer import (
            ARCANE_SHOT_DIE,
        )

        expected = {
            3: "d6",
            9: "d6",
            10: "d8",
            14: "d8",
            15: "d10",
            17: "d10",
            18: "d12",
        }
        for level, die in expected.items():
            assert ARCANE_SHOT_DIE.at_level(level) == Dice.parse(die)


# proficiency bonus by character level, PHB class-table column (typed here)
PHB_PROFICIENCY = {
    **{level: 2 for level in range(1, 5)},
    **{level: 3 for level in range(5, 9)},
    **{level: 4 for level in range(9, 13)},
    **{level: 5 for level in range(13, 17)},
    **{level: 6 for level in range(17, 21)},
}

ARCHER = Y2024FighterArcaneArcherSylvaineFarshotCharacterBuilder

# ---------------------------------------------------------------------------
# Multiclass


def _multiclass_character(wizard_level):
    from builds.examples import (
        y2024_fighter_arcane_archer_sylvaine_farshot as archer,
        y2024_wizard_conjuration_corvin_farsummon as conjurer,
    )
    from content.species import gnome

    wizard = conjurer.get_starter_class_builder()
    wizard.base_class_level = 2
    fighter = archer.get_starter_class_builder()
    multiclass = fighter_arcane_archer.FighterArcaneArcherMulticlassBuilder(
        fighter_level_features=fighter.base_class_level_features,
        fighter_level=wizard_level,
    )
    builder = CharacterBuilder(
        name="Multiclass",
        starter_class_builder=wizard,
        species_builder=gnome.RockGnomeSpeciesBuilder(),
        multiclass_builders=[multiclass],
    )
    return builder.build().validate()


@pytest.mark.parametrize(
    "class_level, options",
    [
        (2, 0),
        (3, 2),
        (6, 2),
        (7, 3),
        (9, 3),
        (10, 4),
        (14, 4),
        (15, 5),
        (17, 5),
        (18, 6),
    ],
)
def test_arcane_shot_options_known_by_fighter_level(class_level, options):
    # arcane_archer.txt: "You learn two Arcane Shot options" at 3, "an
    # additional ... option ... when you reach Fighter levels 7, 10, 15, and 18".
    character = build_example(ARCHER, class_level)
    known = [
        f
        for f in character.iter_features_with_extensions()
        if f.origin == "Arcane Shot Option"
    ]
    assert len(known) == options
    assert len({f.name for f in known}) == options


def test_arcane_shot_options_attach_to_arcane_shot():
    character = build_example(ARCHER)
    shot = character.get_features_by_type(ArcherF.ArcaneShot)[0]
    attached = {f.name for f in character.extensions_of(shot)}
    options = {
        f.name
        for f in character.iter_features_with_extensions()
        if f.origin == "Arcane Shot Option"
    }
    assert options and options <= attached
    # Ever-Ready Shot (level 10) refines Arcane Shot too.
    assert "Ever-Ready Shot" in attached


@pytest.mark.parametrize("fighter_level", [3, 7, 10, 15, 18])
def test_arcane_shot_dc_uses_proficiency_bonus_for_each_level(
    make_character, fighter_level
):
    # arcane_archer.txt: "the DC equals 8 plus your Intelligence modifier and
    # Proficiency Bonus". INT 14 (+2).
    character = make_character(
        intelligence=14, levels={CharacterClass.FIGHTER: fighter_level}
    )
    expected = 8 + 2 + PHB_PROFICIENCY[fighter_level]
    assert ArcherF.ArcaneShot().calculate_dc(character) == expected
    for option in (
        ArcherF.BanishingShot(),
        ArcherF.GraspingShot(),
        ArcherF.PiercingShot(),
        ArcherF.SeekingShot(),
    ):
        assert option.calculate_dc(character) == expected, option.name


@pytest.mark.parametrize(
    "fighter_level, die",
    # arcane_archer.txt: d6, "d8 at level 10, a d10 at level 15, and a d12 at level 18".
    [
        (3, "d6"),
        (9, "d6"),
        (10, "d8"),
        (14, "d8"),
        (15, "d10"),
        (17, "d10"),
        (18, "d12"),
        (20, "d12"),
    ],
)
def test_arcane_shot_die_is_read_from_fighter_level(make_character, fighter_level, die):
    character = make_character(levels={CharacterClass.FIGHTER: fighter_level})
    assert ArcherF.ARCANE_SHOT_DIE.at(character) == Dice.parse(die)


@pytest.mark.parametrize(
    "fighter_level, wizard_level, die",
    # Fighter 3 + Wizard 15 is character level 18, but the die follows FIGHTER level.
    [(3, 15, "d6"), (9, 11, "d6"), (10, 10, "d8"), (14, 6, "d8")],
)
def test_arcane_shot_die_ignores_other_class_levels(
    make_character, fighter_level, wizard_level, die
):
    character = make_character(
        levels={
            CharacterClass.FIGHTER: fighter_level,
            CharacterClass.WIZARD: wizard_level,
        }
    )
    assert ArcherF.ARCANE_SHOT_DIE.at(character) == Dice.parse(die)


def test_arcane_archer_lore_cantrip_uses_intelligence(make_sources):
    # "Intelligence is your spellcasting ability for it."
    sources = make_sources(levels={CharacterClass.FIGHTER: 3})
    sources.spell_casting_ability = Ability.WISDOM
    apply_level(
        fighter_arcane_archer.FighterArcaneArcherLevel3(
            cantrip=Spells.Prestidigitation,
            arcane_shot_option_1=ArcherF.BurstingShot(),
            arcane_shot_option_2=ArcherF.ShadowShot(),
        ),
        sources,
    )
    character = Character(sources).validate()
    assert [s.name for s in character.spells] == ["Prestidigitation"]
    assert character.spells[0].ability == Ability.INTELLIGENCE
    assert character.is_proficient_in_skill(Skill.ARCANA)
    assert character.is_proficient_in_skill(Skill.NATURE)


def test_arcane_archer_example_has_arcana_and_nature():
    character = build_example(ARCHER, 3)
    assert character.is_proficient_in_skill(Skill.ARCANA)
    assert character.is_proficient_in_skill(Skill.NATURE)


def test_arcane_archer_lore_replacement_skill_is_a_fighter_level_1_skill():
    # Fighter level-1 list (2024 PHB): Acrobatics, Animal Handling, Athletics,
    # History, Insight, Intimidation, Perception, Survival.
    for skill in (Skill.ACROBATICS, Skill.SURVIVAL, Skill.PERCEPTION):
        ArcherF.ArcaneArcherLore(Spells.Druidcraft, Skill.ARCANA, skill)
    for skill in (Skill.STEALTH, Skill.MEDICINE, Skill.RELIGION):
        with pytest.raises(ValueError):
            ArcherF.ArcaneArcherLore(Spells.Druidcraft, Skill.ARCANA, skill)
    with pytest.raises(ValueError):
        # Both skills named the same: that is one proficiency, not two.
        ArcherF.ArcaneArcherLore(Spells.Druidcraft, Skill.ARCANA, Skill.ARCANA)


@pytest.mark.parametrize(
    "fighter_level, expected_options", [(2, 0), (3, 2), (7, 3), (10, 4)]
)
def test_multiclass_archer_features_follow_fighter_level_not_character_level(
    fighter_level, expected_options
):
    # Wizard 2 + Fighter N: the subclass table counts Fighter levels only.
    character = _multiclass_character(fighter_level)
    names = feature_names(character)
    assert ("Arcane Shot" in names) == (fighter_level >= 3)
    assert ("Curving Shot" in names) == (fighter_level >= 7)
    assert ("Ever-Ready Shot" in names) == (fighter_level >= 10)
    options = [
        f
        for f in character.iter_features_with_extensions()
        if f.origin == "Arcane Shot Option"
    ]
    assert len(options) == expected_options
    assert character.character_level == 2 + fighter_level


def test_multiclass_archer_dc_uses_total_level_proficiency(make_character):
    # Wizard 2 + Fighter 7 = character level 9: proficiency +4 (levels 9-12).
    character = _multiclass_character(7)
    assert character.get_proficiency_bonus() == 4
    intelligence_modifier = character.get_intelligence_modifier()
    assert ArcherF.ArcaneShot().calculate_dc(character) == 8 + 4 + intelligence_modifier
    assert ArcherF.ARCANE_SHOT_DIE.at(character) == Dice.parse("d6")
