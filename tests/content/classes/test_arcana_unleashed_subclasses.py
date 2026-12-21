"""The Arcana Unleashed 2024 subclasses checked together, where one table covers
several: Arcana Domain Cleric, Arcane Archer Fighter, Vestige Warlock, and the
Conjurer / Enchanter / Necromancer / Transmuter Wizards. One subclass's own
tests are in tests/content/classes/<class>/subclasses/.

Expected values are transcribed from SourceTexts/SubclassTexts2024/
(arcana_domain.txt, arcane_archer.txt, vestige_patron.txt, conjurer.txt,
enchanter.txt, necromancer.txt, transmuter.txt) and the 2024 PHB tables, and
are quoted in comments next to each assertion. Nothing is read off the
engine's own output.

Example builds (builds/examples/y2024_*) are rebuilt at lower class levels by
lowering the starter builder's base_class_level (tests/_example_builds.py)."""

import pytest
from content.spells import lists
from content.classes.cleric.subclasses import cleric_arcana
from content.classes.warlock.subclasses import warlock_vestige
from content.classes.wizard.subclasses import (
    wizard_conjurer,
    wizard_enchanter,
    wizard_necromancer,
    wizard_transmuter,
)
from content.classes.fighter.subclasses import fighter_arcane_archer as ArcherF
from rules.abilities import Skill
from rules.classes import CharacterClass
from engine.character.character import Character
from engine.features.feature import ActionType, RegainedOn
from builds.examples.y2024_cleric_arcana_maelis_runeward import (
    Y2024ClericArcanaMaelisRunewardCharacterBuilder,
)
from builds.examples.y2024_fighter_arcane_archer_sylvaine_farshot import (
    Y2024FighterArcaneArcherSylvaineFarshotCharacterBuilder,
)
from builds.examples.y2024_warlock_vestige_orsolya_hollowvow import (
    Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder,
)
from builds.examples.y2024_wizard_conjuration_corvin_farsummon import (
    Y2024WizardConjurationCorvinFarsummonCharacterBuilder,
)
from builds.examples.y2024_wizard_enchantment_seraphine_silvertongue import (
    Y2024WizardEnchantmentSeraphineSilvertongueCharacterBuilder,
)
from builds.examples.y2024_wizard_necromancy_mordecai_ashgrave import (
    Y2024WizardNecromancyMordecaiAshgraveCharacterBuilder,
)
from builds.examples.y2024_wizard_transmutation_alistair_formbend import (
    Y2024WizardTransmutationAlistairFormbendCharacterBuilder,
)
from tests._example_builds import build_example, feature_names, spell_levels

# ---------------------------------------------------------------------------
# Feature grant levels, straight from each text's "Level N:" headings

CLERIC = Y2024ClericArcanaMaelisRunewardCharacterBuilder

ARCHER = Y2024FighterArcaneArcherSylvaineFarshotCharacterBuilder

VESTIGE = Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder

CONJURER = Y2024WizardConjurationCorvinFarsummonCharacterBuilder

ENCHANTER = Y2024WizardEnchantmentSeraphineSilvertongueCharacterBuilder

NECROMANCER = Y2024WizardNecromancyMordecaiAshgraveCharacterBuilder

TRANSMUTER = Y2024WizardTransmutationAlistairFormbendCharacterBuilder

# (build class, {feature name: level the text grants it}, all-time options excluded)
FEATURE_LEVELS = {
    CLERIC: {
        # arcana_domain.txt
        "Modify Magic": 3,
        "Student of Arcana": 3,
        "Dispelling Recovery": 6,
        "Magical Mastery": 17,
    },
    ARCHER: {
        # arcane_archer.txt
        "Arcane Archer Lore": 3,
        "Arcane Shot": 3,
        "Curving Shot": 7,
        "Magical Ammunition": 7,
        "Ever-Ready Shot": 10,
        "Indomitable Teleport": 15,
        "Masterful Shots": 18,
    },
    VESTIGE: {
        # vestige_patron.txt
        "Vestige Companion": 3,
        "Vestige Spells": 3,
        "Vestige Power": 6,
        "Vestige Recovery": 10,
        "Semblance of Life": 14,
    },
    CONJURER: {
        # conjurer.txt
        "Benign Transposition": 3,
        "Conjuration Savant": 3,
        "Distant Transposition": 6,
        "Durable Summons": 6,
        "Focused Conjuration": 10,
        "Splintered Summons": 14,
    },
    ENCHANTER: {
        # enchanter.txt
        "Enchanting Conversationalist": 3,
        "Enchantment Savant": 3,
        "Hypnotic Presence": 3,
        "Split Enchantment": 6,
        "Instinctive Charm": 10,
        "Alter Memories": 14,
    },
    NECROMANCER: {
        # necromancer.txt
        "Necromancy Savant": 3,
        "Necromancy Spellbook": 3,
        "Grave Power": 6,
        "Undead Thralls": 6,
        "Harvest Undead": 10,
        "Death's Master": 14,
    },
    TRANSMUTER: {
        # transmuter.txt
        "Transmutation Savant": 3,
        "Transmuter's Stone": 3,
        "Wondrous Alteration": 3,
        "Empowered Transmutation": 6,
        "Potent Stone": 10,
        "Shape-Shifter": 10,
        "Master Transmuter": 14,
    },
}

# Class levels worth building at: just below and at every feature level.
BOUNDARY_LEVELS = {
    CLERIC: [2, 3, 5, 6, 16, 17, 18],
    ARCHER: [2, 3, 6, 7, 9, 10, 14, 15, 17, 18],
    VESTIGE: [2, 3, 5, 6, 9, 10, 13, 14, 15],
    CONJURER: [2, 3, 5, 6, 9, 10, 13, 14, 20],
    ENCHANTER: [2, 3, 5, 6, 9, 10, 13, 14, 20],
    NECROMANCER: [2, 3, 5, 6, 9, 10, 13, 14, 20],
    TRANSMUTER: [2, 3, 5, 6, 9, 10, 13, 14, 20],
}


def _savant_builders():
    """(school, subclass builder classes by level, spells to pick per level)."""
    return {
        "Conjuration": (
            {
                3: wizard_conjurer.WizardConjurerLevel3,
                5: wizard_conjurer.WizardConjurerLevel5,
                7: wizard_conjurer.WizardConjurerLevel7,
                9: wizard_conjurer.WizardConjurerLevel9,
                11: wizard_conjurer.WizardConjurerLevel11,
                13: wizard_conjurer.WizardConjurerLevel13,
                15: wizard_conjurer.WizardConjurerLevel15,
                17: wizard_conjurer.WizardConjurerLevel17,
            },
        ),
        "Enchantment": (
            {
                3: wizard_enchanter.WizardEnchanterLevel3,
                5: wizard_enchanter.WizardEnchanterLevel5,
                7: wizard_enchanter.WizardEnchanterLevel7,
                9: wizard_enchanter.WizardEnchanterLevel9,
                11: wizard_enchanter.WizardEnchanterLevel11,
                13: wizard_enchanter.WizardEnchanterLevel13,
                15: wizard_enchanter.WizardEnchanterLevel15,
                17: wizard_enchanter.WizardEnchanterLevel17,
            },
        ),
        "Necromancy": (
            {
                3: wizard_necromancer.WizardNecromancerLevel3,
                5: wizard_necromancer.WizardNecromancerLevel5,
                7: wizard_necromancer.WizardNecromancerLevel7,
                9: wizard_necromancer.WizardNecromancerLevel9,
                11: wizard_necromancer.WizardNecromancerLevel11,
                13: wizard_necromancer.WizardNecromancerLevel13,
                15: wizard_necromancer.WizardNecromancerLevel15,
                17: wizard_necromancer.WizardNecromancerLevel17,
            },
        ),
        "Transmutation": (
            {
                3: wizard_transmuter.WizardTransmuterLevel3,
                5: wizard_transmuter.WizardTransmuterLevel5,
                7: wizard_transmuter.WizardTransmuterLevel7,
                9: wizard_transmuter.WizardTransmuterLevel9,
                11: wizard_transmuter.WizardTransmuterLevel11,
                13: wizard_transmuter.WizardTransmuterLevel13,
                15: wizard_transmuter.WizardTransmuterLevel15,
                17: wizard_transmuter.WizardTransmuterLevel17,
            },
        ),
    }


# Wizard class table, "new level of spell slots": 2nd-level slots arrive at Wizard
# level 3, 3rd at 5, 4th at 7, 5th at 9, 6th at 11, 7th at 13, 8th at 15, 9th at 17.
# Savant: "two ... no higher than level 2" at 3, then one per new slot level.
SAVANT_MAX_SPELL_LEVEL = {3: 2, 5: 3, 7: 4, 9: 5, 11: 6, 13: 7, 15: 8, 17: 9}


def _annotation_levels(builder_class, field_name):
    """Spell levels permitted by a builder field's spell list, the one its
    annotation names (Annotated[SpellPick, Lists.CONJURATION.up_to(3)])."""
    import typing

    from engine.spells.spell_list import choice_list

    hints = typing.get_type_hints(builder_class, include_extras=True)
    spell_list = choice_list(hints[field_name])
    assert spell_list is not None, field_name
    levels = set()
    for part in spell_list.either or (spell_list,):
        assert part.levels is not None, (field_name, part)
        levels |= part.levels
    return levels


# (feature factory, action type, uses, regained_on) from each text.
RECHARGE_TABLE = [
    # conjurer.txt
    (
        wizard_conjurer.BenignTransposition,
        ActionType.BONUS_ACTION,
        RegainedOn.LONG_REST,
    ),
    (wizard_conjurer.SplinteredSummons, None, RegainedOn.LONG_REST),
    # enchanter.txt
    (
        wizard_enchanter.HypnoticPresence,
        ActionType.ACTION,
        RegainedOn.LONG_REST,
    ),
    (wizard_enchanter.SplitEnchantment, None, RegainedOn.LONG_REST),
    (
        wizard_enchanter.InstinctiveCharm,
        ActionType.REACTION,
        RegainedOn.LONG_REST,
    ),
    # necromancer.txt
    (wizard_necromancer.UndeadThralls, None, RegainedOn.LONG_REST),
    (wizard_necromancer.DeathsMaster, None, RegainedOn.LONG_REST),
    # transmuter.txt
    (wizard_transmuter.EmpoweredTransmutation, None, RegainedOn.LONG_REST),
    # arcana_domain.txt: "until you finish a Short or Long Rest"
    (cleric_arcana.DispellingRecovery, None, RegainedOn.SHORT_OR_LONG_REST),
    # arcane_archer.txt
    (ArcherF.ArcaneShot, None, RegainedOn.SHORT_OR_LONG_REST),
    (ArcherF.MagicalAmmunition, ActionType.ACTION, RegainedOn.SHORT_OR_LONG_REST),
    (ArcherF.EverReadyShot, None, RegainedOn.INITIATIVE_ROLL),
    # vestige_patron.txt: "until you finish a Long Rest"
    (
        warlock_vestige.VestigeRecovery,
        ActionType.REACTION,
        RegainedOn.LONG_REST,
    ),
    (warlock_vestige.SemblanceOfLife, None, RegainedOn.LONG_REST),
]

# ---------------------------------------------------------------------------
# Content integrity


WIZARD_SPELL_NAMES = {spell.rules.name for spell in lists.WIZARD}


@pytest.mark.parametrize(
    "build_class, level",
    [(b, lvl) for b, levels in BOUNDARY_LEVELS.items() for lvl in levels],
)
def test_subclass_features_granted_exactly_once_at_their_text_level(build_class, level):
    # Each feature appears once from the level its heading names, and never
    # before it (subclasses start at 3 in the 2024 engine).
    character = build_example(build_class, level)
    table = FEATURE_LEVELS[build_class]
    expected = sorted(name for name, at in table.items() if at <= level)
    actual = sorted(name for name in feature_names(character) if name in table)
    assert actual == expected


@pytest.mark.parametrize("build_class", list(FEATURE_LEVELS))
def test_grant_stamps_carry_the_text_level(build_class):
    # The level recorded on each grant is the level the text gives.
    character = build_example(build_class)
    stamps = {}
    for feature in character.iter_features_with_extensions():
        if feature.name in FEATURE_LEVELS[build_class]:
            stamps[feature.name] = character.stamp_of(feature).level
    assert stamps == FEATURE_LEVELS[build_class]


def test_examples_validate_and_idempotent_rebuild():
    # Rebuilding a Character from its own (copied) sources changes nothing.
    for build_class in FEATURE_LEVELS:
        character = build_example(build_class)
        again = Character(character.sources)
        assert feature_names(again) == feature_names(character)
        assert spell_levels(again) == spell_levels(character)
        for skill in Skill:
            assert again.get_skill_bonus(skill) == character.get_skill_bonus(skill)


@pytest.mark.parametrize(
    "school", ["Conjuration", "Enchantment", "Necromancy", "Transmutation"]
)
def test_savant_pick_levels_are_one_per_new_slot_level(school):
    builders = _savant_builders()[school][0]
    assert sorted(builders) == sorted(SAVANT_MAX_SPELL_LEVEL)
    for level, builder_class in builders.items():
        assert builder_class.__name__.endswith(f"Level{level}")


@pytest.mark.parametrize(
    "school", ["Conjuration", "Enchantment", "Necromancy", "Transmutation"]
)
def test_savant_picks_are_capped_by_the_slot_levels_available(school):
    # conjurer.txt etc.: "The chosen spell must be of a level for which you have
    # spell slots" (level 3: "no higher than level 2").
    builders = _savant_builders()[school][0]
    for level, builder_class in builders.items():
        fields = ["spell_1", "spell_2"] if level == 3 else ["spell"]
        for name in fields:
            assert max(_annotation_levels(builder_class, name)) == (
                SAVANT_MAX_SPELL_LEVEL[level]
            ), (school, level)


# ---------------------------------------------------------------------------
# Uses, recharge, activation, DC


@pytest.mark.parametrize(
    "intelligence, expected",
    # modifier = floor((score - 10) / 2); "(minimum of once)".
    [(1, 1), (8, 1), (10, 1), (11, 1), (12, 1), (13, 1), (14, 2), (16, 3), (20, 5)],
)
@pytest.mark.parametrize(
    "feature_class, character_class",
    [
        (wizard_conjurer.BenignTransposition, CharacterClass.WIZARD),
        (wizard_enchanter.HypnoticPresence, CharacterClass.WIZARD),
        (wizard_transmuter.EmpoweredTransmutation, CharacterClass.WIZARD),
        (ArcherF.ArcaneShot, CharacterClass.FIGHTER),
    ],
    ids=[
        "BenignTransposition",
        "HypnoticPresence",
        "EmpoweredTransmutation",
        "ArcaneShot",
    ],
)
def test_intelligence_modifier_uses_have_a_minimum_of_one(
    make_character, feature_class, character_class, intelligence, expected
):
    character = make_character(intelligence=intelligence, levels={character_class: 10})
    assert feature_class().number_of_uses(character) == expected


@pytest.mark.parametrize(
    "feature_class, action_type, regained",
    RECHARGE_TABLE,
    ids=[row[0].__name__ for row in RECHARGE_TABLE],
)
def test_recharge_and_action_cost(make_character, feature_class, action_type, regained):
    character = make_character(intelligence=10, levels={CharacterClass.WIZARD: 20})
    feature = feature_class()
    assert feature.regained_on(character) == regained
    if action_type is not None:
        assert feature.activation.action_type == action_type


@pytest.mark.parametrize(
    "feature_class",
    [
        wizard_conjurer.SplinteredSummons,
        wizard_enchanter.InstinctiveCharm,
        wizard_necromancer.UndeadThralls,
        wizard_necromancer.DeathsMaster,
        cleric_arcana.DispellingRecovery,
        ArcherF.MagicalAmmunition,
        warlock_vestige.VestigeRecovery,
        warlock_vestige.SemblanceOfLife,
    ],
)
def test_once_per_rest_features_have_exactly_one_use(make_character, feature_class):
    # "Once you use this feature ... you can't do so again until you finish a ... Rest."
    assert feature_class().number_of_uses(make_character()) == 1


def test_ranges_and_durations_match_the_text(make_character):
    assert wizard_conjurer.BenignTransposition().activation.range == "30 Feet"
    # conjurer.txt Distant Transposition: "increases to 60 feet"
    assert wizard_conjurer.DistantTransposition().activation.range == "60 Feet"
    hypnotic = wizard_enchanter.HypnoticPresence().activation
    assert (hypnotic.range, hypnotic.duration_text) == ("10 Feet", "1 Minute")
    assert hypnotic.duration_to_seconds() == 60
    assert wizard_enchanter.InstinctiveCharm().activation.range == "30 Feet"
    assert ArcherF.CurvingShot().activation.action_type == ActionType.BONUS_ACTION
    assert ArcherF.CurvingShot().activation.range == "60 Feet"
    assert ArcherF.IndomitableTeleport().activation.range == "60 Feet"
    assert ArcherF.MasterfulShots().activation.action_type == ActionType.REACTION
    assert wizard_necromancer.HarvestUndead().activation.action_type == (
        ActionType.REACTION
    )
    assert wizard_necromancer.UndeadThralls().activation.range == "60 Feet"


@pytest.mark.parametrize(
    "build_class",
    [
        CONJURER,
        ENCHANTER,
        NECROMANCER,
        TRANSMUTER,
    ],
)
def test_example_spells_are_all_wizard_spells(build_class):
    # Savant: "Choose ... Wizard spells from the <school> school".
    outside = [
        name
        for name in spell_levels(build_example(build_class))
        if name not in WIZARD_SPELL_NAMES
    ]
    assert outside == []
