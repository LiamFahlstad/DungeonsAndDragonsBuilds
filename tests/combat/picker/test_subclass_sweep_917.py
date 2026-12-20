"""Combat effects of the 2024 subclass features that plan step 9.17 had
blocked on bugs and wiring (Notes/combat-effects-plan/phase-09-closing-the-gaps.md,
fixed in R182): Frenzy, Divine Fury, Fanatical Focus, Vow of Enmity, Avenging
Angel, Quivering Palm, Hand of Harm, Hand of Healing, Flurry of Healing and
Harm, Land's Aid, Wrath of the Sea, Stormborn, Aquatic Affinity's Swim Speed
and Guarded Mind. Each expected value is the rules text's, worked out for the
character's level and abilities; the picker rows are the ones the combat UI
lists (combat/fight/picker/effect_options.py)."""

from functools import cache

import pytest

from builds.examples.y2024_barbarian_berserker_rurik_bloodfang import (
    Y2024BarbarianBerserkerRurikBloodfangCharacterBuilder as Rurik,
)
from builds.examples.y2024_druid_land_rowan_thistledown import (
    Y2024DruidLandRowanThistledownCharacterBuilder as Rowan,
)
from builds.examples.y2024_druid_sea_coral_tidewalker import (
    Y2024DruidSeaCoralTidewalkerCharacterBuilder as Coral,
)
from builds.examples.y2024_fighter_psi_warrior_kestrel_mindshard import (
    Y2024FighterPsiWarriorKestrelMindshardCharacterBuilder as Kestrel,
)
from builds.examples.y2024_monk_mercy_amrita_softhand import (
    Y2024MonkMercyAmritaSofthandCharacterBuilder as Amrita,
)
from builds.examples.y2024_monk_open_hand_wei_stonefist import (
    Y2024MonkOpenHandWeiStonefistCharacterBuilder as Wei,
)
from builds.examples.y2024_paladin_vengeance_seraphine_wrathbound import (
    Y2024PaladinVengeanceSeraphineWrathboundCharacterBuilder as Seraphine,
)
from character_content.features.class_features.barbarian.barbarian_features import Rage
from character_content.features.class_features.druid.druid_features import WildShape
from character_content.features.subclass_features.barbarian.barbarian_path_of_the_berserker_features import (
    Frenzy,
)
from character_content.features.subclass_features.barbarian.barbarian_path_of_the_wild_heart_features import (
    PowerOfTheWilds,
)
from character_content.features.subclass_features.barbarian.barbarian_path_of_the_zealot_features import (
    DivineFury,
    FanaticalFocus,
)
from character_content.features.subclass_features.druid.druid_land_features import (
    LandsAid,
)
from character_content.features.subclass_features.druid.druid_sea_features import (
    AquaticAffinity,
    OceanicGift,
    Stormborn,
    WrathOfTheSea,
)
from character_content.features.subclass_features.fighter.fighter_psi_warrior_features import (
    GuardedMind,
)
from character_content.features.subclass_features.monk.monk_mercy_features import (
    PhysiciansTouch,
)
from character_content.features.subclass_features.paladin.paladin_vengeance_features import (
    AvengingAngel,
    VowOfEnmity,
)
from combat.fight.picker.effect_options import effect_options
from combat.fight.picker.feature_rows import feature_options
from combat.fight.saves import AmountKind, OptionKind
from combat.fight.new_combatant import combatant_from_character
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from model.character import Character
from model.content.combat_area import CombatAreaShape
from model.content.combat_modifiers import (
    AtTurnStart,
    AttackKind,
    AttacksAgainst,
    EndEvent,
    EndsWhen,
    Movement,
    Resistance,
    RollMode,
    WhoseTurn,
)
from model.content.combat_triggers import TriggerAim, TriggerEvent, trigger_problems
from tests._grants import grant


@cache
def _rows(builder) -> dict:
    """A build's feature rows in the picker, by name."""
    char = combatant_from_character(builder().build())
    return {
        option.name: option
        for _, options in effect_options(char)
        for option in options
        if option.kind == OptionKind.FEATURE
    }


def _bare(make_sources, character_class, level, features, **abilities) -> Character:
    """A bare character of `level` in `character_class` with `features`
    ((feature, parent type or None), ...) granted."""
    sources = make_sources(levels={character_class: level}, **abilities)
    for feature, parent in features:
        grant(sources).add_feature(feature, extends=parent)
    return Character(sources)


def _bare_rows(sheet: Character, top) -> dict:
    char = combatant_from_character(sheet)
    return {option.name: option for option in feature_options(char, top)}


def _rage_damage(level: int) -> int:
    # The Barbarian Features table's Rage Damage column.
    return 2 if level <= 8 else 3 if level <= 15 else 4


def _barbarian(make_sources, level: int) -> tuple[Character, Rage]:
    rage = Rage()
    sheet = _bare(
        make_sources,
        CharacterClass.BARBARIAN,
        level,
        [
            (rage, None),
            (Frenzy(), Rage),
            (DivineFury(), Rage),
            (FanaticalFocus(), Rage),
        ],
    )
    return sheet, rage


# Berserker ------------------------------------------------------------------


def test_frenzy_deals_rage_damage_d6s_of_the_weapons_type_on_a_hit():
    row = _rows(Rurik)["Frenzy"]
    # Barbarian level 3: Rage Damage +2, so 2d6.
    assert [str(r.dice) for r in row.rolls] == ["2d6"]
    assert row.type_choices == ("Bludgeoning", "Piercing", "Slashing")
    trigger = row.trigger
    assert trigger.event is TriggerEvent.HIT
    assert trigger.once_per_turn and not trigger.optional
    assert "Reckless Attack" in trigger.when and "Strength" in trigger.when
    # It spends no use of Rage and takes no action.
    assert row.action_cost is None
    assert not row.counts_uses


@pytest.mark.parametrize("level", [3, 9, 16, 20])
def test_frenzy_grows_with_the_rage_damage_bonus(make_sources, level):
    sheet, rage = _barbarian(make_sources, level)
    row = _bare_rows(sheet, rage)["Frenzy"]
    assert [str(r.dice) for r in row.rolls] == [f"{_rage_damage(level)}d6"]


# Zealot ---------------------------------------------------------------------


@pytest.mark.parametrize("level", [3, 6, 14, 20])
def test_divine_fury_is_1d6_plus_half_the_level_necrotic_or_radiant(
    make_sources, level
):
    sheet, rage = _barbarian(make_sources, level)
    row = _bare_rows(sheet, rage)["Divine Fury"]
    assert [str(r.dice) for r in row.rolls] == [f"1d6 + {level // 2}"]
    # The type is chosen each time: never the hit weapon's.
    assert [r.damage_type for r in row.rolls] == [None]
    assert row.type_choices == ("Necrotic", "Radiant")
    assert row.trigger.event is TriggerEvent.HIT
    assert row.trigger.once_per_turn and not row.trigger.optional
    assert "your Rage is active" in row.trigger.when
    assert row.action_cost is None and not row.counts_uses


@pytest.mark.parametrize("level", [6, 9, 16])
def test_fanatical_focus_rerolls_a_failed_save_with_the_rage_damage_bonus(
    make_sources, level
):
    sheet, rage = _barbarian(make_sources, level)
    row = _bare_rows(sheet, rage)["Fanatical Focus"]
    assert row.trigger.event is TriggerEvent.FAILS_SAVE
    assert row.reroll_save == _rage_damage(level)
    assert row.targets_self
    assert "Rage is active" in row.trigger.when
    assert row.action_cost is None and not row.counts_uses


# Vengeance ------------------------------------------------------------------


def test_vow_of_enmity_spends_channel_divinity_for_advantage_against_its_target():
    row = _rows(Seraphine)["Vow of Enmity"]
    assert row.counts_uses and row.feature_name == "Channel Divinity"
    # Part of the Attack action: no action of its own.
    assert row.action_cost is None
    assert row.condition == "Vow of Enmity"
    assert row.duration_seconds == 60
    (badge,) = row.badge_modifiers
    assert badge == (
        "Vow of Enmity",
        (AttacksAgainst(RollMode.ADVANTAGE, by_caster=True),),
    )
    assert VowOfEnmity.untriggered


def test_avenging_angel_gives_wings_and_a_frightful_aura(make_sources):
    angel = AvengingAngel()
    sheet = _bare(
        make_sources, CharacterClass.PALADIN, 20, [(angel, None)], charisma=20
    )
    rows = _bare_rows(sheet, angel)
    form = rows["Avenging Angel"]
    assert form.action_cost == "Bonus Action" and form.counts_uses
    assert form.targets_self and form.duration_seconds == 10 * 60
    ((name, modifiers),) = form.badge_modifiers
    assert name == "Avenging Angel"
    assert Movement(fly_ft=60, hovers=True) in modifiers
    aura = AtTurnStart(
        "Avenging Angel: Frightful Aura",
        WhoseTurn.ENEMY,
        when="it starts its turn in your Aura of Protection",
    )
    assert aura in modifiers

    fear = rows["Avenging Angel: Frightful Aura"]
    assert fear.ability == Ability.WISDOM
    # A Paladin's spell save DC: 8 + Charisma modifier (+5) + PB (+6).
    assert fear.dc == 8 + 5 + 6
    assert fear.condition == "Frightened + Frightful Aura"
    assert fear.duration_seconds == 60
    assert dict(fear.badge_modifiers)["Frightful Aura"] == (
        AttacksAgainst(RollMode.ADVANTAGE),
        EndsWhen((EndEvent.TAKES_DAMAGE,)),
    )
    # Part of the feature already used: no action, no use.
    assert fear.action_cost is None and not fear.counts_uses


# Open Hand ------------------------------------------------------------------


def test_quivering_palm_spends_4_focus_points_on_an_unarmed_strike_hit():
    sheet = Wei().build()
    row = _rows(Wei)["Quivering Palm"]
    assert row.trigger.event is TriggerEvent.HIT
    assert row.trigger.attacks is AttackKind.UNARMED
    assert row.counts_uses and row.uses_spent == 4
    assert row.feature_name == "Monk's Focus"
    assert row.action_cost is None
    # The vibrations last a number of days equal to the Monk level.
    monk = sheet.get_class_level(CharacterClass.MONK)
    assert row.condition == "Quivering Palm"
    assert row.duration_seconds == monk * 24 * 60 * 60


@pytest.mark.parametrize(
    "end, action",
    [
        ("Quivering Palm: end the vibrations", "Action"),
        ("Quivering Palm: end the vibrations (an attack)", None),
    ],
)
def test_ending_the_vibrations_then_a_constitution_save_for_10d12_force(end, action):
    sheet = Wei().build()
    rows = _rows(Wei)
    ending = rows[end]
    assert ending.ends_conditions == ("Quivering Palm",)
    assert ending.action_cost == action and not ending.counts_uses
    (burst,) = [
        r for r in rows.values() if r.trigger is not None and r.trigger.after == end
    ]
    assert burst.trigger.event is TriggerEvent.USES and not burst.trigger.optional
    assert burst.ability == Ability.CONSTITUTION and burst.half_on_save
    assert [(str(r.dice), r.damage_type) for r in burst.rolls] == [("10d12", "Force")]
    # The Focus save DC: 8 + Wisdom modifier + Proficiency Bonus.
    focus_dc = 8 + sheet.get_wisdom_modifier() + sheet.get_proficiency_bonus()
    assert burst.dc == focus_dc
    assert burst.action_cost is None and not burst.counts_uses


# Mercy ----------------------------------------------------------------------


def _mercy_amount() -> str:
    # Monk level 17: a d12 Martial Arts die, + the Wisdom modifier.
    sheet = Amrita().build()
    assert sheet.get_class_level(CharacterClass.MONK) == 17
    return f"1d12 + {sheet.get_wisdom_modifier()}"


def test_hand_of_harm_spends_a_focus_point_on_an_unarmed_strike_that_deals_damage():
    row = _rows(Amrita)["Hand of Harm"]
    assert [(str(r.dice), r.damage_type) for r in row.rolls] == [
        (_mercy_amount(), "Necrotic")
    ]
    trigger = row.trigger
    assert trigger.event is TriggerEvent.HIT
    assert trigger.attacks is AttackKind.UNARMED
    assert trigger.needs_damage and trigger.once_per_turn
    assert row.counts_uses and row.uses_spent == 1
    assert row.feature_name == "Monk's Focus"
    assert row.action_cost is None


def test_hand_of_healing_a_magic_action_or_free_in_a_flurry_of_blows():
    rows = _rows(Amrita)
    heal = rows["Hand of Healing"]
    assert heal.amount_kind == AmountKind.HEALING
    assert [str(r.dice) for r in heal.rolls] == [_mercy_amount()]
    assert heal.action_cost == "Action"
    assert heal.counts_uses and heal.feature_name == "Monk's Focus"
    assert heal.target_count == 1
    flurry = rows["Hand of Healing (Flurry of Blows)"]
    assert [str(r.dice) for r in flurry.rolls] == [_mercy_amount()]
    assert flurry.action_cost is None and not flurry.counts_uses


def test_flurry_of_healing_and_harm_spends_its_own_uses():
    rows = _rows(Amrita)
    heal = rows["Flurry of Healing and Harm: Hand of Healing"]
    harm = rows["Flurry of Healing and Harm: Hand of Harm"]
    for row in (heal, harm):
        assert row.counts_uses and row.feature_name == "Flurry of Healing and Harm"
        assert row.action_cost is None
    assert [str(r.dice) for r in heal.rolls] == [_mercy_amount()]
    assert [(str(r.dice), r.damage_type) for r in harm.rolls] == [
        (_mercy_amount(), "Necrotic")
    ]
    assert harm.trigger.event is TriggerEvent.HIT
    assert harm.trigger.needs_damage and harm.trigger.once_per_turn
    assert "Flurry of Blows" in harm.trigger.when


def test_physicians_touch_waits_for_a_change_adding_a_condition():
    # Its Hand of Harm Poisoned rider needs a change that adds a condition
    # (Phase 10): left None, it adds nothing to the rows.
    sheet = Amrita().build()
    assert PhysiciansTouch().combat_effects(sheet) is None
    assert PhysiciansTouch().combat_adjustments(sheet) == ()
    assert "Hand of Harm (Physician's Touch)" not in _rows(Amrita)


# Land -----------------------------------------------------------------------


def test_lands_aid_thorns_then_flowers():
    sheet = Rowan().build()
    rows = _rows(Rowan)
    thorns = rows["Land's Aid: thorns"]
    # Druid level 20: 4d6 (2d6, 3d6 at level 10, 4d6 at 14).
    assert [(str(r.dice), r.damage_type) for r in thorns.rolls] == [("4d6", "Necrotic")]
    assert thorns.ability == Ability.CONSTITUTION and thorns.half_on_save
    assert thorns.dc == sheet.calculate_difficulty_class_for_ability(Ability.WISDOM)
    assert thorns.action_cost == "Action"
    assert thorns.counts_uses and thorns.feature_name == "Wild Shape"
    flowers = rows["Land's Aid: flowers"]
    assert flowers.amount_kind == AmountKind.HEALING
    assert [str(r.dice) for r in flowers.rolls] == ["4d6"]
    assert flowers.target_count == 1
    assert flowers.action_cost is None and not flowers.counts_uses


@pytest.mark.parametrize(
    "level, dice", [(3, "2d6"), (9, "2d6"), (10, "3d6"), (14, "4d6")]
)
def test_lands_aid_dice_grow_at_druid_levels_10_and_14(make_sources, level, dice):
    sheet = _bare(make_sources, CharacterClass.DRUID, level, [])
    thorns, flowers = LandsAid().combat_effects(sheet)
    assert str(thorns.damage[0].dice) == dice
    assert thorns.area is not None and flowers.healing is not None
    assert thorns.area.shape is CombatAreaShape.SPHERE
    assert (thorns.area.size_ft, thorns.area.point_within_ft) == (10, 60)
    assert str(flowers.healing.dice) == dice


# Sea ------------------------------------------------------------------------


def test_wrath_of_the_sea_spends_wild_shape_and_sprays_as_it_is_manifested():
    sheet = Coral().build()
    rows = _rows(Coral)
    aura = rows["Wrath of the Sea"]
    assert aura.action_cost == "Bonus Action"
    assert aura.counts_uses and aura.feature_name == "Wild Shape"
    assert aura.targets_self and aura.duration_seconds == 10 * 60
    assert dict(aura.badge_modifiers)["Wrath of the Sea"] == (
        EndsWhen((EndEvent.INCAPACITATED,)),
    )
    dice = f"{max(1, sheet.get_wisdom_modifier())}d6"
    first = rows["Wrath of the Sea: spray"]
    later = rows["Wrath of the Sea: spray (later turns)"]
    for spray in (first, later):
        assert spray.ability == Ability.CONSTITUTION
        assert spray.dc == sheet.calculate_difficulty_class_for_ability(Ability.WISDOM)
        assert [(str(r.dice), r.damage_type) for r in spray.rolls] == [(dice, "Cold")]
        assert (spray.push.feet, spray.push.up_to, spray.push.largest) == (
            15,
            True,
            CreatureSize.LARGE,
        )
        assert not spray.counts_uses
    assert first.trigger.event is TriggerEvent.USES
    assert first.trigger.after == "Wrath of the Sea"
    assert first.trigger.aim is TriggerAim.ANOTHER
    assert first.action_cost is None  # part of the manifesting Bonus Action
    assert later.trigger is None and later.action_cost == "Bonus Action"


def _sea(make_sources, level: int, wisdom: int = 10) -> tuple[Character, WildShape]:
    wild_shape = WildShape(known_forms=[])
    features = [(wild_shape, None), (WrathOfTheSea(), WildShape)]
    if level >= 6:
        features.append((AquaticAffinity(), WrathOfTheSea))
    if level >= 10:
        features.append((Stormborn(), WrathOfTheSea))
    if level >= 14:
        features.append((OceanicGift(), WrathOfTheSea))
    sheet = _bare(make_sources, CharacterClass.DRUID, level, features, wisdom=wisdom)
    return sheet, wild_shape


def test_the_spray_rolls_at_least_one_die(make_sources):
    sheet, wild_shape = _sea(make_sources, 3, wisdom=8)
    spray = _bare_rows(sheet, wild_shape)["Wrath of the Sea: spray"]
    assert [str(r.dice) for r in spray.rolls] == ["1d6"]


@pytest.mark.parametrize("level, feet", [(3, 5), (5, 5), (6, 10), (14, 10)])
def test_aquatic_affinity_makes_the_emanation_10_feet(make_sources, level, feet):
    sheet, wild_shape = _sea(make_sources, level)
    spray = _bare_rows(sheet, wild_shape)["Wrath of the Sea: spray (later turns)"]
    assert f"{feet}-foot Emanation" in spray.note


def test_aquatic_affinity_gives_a_swim_speed_equal_to_the_speed(make_sources):
    sheet, _ = _sea(make_sources, 6)
    assert AquaticAffinity().movement(sheet) == Movement(swims=True)


def test_stormborn_flies_and_resists_while_wrath_of_the_sea_is_on(make_sources):
    sheet, wild_shape = _sea(make_sources, 10)
    aura = _bare_rows(sheet, wild_shape)["Wrath of the Sea"]
    modifiers = dict(aura.badge_modifiers)["Wrath of the Sea"]
    assert Movement(flies=True) in modifiers
    assert (
        Resistance((DamageType.COLD, DamageType.LIGHTNING, DamageType.THUNDER))
        in modifiers
    )
    assert Stormborn().combat_effects(sheet) == []
    # Below level 10 the badge has neither.
    sheet, wild_shape = _sea(make_sources, 6)
    aura = _bare_rows(sheet, wild_shape)["Wrath of the Sea"]
    assert dict(aura.badge_modifiers)["Wrath of the Sea"] == (
        EndsWhen((EndEvent.INCAPACITATED,)),
    )


# Psi Warrior ----------------------------------------------------------------


def test_guarded_mind_spends_a_psionic_energy_die_with_no_action():
    row = _rows(Kestrel)["Guarded Mind"]
    assert row.ends_conditions == (Condition.CHARMED, Condition.FRIGHTENED)
    assert row.targets_self
    assert row.counts_uses and row.feature_name == "Psionic Power"
    # "no action required", not Psionic Power's action.
    assert row.action_cost is None
    assert GuardedMind.untriggered


# Left None ------------------------------------------------------------------


def test_power_of_the_wilds_waits_for_its_lion(make_sources):
    sheet, _ = _barbarian(make_sources, 14)
    assert PowerOfTheWilds().combat_effects(sheet) is None


@pytest.mark.parametrize(
    "builder", [Rurik, Seraphine, Wei, Amrita, Rowan, Coral, Kestrel]
)
def test_their_triggers_name_rows_that_exist(builder):
    sheet = builder().build()
    for feature in sheet.iter_features_with_extensions():
        effects = feature.combat_effects(sheet)
        assert trigger_problems(feature.name, effects or []) == []
