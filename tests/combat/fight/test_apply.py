"""Applying a Use / Cast effect without the combat window
(combat/fight/apply.py's apply_effect): what it costs, the attack roll or
saving throw on each target, the damage and the condition, logged through
a RecordingLogger and asked through a ScriptedAsker, with test hooks that
count a triggered row the GM uses as applied: the contract a caller with
no window relies on.

Expected values are the 2024 rules: the Rules Glossary's Attack Roll,
Critical Hit, Saving Throw, Resistance, Concentration, Legendary
Resistance and Bonus Action (SourceTexts/RulesGlossary/), the Action
economy's one Action a turn, Shield's and Deflect Attacks' answers to a
hit, and Sneak Attack, the Topple and Vex masteries and Second Wind as the
Rogue's, the weapons' and the Fighter's texts have them."""

import random
from dataclasses import dataclass, field, replace

import pytest

from combat.fight.apply import RowApplied, apply_effect, apply_row
from combat.fight.asker import ScriptedAsker
from combat.fight.attack_rolls import AttackRoll
from combat.fight.damage import DamageSettings
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.new_combatant import combatant_from_character
from combat.fight.outcome_triggers import collect_outcomes
from combat.fight.picked import picked_effect
from combat.fight.picker.effect_options import ATTACKS, effect_options
from combat.fight.row_user import RowUser
from combat.fight.saves import CustomEffect, EffectOption
from combat.fight.step import StatusLine, Step
from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import AttackOutcome, Outcome, TriggerOutcome
from combat.turns import ActionCost, Phase
from engine.creatures.combatants import DamageTypeEntry
from builds.characters.y2024_bard_valor_clover import (
    Y2024BardValorCloverCharacterBuilder as Clover,
)
from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from builds.characters.y2024_monk_elements_kivi_jatti import (
    Y2024MonkElementsKiviJattiCharacterBuilder as Kivi,
)
from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
    Y2024RogueArcaneTricksterThumSchtockCharacterBuilder as Thum,
)
from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from rules.abilities import Ability
from rules.damage import DamageType

# Clover's Shield, cast with the free use Magic Initiate gives, as its
# triggered row is named.
FREE_SHIELD = "Shield (Magic Initiate)"

# The combat window's default Settings: what damage asks and rolls.
_SETTINGS = DamageSettings(
    ask_triggers=True,
    ask_concentration_saves=True,
    monsters_roll_concentration=False,
    monsters_roll_turn_dice=True,
)


@dataclass
class _NothingAnswers(RowUser):
    """ApplyHooks for a fight played without a window: a triggered row the
    GM uses (asked through the Asker) is applied as the Use / Cast dialog
    would apply it picked and left as it is (row_user.py's RowUser), with
    the window's default Settings, and kept in `rows_used` as (owner, row).
    What the attacks of one _apply came to, as it collected them, is kept
    in `outcomes`."""

    settings: DamageSettings = _SETTINGS
    outcomes: list[Outcome] = field(default_factory=list)
    rows_used: list[tuple[str, str]] = field(default_factory=list)

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        used = super().apply_row(owner, target, option, answers, ticked)
        if used:
            self.rows_used.append((owner["name"], option.name))
        return used

    def edit_trigger(self, firing: HitFiring):
        raise AssertionError("no row is opened in the dialog here")


def _creature(name: str, *, hp: int = 40, ac: int = 15, **keys) -> dict:
    return {
        "name": name,
        "hp": hp,
        "max_hp": 40,
        "temp_hp": 0,
        "ac": ac,
        "conditions": [],
        **keys,
    }


def _step(*chars: dict, asker: ScriptedAsker | None = None) -> Step:
    """A fight of chars in that order, on the first one's turn."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    return Step(fight, RecordingLogger(), asker or ScriptedAsker())


def _apply(
    step: Step,
    effect: CustomEffect,
    source: dict,
    *targets: dict,
    saved_targets: list[dict] | None = None,
    hooks: _NothingAnswers | None = None,
    settings: DamageSettings = _SETTINGS,
):
    """effect used by source (who pays for it) on targets, its outcomes
    collected (kept in hooks.outcomes) and what they trigger asked about
    once it's done, as the window's Apply does (with `settings`, the
    window's defaults unless given)."""
    hooks = hooks or _NothingAnswers(step)
    with collect_outcomes(step, hooks, ask=_SETTINGS.ask_triggers):
        before = len(step.collector.outcomes or ())
        applied = apply_effect(
            step,
            effect,
            list(targets),
            source=source,
            caster=source,
            saved_targets=saved_targets or [],
            hooks=hooks,
            settings=settings,
        )
        hooks.outcomes += (step.collector.outcomes or ())[before:]
    return applied


def _slash(target: dict, roll: AttackRoll, **keys) -> CustomEffect:
    """A +5 weapon attack against target for 7 Slashing damage, its roll
    typed in at the table."""
    return CustomEffect(
        name="Longsword",
        damage=[(7, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(target): roll},
        **keys,
    )


@pytest.mark.parametrize("total, hits", [(15, True), (16, True), (14, False)])
def test_an_attack_roll_hits_when_it_equals_or_exceeds_the_ac(total, hits):
    """Attack Roll: "If the total equals or exceeds the target's AC, the
    attack hits"; a miss deals no damage."""
    fighter, orc = _creature("Fighter"), _creature("Orc", ac=15)
    step = _step(fighter, orc)

    applied = _apply(step, _slash(orc, AttackRoll(total=total)), fighter, orc)

    assert applied is not None and applied.rolls == (hits,)
    assert orc["hp"] == (40 - 7 if hits else 40)


def test_a_natural_20_is_a_critical_hit_whatever_the_ac():
    """Critical Hit: a 20 on the d20 hits "regardless of any modifiers or
    the target's AC", and its damage dice are rolled twice (here the
    dialog's critical damage, 12)."""
    fighter, golem = _creature("Fighter"), _creature("Golem", ac=30)
    step = _step(fighter, golem)
    effect = _slash(golem, AttackRoll(natural=20), critical_damage=[(12, "Slashing")])

    applied = _apply(step, effect, fighter, golem)

    assert applied is not None and applied.rolls == (True,)
    assert golem["hp"] == 40 - 12


def test_a_natural_1_misses_whatever_the_ac():
    """Attack Roll: a 1 on the d20 misses regardless of modifiers or AC."""
    fighter, slime = _creature("Fighter"), _creature("Slime", ac=5)
    step = _step(fighter, slime)

    applied = _apply(step, _slash(slime, AttackRoll(natural=1)), fighter, slime)

    assert applied is not None and applied.rolls == (False,)
    assert slime["hp"] == 40


def _fireball(target: dict, total: int, **keys) -> CustomEffect:
    """28 Fire damage, a DC 15 Dexterity save for half, target's save total
    typed in at the table."""
    return CustomEffect(
        name="Fireball",
        damage=[(28, "Fire")],
        ability=Ability.DEXTERITY,
        dc=15,
        typed_totals={id(target): total},
        **keys,
    )


@pytest.mark.parametrize("total, saved, hp", [(15, True, 40 - 14), (14, False, 12)])
def test_a_save_that_meets_the_dc_halves_the_damage(total, saved, hp):
    """Saving Throw: it succeeds if the total equals or exceeds the DC;
    Fireball deals half damage (rounded down) on a success."""
    wizard, goblin = _creature("Wizard"), _creature("Goblin")
    step = _step(wizard, goblin)

    applied = _apply(step, _fireball(goblin, total), wizard, goblin)

    assert applied is not None and applied.rolls == (saved,)
    assert goblin["hp"] == hp


def test_a_failed_save_gives_the_condition_and_a_made_one_avoids_it():
    """A save against an effect's condition avoids it on a success."""
    cleric, failed, made = _creature("Cleric"), _creature("Bandit"), _creature("Scout")
    step = _step(cleric, failed, made)
    effect = CustomEffect(
        name="Command",
        condition="Prone",
        ability=Ability.WISDOM,
        dc=13,
        typed_totals={id(failed): 12, id(made): 13},
    )

    applied = _apply(step, effect, cleric, failed, made)

    assert applied is not None and applied.rolls == (False, True)
    assert "Prone" in failed["conditions"]
    assert "Prone" not in made["conditions"]


def test_a_target_marked_saved_by_hand_takes_half_and_no_condition():
    """With no save rolled here, a target the GM marked ½ Saved counts as
    having made it."""
    druid, ogre = _creature("Druid"), _creature("Ogre")
    step = _step(druid, ogre)
    effect = CustomEffect(
        name="Thunderwave", condition="Prone", damage=[(9, "Thunder")]
    )

    _apply(step, effect, druid, ogre, saved_targets=[ogre])

    assert ogre["hp"] == 40 - 4
    assert "Prone" not in ogre["conditions"]


def test_legendary_resistance_turns_a_failed_save_into_a_success():
    """Legendary Resistance: "If the creature fails a saving throw, it can
    choose to succeed instead", spending one of its uses."""
    wizard = _creature("Wizard")
    dragon = _creature("Dragon", legendary_resistances=3, legendary_resistances_left=3)
    step = _step(wizard, dragon)
    effect = _fireball(dragon, 5, use_legendary_resistance=True)

    applied = _apply(step, effect, wizard, dragon)

    assert applied is not None and applied.rolls == (True,)
    assert dragon["legendary_resistances_left"] == 2
    assert dragon["hp"] == 40 - 14


def test_healing_goes_to_the_target():
    """Hit Points regained are added to the target's current Hit Points."""
    cleric, fighter = _creature("Cleric"), _creature("Fighter", hp=5)
    step = _step(cleric, fighter)

    _apply(step, CustomEffect(name="Cure Wounds", healing=9), cleric, fighter)

    assert fighter["hp"] == 14


def test_nothing_is_applied_when_every_target_is_dead():
    """A monster at 0 Hit Points is dead; the effect does nothing to it."""
    fighter, orc = _creature("Fighter"), _creature("Orc", hp=0)
    step = _step(fighter, orc)

    applied = _apply(step, _slash(orc, AttackRoll(total=20)), fighter, orc)

    assert applied is None
    assert step.result.status == [StatusLine("Nothing applied: every target is dead.")]


@pytest.mark.parametrize("go_ahead", [False, True])
def test_a_second_action_in_a_turn_is_asked_about_first(go_ahead):
    """A creature takes one Action on its turn. Using one more is asked
    about, and nothing is done when the GM says no."""
    fighter = _creature("Fighter", action_uses={ActionCost.ACTION: 1})
    orc = _creature("Orc")
    asker = ScriptedAsker(answers=[go_ahead])
    step = _step(fighter, orc, asker=asker)
    effect = _slash(orc, AttackRoll(total=20), action_cost=ActionCost.ACTION)

    applied = _apply(step, effect, fighter, orc)

    assert asker.asked == [
        ("Fighter", "Use Longsword", ["Action: already used this turn"])
    ]
    assert (applied is not None) is go_ahead
    assert orc["hp"] == (40 - 7 if go_ahead else 40)
    assert fighter["action_uses"][ActionCost.ACTION] == (2 if go_ahead else 1)


def _attacks(hooks: _NothingAnswers) -> list[AttackOutcome]:
    """What the attacks came to, as their Apply collected them, without
    what the damage set off (DamageOutcome)."""
    return [o for o in hooks.outcomes if isinstance(o, AttackOutcome)]


def test_a_hit_answered_with_shield_becomes_a_miss():
    """Shield: "you have a +5 bonus to AC, including against the triggering
    attack", so Clover's AC 18 is 23 against a 20, a miss, which deals no
    damage: what the attack comes to is a miss with 0 damage."""
    fighter = _creature("Fighter")
    clover = combatant_from_character(Clover().build())
    hp = clover["hp"]
    asker = ScriptedAsker(trigger_uses={FREE_SHIELD: None})
    step = _step(fighter, clover, asker=asker)
    hooks = _NothingAnswers(step)

    applied = _apply(
        step, _slash(clover, AttackRoll(total=20)), fighter, clover, hooks=hooks
    )

    assert hooks.rows_used == [("Clover", FREE_SHIELD)]
    assert applied is not None and applied.rolls == (False,)
    assert clover["hp"] == hp
    assert [(type(o), o.hit, o.damage_dealt) for o in _attacks(hooks)] == [
        (AttackOutcome, False, 0)
    ]


def test_a_hit_answered_with_deflect_attacks_takes_its_roll_off_the_damage():
    """Deflect Attacks: "reduce the attack's total damage against you", by
    1d10 + Kivi's Dexterity modifier and Monk level (+8), as rolled for it
    at the table: 12 off a 20 Slashing hit leaves 8."""
    fighter = _creature("Fighter")
    kivi = combatant_from_character(Kivi().build())
    hp = kivi["hp"]
    asker = ScriptedAsker(trigger_uses={"Deflect Attacks": 12})
    step = _step(fighter, kivi, asker=asker)
    hooks = _NothingAnswers(step)

    greatsword = CustomEffect(
        name="Greatsword",
        damage=[(20, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(kivi): AttackRoll(total=25)},
    )

    applied = _apply(step, greatsword, fighter, kivi, hooks=hooks)

    assert [row for _, row in hooks.rows_used] == ["Deflect Attacks"]
    assert applied is not None and applied.rolls == (True,)
    assert kivi["hp"] == hp - 8


def test_a_hit_declined_is_dealt_as_it_is():
    """Shield asked about and declined: the 20 hits AC 18, and all 7 damage
    is dealt."""
    fighter = _creature("Fighter")
    clover = combatant_from_character(Clover().build())
    hp = clover["hp"]
    asker = ScriptedAsker()
    step = _step(fighter, clover, asker=asker)
    hooks = _NothingAnswers(step)

    applied = _apply(
        step, _slash(clover, AttackRoll(total=20)), fighter, clover, hooks=hooks
    )

    assert [[f.row.name for f in asked] for asked in asker.asked_triggers] == [
        [FREE_SHIELD]
    ]
    assert hooks.rows_used == []
    assert applied is not None and applied.rolls == (True,)
    assert clover["hp"] == hp - 7


def test_each_attack_is_answered_once_with_the_damage_it_dealt():
    """One attack roll per target, each collected once (after_attack) with
    the damage that target took: all 7 for the Orc, half of it rounded down
    for the Ogre, which has Resistance to Slashing damage."""
    fighter, orc = _creature("Fighter"), _creature("Orc", ac=15)
    ogre = _creature(
        "Ogre",
        ac=15,
        damage_resistances=[DamageTypeEntry(damage_types=[DamageType.SLASHING])],
    )
    step = _step(fighter, orc, ogre)
    hooks = _NothingAnswers(step)
    effect = CustomEffect(
        name="Longsword",
        damage=[(7, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(orc): AttackRoll(total=20), id(ogre): AttackRoll(total=20)},
    )

    _apply(step, effect, fighter, orc, ogre, hooks=hooks)

    assert [(o.target["name"], o.hit, o.damage_dealt) for o in _attacks(hooks)] == [
        ("Orc", True, 7),
        ("Ogre", True, 3),
    ]


@pytest.mark.parametrize("damage, dc", [(7, 10), (30, 15)])
def test_damage_taken_while_concentrating_owes_a_save(damage, dc):
    """Concentration: taking damage asks for a Constitution save, "DC 10 or
    half the damage taken (round down), whichever number is higher": a
    player's is owed on its card, to roll at the table."""
    fighter = _creature("Fighter")
    cleric = _creature("Cleric", conditions=["Concentrating"], _is_player=True)
    step = _step(fighter, cleric)
    effect = CustomEffect(
        name="Longsword",
        damage=[(damage, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(cleric): AttackRoll(total=20)},
    )

    _apply(step, effect, fighter, cleric)

    assert cleric["concentration_checks"] == [dc]
    assert "Concentrating" in cleric["conditions"]


@pytest.mark.parametrize("d20, kept", [(9, False), (10, True)])
def test_a_player_s_concentration_save_is_rolled_when_players_roll(
    monkeypatch, d20, kept
):
    """With players_roll_concentration on, a player's Concentration save is
    rolled at once: a Constitution save (here +0) against DC 10 for 7
    damage, kept on 10 or more, and on a failure Concentrating ends. None
    is left owed on the card."""
    monkeypatch.setattr(random, "randint", lambda low, high: d20)
    fighter = _creature("Fighter")
    cleric = _creature("Cleric", conditions=["Concentrating"], _is_player=True)
    cleric["Ability Scores"] = {"CON": 10}
    step = _step(fighter, cleric)
    effect = CustomEffect(
        name="Longsword",
        damage=[(7, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(cleric): AttackRoll(total=20)},
    )

    _apply(
        step,
        effect,
        fighter,
        cleric,
        settings=replace(_SETTINGS, players_roll_concentration=True),
    )

    assert "concentration_checks" not in cleric
    assert ("Concentrating" in cleric["conditions"]) == kept


def test_a_non_player_s_concentration_save_stays_with_monsters_roll():
    """players_roll_concentration is a player's alone: with
    monsters_roll_concentration off, an ally's save is still owed."""
    fighter = _creature("Fighter")
    ally = _creature("Ally", conditions=["Concentrating"])
    step = _step(fighter, ally)
    effect = CustomEffect(
        name="Longsword",
        damage=[(7, "Slashing")],
        attack_bonus=5,
        typed_attacks={id(ally): AttackRoll(total=20)},
    )

    _apply(
        step,
        effect,
        fighter,
        ally,
        settings=replace(_SETTINGS, players_roll_concentration=True),
    )

    assert ally["concentration_checks"] == [10]


def test_with_no_window_the_status_line_is_what_the_step_said():
    """With nobody showing it partway, the line a rule reads back (to put
    it back after its triggers' log lines) is what the step said since it
    last logged, and nothing is handed over."""
    step = _step(_creature("Fighter"))
    step.result.say("Fighter: 20 vs AC 18, hit")
    step.result.add_to_status(["Shield: no slots left"])

    assert step.show_so_far() == "Fighter: 20 vs AC 18, hit; Shield: no slots left"
    assert len(step.result.status) == 2


def _row(char: dict, name: str, title: str | None = None) -> EffectOption:
    """char's picker row `name` (under the heading `title`, if given)."""
    return next(
        option
        for heading, options in effect_options(char, ())
        if title is None or heading == title
        for option in options
        if option.name == name
    )


def _weapon(char: dict, name: str, *rolls: tuple[dict, int]) -> CustomEffect:
    """char's weapon attack `name`, picked and left as it is, with each
    (target, total) roll typed in at the table."""
    effect = picked_effect(_row(char, name, ATTACKS), {}, owner=char)
    assert effect is not None
    typed = {id(target): AttackRoll(total=total) for target, total in rolls}
    return replace(effect, typed_attacks=typed)


def test_what_one_applys_hits_trigger_is_asked_about_once():
    """Topple: "If you hit a creature with this weapon, you can force the
    creature to make a Constitution saving throw". Ymira's Maul hits the
    Orc and the Ogre in one Apply (18 against AC 15), and the GM is asked
    once, about both hits in the one question (with whatever else the hits
    offer, such as Frenzy)."""
    ymira = combatant_from_character(Ymira().build())
    orc, ogre = _creature("Orc", ac=15), _creature("Ogre", ac=15)
    asker = ScriptedAsker()
    step = _step(ymira, orc, ogre, asker=asker)

    maul = _weapon(ymira, "Maul", (orc, 18), (ogre, 18))
    _apply(step, maul, ymira, orc, ogre)

    (question,) = asker.asked_triggers
    topples = [f.target["name"] for f in question if f.row.name == "Maul: Topple"]
    assert topples == ["Orc", "Ogre"]


def test_a_row_that_happens_by_itself_is_applied_before_the_next_attack():
    """Vex: "If you hit a creature with this weapon and deal damage to the
    creature, you have Advantage on your next attack roll against that
    creature". Of Thum's two Shortsword attacks in one operation, the
    first's Vex is on the Orc before the second is rolled, and the second
    roll uses it up; its own hit gives a new one. Vex isn't a choice, so
    only Sneak Attack ("Once per turn") is asked about, once, at the
    end."""
    thum = combatant_from_character(Thum().build())
    orc = _creature("Orc", ac=15)
    asker = ScriptedAsker()
    step = _step(thum, orc, asker=asker)
    hooks = _NothingAnswers(step)
    first = _weapon(thum, "Shortsword", (orc, 18))

    with collect_outcomes(step, hooks, ask=_SETTINGS.ask_triggers):
        _apply(step, first, thum, orc, hooks=hooks)
        assert "Vex" in orc["conditions"]
        assert asker.asked_triggers == []
        _apply(step, replace(first, action_cost=None), thum, orc, hooks=hooks)

    assert hooks.rows_used == [("Thum Schtock", "Shortsword: Vex")] * 2
    assert isinstance(step.logger, RecordingLogger)
    assert step.logger.texts.count("Orc's Vex is used up") == 1
    assert "Vex" in orc["conditions"]
    # Once per turn, so offered once for the Orc, however often it's hit.
    asked = [[f.row.name for f in question] for question in asker.asked_triggers]
    assert asked == [["Sneak Attack"]]


def test_a_row_used_through_apply_row_goes_on_its_user_and_spends_its_cost():
    """Second Wind: "As a Bonus Action, you can use it to regain Hit Points
    equal to 1d10 plus your Fighter level". Used with the Orc targeted, it
    heals Osric (Fighter 4: 5 to 14) and not the Orc. Bonus Action: "You
    can take only one Bonus Action on your turn", so a second use this turn
    isn't applied."""
    osric = combatant_from_character(Osric().build())
    osric["hp"] = 10
    orc = _creature("Orc", hp=20)
    step = _step(osric, orc)
    hooks = _NothingAnswers(step)
    second_wind = _row(osric, "Second Wind")

    def use() -> RowApplied | None:
        return apply_row(
            step,
            osric,
            orc,
            second_wind,
            None,
            (),
            last_save={},
            hooks=hooks,
            settings=_SETTINGS,
        )

    used = use()

    assert used is not None and used.targets == (osric,)
    assert 10 + 5 <= osric["hp"] <= 10 + 14
    assert orc["hp"] == 20
    healed = osric["hp"]
    assert use() is None
    assert osric["hp"] == healed
