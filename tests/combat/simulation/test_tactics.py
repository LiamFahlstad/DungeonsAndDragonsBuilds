"""The simulator's first tactic (combat/simulation/tactics.py): heal a dying
ally, else deal the most damage on average to the weakest enemy.

Expected values come from the 2024 rules and hand arithmetic: an attack
roll hits when d20 + its bonus is at least the target's Armor Class, but a 1
always misses and a 20 always hits, as a Critical Hit, which rolls the
damage dice twice; a saving throw succeeds when d20 + its modifier is at
least the DC; a die's average is (faces + 1) / 2 (1d6 is 3.5); a creature at
0 Hit Points that makes Death Saving Throws is dying; a spell of level 1 or
higher needs a spell slot of its level or higher (Cure Wounds heals 2d8 plus
the caster's Wisdom modifier, Guiding Bolt and Mind Spike take a slot).
A Bonus Action is used by the tactic's BONUS_ACTION_POLICY: Rage (a
Barbarian's Bonus Action on itself, for 10 minutes) and
Divine Favor (a Paladin's level 1 spell, a Bonus Action on itself, for 1
minute) are such rows; Second Wind (a Fighter's Bonus Action) only heals.
One left after the Action goes to DAMAGING_BONUS_ACTION_POLICY: "You can
expend 1 Focus Point to make three Unarmed Strikes as a Bonus Action"
(Flurry of Blows, Monk 10), "You can make an Unarmed Strike as a Bonus
Action"; Spiritual Weapon attacks as it's cast, then "as a Bonus Action on
your later turns", while its caster concentrates.
A Bonus Action that heals goes to a dying ally first: Healing Word (2d4 plus
the Wisdom modifier, and a Life Cleric's 2 plus the slot's level: 11 on
average from the LIFE_CLERIC below, with Wisdom +3), or a Potion of Healing (2d4 + 2: 7), which
is drunk or given to another. Second Wind heals its Fighter alone, 1d10 plus
its level. One slot a turn is spent on spells."""

import random
from dataclasses import replace

import pytest

import builds.characters.y2024_cleric_knowledge_thaddeus_loreweaver as thaddeus
from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from builds.characters.y2024_paladin_devotion_edmund import (
    Y2024PaladinDevotionEdmundCharacterBuilder as Edmund,
)
from combat.fight.new_combatant import combatant_from_character
from combat.fight.new_combatant import combatant_from_stat_block
from combat.fight.picker.effect_options import effect_options
from combat.fight.picker.spell_rows import spell_options
from combat.fight.saves import AmountKind, EffectOption
from combat.simulation.tactics import (
    HealThenAttack,
    expected_damage,
    has_damage_action,
    is_damaging_bonus_action,
    is_healing_bonus_action,
    is_lasting_bonus_action,
    lasting_row,
    most_useful_resistance,
    takes_a_bonus_action,
    takes_an_action,
    usable_actions,
)
from combat.simulation.targets import TargetChooser, TargetPolicies, TargetPolicy
from combat.simulation.turn import (
    RowUse,
    SimulatedFight,
    new_fight,
    start,
    take_turn,
    use_row,
)
from combat.lasting_effects.active_effects import UntilTurn
from combat.turns import ActionCost
from combat_effects.combat_effect import TurnEdge, TurnOf
from combat_effects.combat_effect import CombatDamage, CombatEffect, CombatHitPoints
from combat_effects.combat_effect import CombatInstances
from combat_effects.triggers import CombatTrigger, TriggerEvent
from content.monsters.cr_0.monsters import GoblinWarrior
from content.spells.spell_factory import SpellFactory
from engine.creatures.monster_abilities.attacks import MeleeAttack
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.saving_throws import SavingThrowEffect
from rules.abilities import Ability
from rules.damage import DamageType
from tests._builds import build

# A Knowledge Cleric with Wisdom +4: Cure Wounds heals 2d8 + 4, on
# average 13, Divine Spark heals 1d8 + 4, 8.5. Built once.
THADDEUS = thaddeus.Y2024ClericKnowledgeThaddeusLoreweaverCharacterBuilder().build()
# A Barbarian with 3 Rages, a Paladin with 3 level 1 spell slots and a
# Fighter. Built once.
YMIRA = Ymira().build()
EDMUND = Edmund().build()
OSRIC = Osric().build()
# A Monk 17 of the Open Hand, whose Flurry of Blows is three strikes and Bonus
# Unarmed Strike one, and a Circle of the Sea Druid. Built once.
WEI = build("Y2024MonkOpenHandWeiStonefistCharacterBuilder")
CORAL = build("Y2024DruidSeaCoralTidewalkerCharacterBuilder")
# A Life Cleric with 27 Hit Points, 4 level 1 and 2 level 2 slots, Healing Word
# and 3 Potions of Healing; a Monk with 27 Hit Points, 2 Potions of Healing and
# potions that last (Invisibility). Built once.
LIFE_CLERIC = build("Y2024_Cleric_Life_PC2")
KIVI = build("Y2024_Monk_Elements_KiviJatti")

# +10 to hit for 1d6 + 2 (5.5 on average), against AC 15: 5-20 hit, 16/20 *
# 5.5 = 4.4, and a 20's second 1d6, 3.5 / 20 = 0.175. 4.575 in all.
SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)
# +0 to hit for 2d6 + 2 (9 on average), against AC 15: 15-20 hit, 6/20 * 9 =
# 2.7, and a 20's second 2d6, 7 / 20 = 0.35. 3.05 in all: the higher average
# loses on its chance to hit.
WILD_SWING = MeleeAttack(
    name="Wild Swing",
    attack_bonus=0,
    damage=(CombatDamage("2d6 + 2", DamageType.BLUDGEONING),),
)


# An Action that heals 2d4 and deals no damage.
MEND = MonsterAbility(
    name="Mend",
    description="The creature heals a creature it touches.",
    combat_effects=(CombatEffect(name="Mend", healing=CombatHitPoints("2d4")),),
)


def _breath(half_on_success: bool) -> SavingThrowEffect:
    """DC 13 Constitution for 4d6 (14 on average)."""
    return SavingThrowEffect(
        name="Breath",
        ability=Ability.CONSTITUTION,
        dc=13,
        damage=(CombatDamage("4d6", DamageType.FIRE),),
        half_on_success=half_on_success,
    )


def _fixed_dice(monkeypatch):
    """Every die shows its highest face but a d20, which shows 10."""
    monkeypatch.setattr(random, "randint", lambda low, high: 10 if high == 20 else high)


def _monster(name: str, *actions, hp: int = 10) -> dict:
    """A Goblin Warrior (AC 15) called `name` with `actions` for its
    Actions and a +0 Constitution saving throw."""
    monster = combatant_from_stat_block(GoblinWarrior())
    monster["name"] = name
    monster["hp"] = hp
    monster["actions"] = list(actions)
    monster["Saving Throws"] = {"CON": 0}
    return monster


def _player(name: str, *, hp: int, failed_death_saves: int = 0) -> dict:
    """A player character with nothing to use (AC 12): only the dict keys
    the tactic reads. At 0 Hit Points it's dying."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": 30,
        "temp_hp": 0,
        "ac": 12,
        "_is_player": True,
        "conditions": ["Unconscious"] if hp == 0 else [],
        "death_saves_fail": failed_death_saves,
        "Ability Scores": {"DEX": 10},
    }


def _tactic() -> HealThenAttack:
    """The tactic, with both sides attacking the weakest enemy that is up."""
    weakest = TargetPolicies(
        TargetPolicy.WEAKEST, TargetPolicy.WEAKEST, finish_dying=False
    )
    return HealThenAttack(TargetChooser(weakest))


def _fight(monkeypatch, *combatants: dict) -> SimulatedFight:
    _fixed_dice(monkeypatch)
    sim = new_fight(list(combatants))
    start(sim)
    return sim


def _cleric() -> dict:
    return combatant_from_character(THADDEUS)


def test_expected_damage_of_an_attack_counts_its_chance_to_hit():
    target = _monster("Target")
    sure = _monster("A", SURE_STRIKE)
    wild = _monster("B", WILD_SWING)
    sure_row = _only_row(sure)
    wild_row = _only_row(wild)
    assert expected_damage(sure_row, target) == pytest.approx(4.575)
    assert expected_damage(wild_row, target) == pytest.approx(3.05)


def test_expected_damage_of_a_save_counts_half_on_a_success():
    # +0 against DC 13: 13-20 succeed, 8/20. Failing, 12/20 * 14 = 8.4; and
    # half on a success, 8/20 * 7 = 2.8 more.
    target = _monster("Target")
    assert expected_damage(_only_row(_monster("A", _breath(False))), target) == (
        pytest.approx(8.4)
    )
    assert expected_damage(_only_row(_monster("B", _breath(True))), target) == (
        pytest.approx(11.2)
    )


def test_the_row_with_more_expected_damage_is_chosen(monkeypatch):
    attacker = _monster("Attacker", WILD_SWING, SURE_STRIKE)
    hero = _player("Hero", hp=20)
    sim = _fight(monkeypatch, hero, attacker)
    use = _tactic()(sim, attacker)
    assert use is not None
    assert use.option.name == "Sure Strike"
    assert use.targets == (hero,)


def test_the_enemy_with_the_fewest_hit_points_is_targeted(monkeypatch):
    attacker = _monster("Attacker", SURE_STRIKE)
    # The attacker's own side's weakest, and a dying player, aren't targets.
    weak_friend = _monster("Weak Friend", hp=1)
    dying = _player("Dying", hp=0)
    strong = _player("Strong", hp=9)
    weak = _player("Weak", hp=3)
    also_weak = _player("Also Weak", hp=3)
    sim = _fight(monkeypatch, strong, dying, weak, also_weak, weak_friend, attacker)
    use = _tactic()(sim, attacker)
    assert use is not None
    assert use.targets == (weak,)


def test_a_dying_ally_is_healed(monkeypatch):
    cleric = _cleric()
    one_failure = _player("One Failure", hp=0, failed_death_saves=1)
    two_failures = _player("Two Failures", hp=0, failed_death_saves=2)
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, one_failure, two_failures, goblin)
    use = _tactic()(sim, cleric)
    assert use is not None
    # Cure Wounds heals 13 on average, Divine Spark 8.5.
    assert use.option.name == "Cure Wounds"
    assert use.targets == (two_failures,)


def test_with_no_dying_ally_the_healer_attacks(monkeypatch):
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, _player("Hurt", hp=1), goblin)
    use = _tactic()(sim, cleric)
    assert use is not None
    assert use.targets == (goblin,)


def test_a_spent_slot_is_not_chosen(monkeypatch):
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, goblin)
    slotted = {"Cure Wounds", "Guiding Bolt", "Mind Spike"}
    assert slotted <= {row.name for row in usable_actions(sim, cleric)}
    cleric["spell_slots"] = {level: 0 for level in cleric["spell_slots"]}
    assert not slotted & {row.name for row in usable_actions(sim, cleric)}
    use = _tactic()(sim, cleric)
    assert use is not None
    assert use.option.name not in slotted


def test_a_damage_type_left_to_choose_is_skipped_and_counted(monkeypatch):
    # Divine Spark's harm deals Necrotic or Radiant, as its user chooses.
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, goblin)
    tactic = _tactic()
    use = tactic(sim, cleric)
    assert use is not None
    assert use.option.name != "Divine Spark: harm"
    assert tactic.skipped["Divine Spark: harm"] == 1


def test_an_attack_whose_user_chooses_its_type_deals_the_first_listed(monkeypatch):
    # 1d6 + 2 at its highest is 8 damage of the first type, Thunder: 20 - 8,
    # as the d20's 10 + 10 hits AC 12. 1d4 Fire on top keeps its own type: 4.
    hammer = MeleeAttack(
        name="Hammer",
        attack_bonus=10,
        damage=(
            CombatDamage("1d6 + 2", None, (DamageType.THUNDER, DamageType.COLD)),
            CombatDamage("1d4", DamageType.FIRE),
        ),
    )
    ogre = _monster("Ogre", hammer)
    player = _player("Bo", hp=20)
    sim = _fight(monkeypatch, ogre, player)
    tactic = _tactic()
    use = tactic(sim, ogre)
    assert use is not None
    assert [roll.damage_type for roll in use.option.rolls] == ["Thunder", "Fire"]
    assert not tactic.skipped
    use_row(sim, use)
    assert player["hp"] == 8


def test_an_attack_on_a_target_with_no_armor_class_hits():
    # Nothing to miss against: 5.5, and a 20's second 1d6, 3.5 / 20 = 0.175.
    target = _player("No AC", hp=20)
    target["ac"] = None
    sure_row = _only_row(_monster("A", SURE_STRIKE))
    assert expected_damage(sure_row, target) == pytest.approx(5.675)


def test_an_incapacitated_creature_uses_nothing(monkeypatch):
    # Stunned gives Incapacitated: no action, Bonus Action or Reaction. The
    # Goblin's Dexterity 14 puts its turn first.
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, _player("Hero", hp=20), goblin)
    assert sim.fight.current_turn_group() == [goblin]
    assert _tactic()(sim, goblin) is not None
    goblin["conditions"] = ["Stunned"]
    assert _tactic()(sim, goblin) is None


def test_nothing_usable_gives_none(monkeypatch):
    unarmed = _monster("Unarmed")
    armed = _monster("Armed", SURE_STRIKE)
    dying = _player("Dying", hp=0)
    sim = _fight(monkeypatch, dying, unarmed, armed)
    tactic = _tactic()
    # No Action that rolls anything; and no enemy that's up to use one on.
    assert tactic(sim, unarmed) is None
    assert tactic(sim, armed) is None


def test_has_damage_action_needs_a_damaging_action():
    # A healing Action isn't one; an attack that deals damage is.
    mender = _monster("Mender", MEND)
    armed = _monster("Armed", SURE_STRIKE)
    sim = new_fight([mender, armed])
    assert not has_damage_action(sim, mender)
    assert has_damage_action(sim, armed)


def _only_row(monster: dict):
    rows = [row for row in usable_actions(new_fight([monster]), monster) if row.rolls]
    assert len(rows) == 1
    return rows[0]


def _named_row(char: dict, name: str) -> EffectOption:
    """char's picker row called `name`."""
    for _, rows in effect_options(char, all_spells=()):
        for row in rows:
            if row.name == name:
                return row
    raise LookupError(f"{char['name']} has no row {name!r}")


def _bonus_action_name(char: dict) -> str | None:
    """The name of the row HealThenAttack uses as char's Bonus Action."""
    use = _tactic().bonus_action(new_fight([char]), char)
    return None if use is None else use.option.name


def test_a_lasting_bonus_action_is_used_on_its_user():
    ymira = combatant_from_character(YMIRA)
    use = _tactic().bonus_action(new_fight([ymira]), ymira)
    assert use is not None
    assert use.user is ymira
    assert use.option.name == "Rage"
    assert use.targets == (ymira,)


def test_a_bonus_action_already_active_on_its_user_is_skipped():
    ymira = combatant_from_character(YMIRA)
    ymira["conditions"] = ["Rage"]
    assert _bonus_action_name(ymira) is None


def test_a_bonus_action_with_half_its_uses_left_is_used():
    # 2 of 3 Rages left: at least half.
    ymira = combatant_from_character(YMIRA)
    ymira["feature_uses_used"] = {"Rage": 1}
    assert _bonus_action_name(ymira) == "Rage"


def test_a_bonus_action_with_less_than_half_its_uses_left_is_skipped():
    # 1 of 3 Rages left: under half.
    ymira = combatant_from_character(YMIRA)
    ymira["feature_uses_used"] = {"Rage": 2}
    assert _bonus_action_name(ymira) is None


def test_a_bonus_action_spell_counts_its_slots():
    # Divine Favor takes a level 1 slot: 2 of 3 left is half, 1 is under.
    edmund = combatant_from_character(EDMUND)
    edmund["spell_slots"] = {1: 2}
    assert _bonus_action_name(edmund) == "Divine Favor"
    edmund["spell_slots"] = {1: 1}
    assert _bonus_action_name(edmund) is None


def test_a_concentration_bonus_action_is_skipped_while_its_user_concentrates():
    ymira = combatant_from_character(YMIRA)
    held = replace(_named_row(ymira, "Rage"), concentration=True)
    assert is_lasting_bonus_action(ymira, held)
    ymira["conditions"] = ["Concentrating"]
    assert not is_lasting_bonus_action(ymira, held)
    assert is_lasting_bonus_action(ymira, _named_row(ymira, "Rage"))


def test_a_one_off_bonus_action_is_not_used():
    # Second Wind heals its Fighter and gives no condition; a Rage that gave
    # none would be the same.
    osric = combatant_from_character(OSRIC)
    assert takes_a_bonus_action(osric, _named_row(osric, "Second Wind"))
    assert _bonus_action_name(osric) is None
    ymira = combatant_from_character(YMIRA)
    assert not is_lasting_bonus_action(
        ymira, replace(_named_row(ymira, "Rage"), condition="")
    )


@pytest.mark.parametrize(
    "change",
    [
        {"duration_seconds": None},
        {"until": UntilTurn(TurnEdge.END, TurnOf.CURRENT)},
    ],
    ids=["no duration", "until the end of the turn"],
)
def test_a_bonus_action_that_lasts_only_the_turn_is_not_used(change):
    ymira = combatant_from_character(YMIRA)
    assert not is_lasting_bonus_action(
        ymira, replace(_named_row(ymira, "Rage"), **change)
    )


def test_a_lasting_row_on_another_creature_or_with_an_action_is_not_used():
    ymira = combatant_from_character(YMIRA)
    rage = _named_row(ymira, "Rage")
    assert not is_lasting_bonus_action(ymira, replace(rage, targets_self=False))
    assert not is_lasting_bonus_action(
        ymira, replace(rage, action_cost=ActionCost.ACTION)
    )


def test_a_monster_s_bonus_action_is_one_its_stat_block_lists_so():
    # The Goblin Warrior's Nimble Escape is a Bonus Action, its Scimitar an
    # Action.
    goblin = combatant_from_stat_block(GoblinWarrior())
    escape = _named_row(goblin, "Nimble Escape")
    scimitar = _named_row(goblin, "Scimitar")
    assert takes_a_bonus_action(goblin, escape)
    assert not takes_an_action(goblin, escape)
    assert takes_an_action(goblin, scimitar)
    assert not takes_a_bonus_action(goblin, scimitar)


def test_an_incapacitated_creature_uses_no_bonus_action():
    ymira = combatant_from_character(YMIRA)
    ymira["conditions"] = ["Stunned"]
    assert _bonus_action_name(ymira) is None


def test_a_lasting_bonus_action_that_spends_nothing_is_used():
    # A Rage that counted no uses would cost nothing to use.
    ymira = combatant_from_character(YMIRA)
    free = replace(_named_row(ymira, "Rage"), counts_uses=False)
    ymira["feature_uses_used"] = {"Rage": 3}
    assert is_lasting_bonus_action(ymira, free)


def test_a_lasting_bonus_action_cantrip_is_used_with_no_slots_left():
    # A cantrip spends no spell slot; Divine Favor, of level 1, needs one.
    edmund = combatant_from_character(EDMUND)
    edmund["spell_slots"] = {1: 0}
    favor = _named_row(edmund, "Divine Favor")
    assert not is_lasting_bonus_action(edmund, favor)
    assert is_lasting_bonus_action(edmund, replace(favor, spell_level=0))


# The Bonus Action after the Action (DAMAGING_BONUS_ACTION_POLICY) ---------------


def _after(monkeypatch, char: dict, *others: dict) -> RowUse | None:
    """What HealThenAttack has char use as its Bonus Action after its
    Action, in a fight with `others`."""
    sim = _fight(monkeypatch, char, *others)
    return _tactic().bonus_action_after(sim, char)


def _name(use: RowUse | None) -> str | None:
    return None if use is None else use.option.name


def test_the_best_damaging_bonus_action_goes_on_the_weakest_enemy(monkeypatch):
    # Three strikes of Flurry of Blows deal more than Bonus Unarmed
    # Strike's one of the same.
    wei = combatant_from_character(WEI)
    healthy, hurt = _monster("Healthy", hp=9), _monster("Hurt", hp=4)
    use = _after(monkeypatch, wei, healthy, hurt)
    assert use is not None and use.user is wei
    assert use.option.name == "Flurry of Blows"
    assert use.targets == (hurt,)


def test_a_damaging_bonus_action_keeps_half_its_uses(monkeypatch):
    # 17 Focus Points: 9 left is at least half, 8 is under. Bonus Unarmed
    # Strike spends none.
    wei = combatant_from_character(WEI)
    wei["feature_uses_used"] = {"Monk's Focus": 8}
    assert _name(_after(monkeypatch, wei, _monster("Goblin"))) == "Flurry of Blows"
    wei["feature_uses_used"] = {"Monk's Focus": 9}
    assert _name(_after(monkeypatch, wei, _monster("Goblin"))) == "Bonus Unarmed Strike"


def test_no_damaging_bonus_action_once_the_bonus_action_is_spent(monkeypatch):
    wei = combatant_from_character(WEI)
    sim = _fight(monkeypatch, wei, _monster("Goblin"))
    wei["action_uses"] = {ActionCost.BONUS_ACTION: 1}
    assert _tactic().bonus_action_after(sim, wei) is None


def test_no_damaging_bonus_action_while_incapacitated(monkeypatch):
    wei = combatant_from_character(WEI)
    wei["conditions"] = ["Incapacitated"]
    assert _after(monkeypatch, wei, _monster("Goblin")) is None


def test_the_later_spray_waits_for_wrath_of_the_sea():
    coral = combatant_from_character(CORAL)
    spray = _named_row(coral, "Wrath of the Sea: spray (later turns)")
    coral["conditions"] = []
    assert not is_damaging_bonus_action(coral, spray)
    coral["conditions"] = ["Wrath of the Sea"]
    assert is_damaging_bonus_action(coral, spray)


def test_spiritual_weapon_is_cast_then_attacks_again_while_concentrating():
    cleric = _cleric()
    cast = _named_row(cleric, "Spiritual Weapon")
    again = _named_row(cleric, "Spiritual Weapon: attack again")
    assert is_damaging_bonus_action(cleric, cast)
    assert not is_damaging_bonus_action(cleric, again)
    cleric["conditions"] = ["Concentrating"]
    cleric["active_spells"] = [{"name": "Bless", "concentration": True}]
    assert not is_damaging_bonus_action(cleric, cast)  # it would end Bless
    assert not is_damaging_bonus_action(cleric, again)
    cleric["active_spells"] = [{"name": "Spiritual Weapon", "concentration": True}]
    assert not is_damaging_bonus_action(cleric, cast)
    assert is_damaging_bonus_action(cleric, again)


def test_witch_bolts_later_damage_is_not_judged(monkeypatch):
    # It hits the creature the casting did, which nothing records, and has
    # neither an attack roll nor a save to judge: passed over and counted.
    [_, later] = [
        row
        for row in spell_options(SpellFactory.create("Witch Bolt"), None)
        if row.name.startswith("Witch Bolt")
    ]
    wei = combatant_from_character(WEI)
    sim = _fight(monkeypatch, wei, _monster("Goblin"))
    tactic = _tactic()
    assert tactic.attack_enemy(sim, wei, [later]) is None
    assert tactic.skipped == {"Witch Bolt: later turn": 1}


@pytest.mark.parametrize(
    "change",
    [
        {"is_described": False},
        {"trigger": CombatTrigger(TriggerEvent.HIT)},
        {"rolls": ()},
        {"amount_kind": AmountKind.HEALING},
        {"targets_self": True},
        {"action_cost": ActionCost.ACTION},
        {"needs_conditions": ("Rage",)},
    ],
    ids=lambda change: next(iter(change)),
)
def test_a_bonus_action_row_the_damaging_rule_leaves_out(change):
    wei = combatant_from_character(WEI)
    strike = _named_row(wei, "Bonus Unarmed Strike")
    assert is_damaging_bonus_action(wei, strike)
    assert not is_damaging_bonus_action(wei, replace(strike, **change))


def test_a_monster_s_damaging_bonus_action_is_not_used(monkeypatch):
    goblin = _monster("Goblin")
    goblin["bonus_actions"] = [SURE_STRIKE]
    strike = _named_row(goblin, "Sure Strike")
    assert takes_a_bonus_action(goblin, strike)
    assert _after(monkeypatch, goblin, combatant_from_character(WEI)) is None


# ---- A Bonus Action that heals ----


def _before(monkeypatch, char: dict, *others: dict) -> RowUse | None:
    """What HealThenAttack has char use as its Bonus Action before its
    Action, in a fight with `others`."""
    sim = _fight(monkeypatch, char, *others)
    return _tactic().bonus_action(sim, char)


def test_a_bonus_action_heals_the_ally_nearest_death_first(monkeypatch):
    healer = combatant_from_character(LIFE_CLERIC)
    one_failure = _player("One Failure", hp=0, failed_death_saves=1)
    two_failures = _player("Two Failures", hp=0, failed_death_saves=2)
    use = _before(monkeypatch, healer, one_failure, two_failures)
    assert use is not None and use.user is healer
    assert use.option.name == "Healing Word"
    assert use.targets == (two_failures,)


def test_a_dying_ally_is_worth_the_last_slot_and_the_last_potion(monkeypatch):
    healer = combatant_from_character(LIFE_CLERIC)
    dying = _player("Dying", hp=0)
    healer["spell_slots"] = {1: 1, 2: 0}
    assert _name(_before(monkeypatch, healer, dying)) == "Healing Word"
    healer["spell_slots"] = {1: 0, 2: 0}
    healer["items_used"] = {"Potion of Healing": 2}
    use = _before(monkeypatch, healer, dying)
    assert use is not None and use.option.name == "Potion of Healing"
    assert use.targets == (dying,)
    healer["items_used"] = {"Potion of Healing": 3}
    assert _before(monkeypatch, healer, dying) is None


def test_a_dying_ally_comes_before_the_healer_itself(monkeypatch):
    healer = combatant_from_character(LIFE_CLERIC)
    healer["hp"] = 1
    dying = _player("Dying", hp=0)
    use = _before(monkeypatch, healer, dying)
    assert use is not None and use.targets == (dying,)


def test_second_wind_is_no_help_to_a_dying_ally(monkeypatch):
    osric = combatant_from_character(OSRIC)
    dying = _player("Dying", hp=0)
    assert _before(monkeypatch, osric, dying) is None
    osric["hp"] = 1
    use = _before(monkeypatch, osric, dying)
    assert use is not None and use.option.name == "Second Wind"
    assert use.targets == (osric,)


def test_an_enemy_or_a_creature_that_is_up_is_not_healed(monkeypatch):
    healer = combatant_from_character(LIFE_CLERIC)
    hurt = _player("Hurt", hp=1)
    assert _before(monkeypatch, healer, hurt, _monster("Goblin", hp=1)) is None


@pytest.mark.parametrize("hp, used", [(18, "Second Wind"), (19, None)])
def test_a_creature_heals_itself_at_half_its_hit_points(monkeypatch, hp, used):
    osric = combatant_from_character(OSRIC)
    assert osric["max_hp"] == 36
    osric["hp"] = hp
    assert _name(_before(monkeypatch, osric)) == used


def test_healing_itself_keeps_half_the_uses(monkeypatch):
    # A level 4 Fighter has 3 Second Winds: 2 left is at least half, 1 is not.
    osric = combatant_from_character(OSRIC)
    osric["hp"] = 1
    osric["feature_uses_used"] = {"Second Wind": 1}
    assert _name(_before(monkeypatch, osric)) == "Second Wind"
    osric["feature_uses_used"] = {"Second Wind": 2}
    assert _before(monkeypatch, osric) is None


def test_a_hurt_healer_drinks_a_potion_and_keeps_its_slots(monkeypatch):
    # Healing Word would heal more, but takes a slot.
    healer = combatant_from_character(LIFE_CLERIC)
    healer["hp"] = 13
    use = _before(monkeypatch, healer)
    assert use is not None and use.option.name == "Potion of Healing"
    assert use.targets == (healer,)
    # 1 of 3 left is under half.
    healer["items_used"] = {"Potion of Healing": 2}
    assert _before(monkeypatch, healer) is None


def test_the_bonus_action_that_heals_the_most_is_chosen(monkeypatch):
    # Healing Light heals 1d6 to 5d6, for as many of its dice.
    seren = combatant_from_character(
        build("Y2024WarlockCelestialSerenStarboundCharacterBuilder")
    )
    dying = _player("Dying", hp=0)
    assert _name(_before(monkeypatch, seren, dying)) == "Healing Light: 5d6"


def test_a_potion_drunk_heals_its_drinker_and_is_used_up(monkeypatch):
    healer = combatant_from_character(LIFE_CLERIC)
    healer["hp"] = 10
    sim = _fight(monkeypatch, healer, _monster("Goblin"))
    use = _tactic().bonus_action(sim, healer)
    assert use is not None
    use_row(sim, use)
    assert healer["hp"] == 20  # 2d4 + 2, every die at its highest
    assert healer["items_used"] == {"Potion of Healing": 1}
    assert healer["action_uses"] == {ActionCost.BONUS_ACTION: 1}


def test_healing_itself_comes_before_a_lasting_bonus_action(monkeypatch):
    kivi = combatant_from_character(KIVI)
    assert kivi["max_hp"] == 27
    kivi["hp"] = 14
    lasting = _before(monkeypatch, kivi)
    assert lasting is not None and is_lasting_bonus_action(kivi, lasting.option)
    kivi["hp"] = 13
    assert _name(_before(monkeypatch, kivi)) == "Potion of Healing"


def test_a_healer_still_attacks_after_its_bonus_action_heals(monkeypatch):
    """Healing Word brings the ally up, so the Action goes to the enemy; it
    can't spend a second slot that turn, so Cure Wounds and the other
    levelled spells are out."""
    healer = combatant_from_character(LIFE_CLERIC)
    dying = _player("Dying", hp=0)
    goblin = _monster("Goblin", hp=30)
    sim = _fight(monkeypatch, healer, dying, goblin)
    sim.fight.current_turn_idx = next(
        i for i, char in enumerate(sim.fight.initiative_order) if char is healer
    )
    tactic = _tactic()
    chosen = []

    def choose(sim: SimulatedFight, actor: dict) -> RowUse | None:
        use = tactic(sim, actor)
        chosen.append(use)
        return use

    take_turn(sim, choose, bonus_action=tactic.bonus_action)
    assert sim.bonus_actions_used == {"Healing Word": 1}
    assert dying["hp"] > 0
    assert sum(healer["spell_slots"].values()) == 5  # of 6
    assert [use.targets for use in chosen] == [(goblin,)]


def test_a_second_dying_ally_is_healed_with_the_action(monkeypatch):
    # The turn's slot is spent, so by Divine Spark, not Cure Wounds.
    healer = combatant_from_character(LIFE_CLERIC)
    sim = _fight(monkeypatch, healer, _player("A", hp=0), _player("B", hp=0))
    tactic = _tactic()
    first = tactic.bonus_action(sim, healer)
    assert first is not None
    use_row(sim, first)
    second = tactic(sim, healer)
    assert second is not None and second.option.name == "Divine Spark: heal"
    assert second.targets != first.targets


@pytest.mark.parametrize(
    "change",
    [
        {"is_described": False},
        {"action_cost": ActionCost.ACTION},
        {"amount_kind": AmountKind.TEMP_HP},
        {"rolls": ()},
        {"trigger": CombatTrigger(TriggerEvent.ROLLS_INITIATIVE)},
        {"needs_conditions": ("Rage",)},
    ],
)
def test_a_row_the_healing_rules_leave_out(change):
    osric = combatant_from_character(OSRIC)
    second_wind = _named_row(osric, "Second Wind")
    assert is_healing_bonus_action(osric, second_wind)
    assert not is_healing_bonus_action(osric, replace(second_wind, **change))


def test_a_monster_s_healing_bonus_action_is_not_used(monkeypatch):
    medic = _monster("Medic", hp=1)
    medic["bonus_actions"] = [MEND]
    row = _named_row(medic, "Mend")
    assert takes_a_bonus_action(medic, row) and not is_healing_bonus_action(medic, row)
    assert _before(monkeypatch, medic) is None


def _strike(kind: DamageType, dice: str, times: int = 1) -> MonsterAbility:
    """An Action that deals `dice` of `kind` damage `times` times."""
    return MonsterAbility(
        name=f"{kind.value} Strike",
        description="The creature strikes.",
        combat_effects=(
            CombatEffect(
                name=f"{kind.value} Strike",
                damage=(CombatDamage(dice, kind),),
                instances=CombatInstances(times),
            ),
        ),
    )


def _resistance_potions(char: dict) -> list[EffectOption]:
    """char's Potion of Resistance rows: one per type, Acid, Cold, Fire,
    Force, Lightning, Necrotic, Psychic, Radiant, Thunder."""
    rows = []
    for _, options in effect_options(char, all_spells=()):
        rows += [r for r in options if r.name.startswith("Potion of Resistance")]
    assert len(rows) == 9
    return rows


@pytest.mark.parametrize(
    "strikes, drunk",
    [
        # 7 of Fire on average beats 3.5 of Cold.
        ([[(DamageType.COLD, "1d6")], [(DamageType.FIRE, "2d6")]], "Fire"),
        # Added up over the enemies and their Actions: 3.5 + 3.5 of Fire
        # beats 5.5 of Cold.
        (
            [
                [(DamageType.COLD, "1d10"), (DamageType.FIRE, "1d6")],
                [(DamageType.FIRE, "1d6")],
            ],
            "Fire",
        ),
        # Three times 3.5 beats 9.
        ([[(DamageType.COLD, "2d8"), (DamageType.FIRE, "1d6", 3)]], "Fire"),
        # Equal: the first listed.
        ([[(DamageType.FIRE, "1d6"), (DamageType.COLD, "1d6")]], "Cold"),
        # No potion resists what they deal.
        ([[(DamageType.SLASHING, "2d6")]], None),
        ([], None),
    ],
)
def test_the_resistance_potion_is_for_what_the_enemies_deal_most(strikes, drunk):
    kivi = combatant_from_character(KIVI)
    enemies = []
    for number, actions in enumerate(strikes):
        enemies.append(_monster(f"Foe {number}", *(_strike(*one) for one in actions)))
    sim = new_fight([kivi, *enemies])
    row = lasting_row(sim, kivi, _resistance_potions(kivi))
    if drunk is None:
        assert row is None
    else:
        assert row is not None and row.name == f"Potion of Resistance: {drunk}"


def test_only_enemies_that_are_up_count_for_the_resistance_potion():
    kivi = combatant_from_character(KIVI)
    dead = _monster("Dead", _strike(DamageType.FIRE, "4d6"), hp=0)
    up = _monster("Up", _strike(DamageType.COLD, "1d6"))
    ally = combatant_from_character(KIVI)
    ally["name"] = "Ally"
    row = lasting_row(
        new_fight([kivi, ally, dead, up]), kivi, _resistance_potions(kivi)
    )
    assert row is not None and row.name == "Potion of Resistance: Cold"


def test_a_useless_resistance_potion_gives_way_to_the_next_lasting_row():
    kivi = combatant_from_character(KIVI)
    speed = _named_row(kivi, "Potion of Speed")
    rows = [*_resistance_potions(kivi), speed]
    slasher = _monster("Slasher", _strike(DamageType.SLASHING, "2d6"))
    burner = _monster("Burner", _strike(DamageType.FIRE, "1d6"))
    assert lasting_row(new_fight([kivi, slasher]), kivi, rows) is speed
    fiery = lasting_row(new_fight([kivi, burner]), kivi, rows)
    assert fiery is not None and fiery.name == "Potion of Resistance: Fire"


def test_a_row_that_does_more_than_resist_is_not_judged_by_its_resistance():
    # Rage gives Resistance to Bludgeoning, Piercing and Slashing damage, and
    # more besides: it's used whatever the enemies deal.
    ymira = combatant_from_character(YMIRA)
    rage = _named_row(ymira, "Rage")
    slasher = _monster("Slasher", _strike(DamageType.SLASHING, "2d6"))
    sim = new_fight([ymira, slasher])
    assert most_useful_resistance(sim, ymira, [rage]) is None
    assert lasting_row(new_fight([ymira]), ymira, [rage]) is rage
