"""Applying a Use / Cast effect without the combat window
(combat/fight/apply.py's apply_effect): what it costs, the attack roll or
saving throw on each target, the damage and the condition, logged through
a RecordingLogger and asked through a ScriptedAsker, with test hooks in
which nothing in the fight answers anything, or the creature hit answers
the hit: the contract a caller with no window relies on.

Expected values are the 2024 rules: the Rules Glossary's Attack Roll,
Critical Hit, Saving Throw, Resistance, Concentration and Legendary
Resistance (SourceTexts/RulesGlossary/), the Action economy's one Action a
turn, and Shield's and Deflect Attacks' answers to a hit."""

from dataclasses import dataclass, field

import pytest

from combat.fight.apply import apply_effect
from combat.fight.apply_hooks import HitAnswer
from combat.fight.asker import ScriptedAsker
from combat.fight.attack_rolls import AttackRoll
from combat.fight.damage import DamageSettings
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.saves import CustomEffect
from combat.fight.step import StatusLine, Step
from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import AttackOutcome, FailedSaveOutcome, Outcome
from combat.turns import ActionCost, Phase
from engine.creatures.combatants import DamageTypeEntry
from rules.abilities import Ability
from rules.damage import DamageType


@dataclass
class _NothingAnswers:
    """ApplyHooks for a fight where no creature has anything to answer
    with: damage is dealt as it comes, and what the attacks come to is kept
    in `outcomes`."""

    step: Step
    outcomes: list[Outcome] = field(default_factory=list)

    def summon_from_spell(self, caster: dict, spell_name: str, slot_level: int):
        raise AssertionError("no summon spell is cast here")

    def before_attack_roll(self, attacker: dict | None, target: dict):
        pass

    def before_hit(self, outcome: AttackOutcome) -> HitAnswer:
        return HitAnswer(hits=True)

    def after_attack(self, outcome: Outcome):
        self.outcomes.append(outcome)

    def reroll_failed_save(
        self, failed: FailedSaveOutcome, effect: CustomEffect
    ) -> bool:
        return False

    def use_trigger(self, firing: HitFiring, notes: list[str]) -> bool:
        raise AssertionError("no creature here has a triggered row")

    def answer_firings(
        self, asks: list[HitFiring], notes: list[str]
    ) -> list[tuple[HitFiring, int | None]]:
        raise AssertionError("no creature here has a triggered row")


@dataclass
class _HitAnswered(_NothingAnswers):
    """ApplyHooks where the creature hit answers each hit with `answer`
    (Shield turning it into a miss, Deflect Attacks taking some off)."""

    answer: HitAnswer = HitAnswer(hits=True)

    def before_hit(self, outcome: AttackOutcome) -> HitAnswer:
        return self.answer


# The combat window's default Settings: what damage asks and rolls.
_SETTINGS = DamageSettings(
    ask_triggers=True,
    ask_concentration_saves=True,
    monsters_roll_concentration=False,
    monsters_roll_turn_dice=True,
)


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
):
    """effect used by source (who pays for it) on targets."""
    return apply_effect(
        step,
        effect,
        list(targets),
        source=source,
        caster=source,
        saved_targets=saved_targets or [],
        hooks=hooks or _NothingAnswers(step),
        settings=_SETTINGS,
    )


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
    """What the attacks came to, as hooks.after_attack was told, without
    what the damage set off (DamageOutcome)."""
    return [o for o in hooks.outcomes if isinstance(o, AttackOutcome)]


def test_a_hit_answered_with_a_miss_deals_no_damage():
    """Shield's +5 AC counts "against the triggering attack", so a hit can
    become a miss, and a miss deals no damage: what the attack comes to is
    a miss with 0 damage."""
    fighter, wizard = _creature("Fighter"), _creature("Wizard", ac=12)
    step = _step(fighter, wizard)
    hooks = _HitAnswered(step, answer=HitAnswer(hits=False))

    applied = _apply(
        step, _slash(wizard, AttackRoll(total=14)), fighter, wizard, hooks=hooks
    )

    assert applied is not None and applied.rolls == (False,)
    assert wizard["hp"] == 40
    assert [(type(o), o.hit, o.damage_dealt) for o in _attacks(hooks)] == [
        (AttackOutcome, False, 0)
    ]
    assert hooks.outcomes == _attacks(hooks)  # nothing else came of it


def test_a_hit_answered_with_a_reduction_takes_it_off_the_damage():
    """Deflect Attacks reduces "the attack's total damage against you": 3
    off a 7 Slashing hit leaves 4."""
    fighter, monk = _creature("Fighter"), _creature("Monk", ac=15)
    step = _step(fighter, monk)
    hooks = _HitAnswered(step, answer=HitAnswer(hits=True, reduction=3))

    applied = _apply(
        step, _slash(monk, AttackRoll(total=20)), fighter, monk, hooks=hooks
    )

    assert applied is not None and applied.rolls == (True,)
    assert monk["hp"] == 40 - 4


def test_each_attack_is_answered_once_with_the_damage_it_dealt():
    """One attack roll per target, each answered once (after_attack) with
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
