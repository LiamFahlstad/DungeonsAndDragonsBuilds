"""Features and level builders of the subclass in
content/classes/warlock/subclasses/warlock_vestige.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from content.classes.warlock.subclasses.warlock_vestige import VestigeCompanion
from rules.abilities import Ability
from rules.classes import CharacterClass, WarlockVestigeDomain, WarlockVestigeType
from rules.damage import DamageType
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from engine.character.character import Character
from tests._grants import apply_level
from engine.character.character_sources import CharacterSources
from content.classes.warlock.subclasses import warlock_vestige
from rules.creatures import CreatureSize
from builds.examples.y2024_warlock_vestige_orsolya_hollowvow import (
    Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder,
)
from tests._example_builds import build_example, spell_levels
from tests._grants import names_and_levels
from tests._summons import cached_build, feature_of, only_spec


class TestArcanaUnleashedSubclasses:
    """Subclasses from Arcana Unleashed (SourceTexts/SubclassTexts2024/)."""

    def test_vestige_spells_war_domain_at_warlock_level_3(self):
        # vestige_patron.txt: "if you chose the War Domain for this feature,
        # when you reach Warlock level 3, you would have the Guiding Bolt, Magic
        # Weapon, Shield of Faith, and Spiritual Weapon spells prepared."
        from content.classes.warlock.subclasses import warlock_vestige
        from rules.classes import WarlockVestigeDomain, WarlockVestigeType

        sources = CharacterSources(spell_casting_ability=Ability.CHARISMA)
        apply_level(
            warlock_vestige.WarlockVestigeLevel3(
                WarlockVestigeType.FIEND, WarlockVestigeDomain.WAR
            ),
            sources,
        )
        assert sorted(names_and_levels(Character(sources))) == sorted(
            [
                ("Guiding Bolt", 3),
                ("Magic Weapon", 3),
                ("Shield of Faith", 3),
                ("Spiritual Weapon", 3),
            ]
        )

    @pytest.mark.parametrize(
        "vestige_type, damage_type",
        [
            ("CELESTIAL", DamageType.RADIANT),
            ("FIEND", DamageType.FIRE),
            ("UNDEAD", DamageType.NECROTIC),
        ],
    )
    def test_vestige_companion_stat_block(
        self, make_character, vestige_type, damage_type
    ):
        # vestige_patron.txt stat block: "Armor Class: 13 plus your Charisma
        # modifier"; "Hit Points: 4 + four times your Warlock level";
        # "Resistances Fire (Fiend only), Necrotic (Undead only), Radiant
        # (Celestial only)". Charisma 16 (+3), Warlock level 5.
        from content.classes.warlock.subclasses.warlock_vestige import _build_vestige
        from rules.classes import WarlockVestigeType

        character = make_character(charisma=16, levels={CharacterClass.WARLOCK: 5})
        vestige = _build_vestige(character, WarlockVestigeType[vestige_type])
        assert vestige.ac == 16
        assert vestige.hp == 24
        assert vestige.damage_resistances is not None
        assert [entry.damage_types for entry in vestige.damage_resistances] == [
            [damage_type]
        ]


VESTIGE = Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder

# ---------------------------------------------------------------------------
# Spell tables: always-prepared and savant picks


def _vestige_sources():
    return CharacterSources(spell_casting_ability=Ability.CHARISMA)


# Cleric Domain Spells tables (life/light/trickery/war_domain.txt), which
# vestige_patron.txt tells the Warlock to use at the same levels.
VESTIGE_DOMAIN_TABLES = {
    WarlockVestigeDomain.LIFE: {
        3: ["Aid", "Bless", "Cure Wounds", "Lesser Restoration"],
        5: ["Mass Healing Word", "Revivify"],
        7: ["Aura of Life", "Death Ward"],
        9: ["Greater Restoration", "Mass Cure Wounds"],
    },
    WarlockVestigeDomain.LIGHT: {
        3: ["Burning Hands", "Faerie Fire", "Scorching Ray", "See Invisibility"],
        5: ["Daylight", "Fireball"],
        7: ["Arcane Eye", "Wall of Fire"],
        9: ["Flame Strike", "Scrying"],
    },
    WarlockVestigeDomain.TRICKERY: {
        3: ["Charm Person", "Disguise Self", "Invisibility", "Pass without Trace"],
        5: ["Hypnotic Pattern", "Nondetection"],
        7: ["Confusion", "Dimension Door"],
        9: ["Dominate Person", "Modify Memory"],
    },
    WarlockVestigeDomain.WAR: {
        3: ["Guiding Bolt", "Magic Weapon", "Shield of Faith", "Spiritual Weapon"],
        5: ["Crusader's Mantle", "Spirit Guardians"],
        7: ["Fire Shield", "Freedom of Movement"],
        9: ["Hold Monster", "Steel Wind Strike"],
    },
}


@pytest.mark.parametrize("domain", list(VESTIGE_DOMAIN_TABLES))
def test_vestige_spells_follow_the_chosen_domain_table(domain):
    # vestige_patron.txt: "When you reach a Warlock level equal to a Cleric level
    # listed on the Domain Spells table ... you thereafter always have the listed
    # spells prepared."
    table = VESTIGE_DOMAIN_TABLES[domain]
    sources = _vestige_sources()
    builders = {
        3: warlock_vestige.WarlockVestigeLevel3(WarlockVestigeType.UNDEAD, domain),
        5: warlock_vestige.WarlockVestigeLevel5(domain),
        7: warlock_vestige.WarlockVestigeLevel7(domain),
        9: warlock_vestige.WarlockVestigeLevel9(domain),
    }
    running = {}
    for level in (3, 5, 7, 9):
        apply_level(builders[level], sources)
        for spell in table[level]:
            running[spell] = level
        assert spell_levels(Character(sources)) == running


def test_vestige_has_no_spell_grant_at_other_levels():
    # Rows exist only at 3, 5, 7 and 9: no other Vestige builder grants spells.
    for builder in (
        warlock_vestige.WarlockVestigeLevel6(),
        warlock_vestige.WarlockVestigeLevel10(),
        warlock_vestige.WarlockVestigeLevel14(),
    ):
        sources = _vestige_sources()
        apply_level(builder, sources)
        assert Character(sources).spells == []


def test_vestige_domain_choices_are_the_four_the_text_allows():
    # "Select one of the following Cleric domains: Life, Light, Trickery, or War."
    assert {d.name for d in WarlockVestigeDomain} == {
        "LIFE",
        "LIGHT",
        "TRICKERY",
        "WAR",
    }


# ---------------------------------------------------------------------------
# Vestige Companion stat block (vestige_patron.txt)


@pytest.mark.parametrize(
    "vestige_type, damage, power_name",
    [
        (WarlockVestigeType.CELESTIAL, DamageType.RADIANT, "Healing Touch"),
        (WarlockVestigeType.FIEND, DamageType.FIRE, "Fiendish Swap"),
        (WarlockVestigeType.UNDEAD, DamageType.NECROTIC, "Cursed Invocation"),
    ],
)
def test_vestige_stat_block_matches_the_text(
    make_character, vestige_type, damage, power_name
):
    # Warlock 5 (PB +3), CHA 16 (+3): AC 13+3=16, HP 4+4*5=24, spell attack 3+3=+6,
    # strike damage 1d6+3+3 = 1d6 + 6.
    character = make_character(charisma=16, levels={CharacterClass.WARLOCK: 5})
    vestige = warlock_vestige._build_vestige(character, vestige_type)
    assert vestige.ability_scores and vestige.saving_throws
    assert vestige.actions and vestige.bonus_actions
    assert (vestige.ac, vestige.hp) == (16, 24)
    assert [vestige.ability_scores[a.short_name] for a in Ability] == [
        1,
        14,
        10,
        15,
        15,
        16,
    ]
    assert [vestige.saving_throws[a.short_name] for a in Ability] == [-5, 2, 0, 2, 2, 3]
    assert (vestige.speed_ground_ft, vestige.speed_fly_ft) == (5, 30)
    assert vestige.initiative_bonus == 2
    assert vestige.size == CreatureSize.SMALL
    assert vestige.senses == "Passive Perception 12"
    strike = vestige.actions[0]
    assert strike.name == "Vestige's Strike"
    assert "+6" in strike.description and "1d6 + 6" in strike.description
    assert damage.value in strike.description
    assert power_name in vestige.bonus_actions[0].name


def test_vestige_hit_points_scale_with_warlock_level(make_character):
    # "4 + four times your Warlock level"
    for level, hp in ((3, 16), (10, 44), (14, 60)):
        character = make_character(levels={CharacterClass.WARLOCK: level})
        vestige = warlock_vestige._build_vestige(character, WarlockVestigeType.FIEND)
        assert vestige.hp == hp


@pytest.mark.parametrize("vestige_type", list(WarlockVestigeType))
def test_vestige_power_changes_the_divine_power_text_only_from_level_6(vestige_type):
    # vestige_patron.txt Level 6: "Your Vestige Companion now regains its use of
    # Divine Power whenever you finish a Short or Long Rest."
    before = warlock_vestige._build_vestige(build_example(VESTIGE, 5), vestige_type)
    after = warlock_vestige._build_vestige(build_example(VESTIGE, 6), vestige_type)
    assert before.bonus_actions and after.bonus_actions
    assert "Short or Long Rest" not in before.bonus_actions[0].description
    assert "Short or Long Rest" in after.bonus_actions[0].description


VESTIGE_BUILD = "Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder"

# ---------------------------------------------------------------------------
# Vestige Companion


def test_the_vestige_spec_follows_its_rules_text():
    sheet = cached_build(VESTIGE_BUILD)
    spec = only_spec(sheet, VestigeCompanion)
    assert spec.name == "Vestige Companion"
    # Its type changes only when a Long Rest ends: nothing to choose in a
    # fight.
    assert spec.choices(sheet) == []
    # "If the vestige is already manifested from this feature, its form
    # changes to the new one."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.lifetime is SummonLifetime.UNTIL_DISMISSED
    # "When the vestige drops to 0 Hit Points, it disappears."
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    # "It vanishes if you die."
    assert spec.drops_with_owner is True
    # "In combat, the vestige acts during your turn."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # A 1-minute ceremony, no resource.
    assert spec.costs == ()


def test_the_vestige_builds_the_builds_own_type():
    sheet = cached_build(VESTIGE_BUILD)
    feature = feature_of(sheet, VestigeCompanion)
    assert isinstance(feature, VestigeCompanion)
    (spec,) = feature.summons(sheet)
    vestige = spec.build(sheet, SummonContext())
    assert vestige.combatant_type == "Vestige Companion"
    warlock_level = sheet.get_class_level(CharacterClass.WARLOCK)
    # "Hit Points 4 + four times your Warlock level", "AC 13 plus your
    # Charisma modifier".
    assert vestige.hp == 4 + 4 * warlock_level
    assert vestige.ac == 13 + sheet.get_charisma_modifier()
    # Celestial: Radiant; Fiend: Fire; Undead: Necrotic.
    resisted = {"Celestial": "Radiant", "Fiend": "Fire", "Undead": "Necrotic"}
    assert [
        [d.value for d in e.damage_types] for e in vestige.damage_resistances or []
    ] == [[resisted[feature.vestige_type.value]]]
