"""What a Use / Cast effect costs its caster, spent, Qt-free: its pick's use
(a spell cast, a feature's use), its slot, its action and the
Concentration it starts, once the GM has said to go ahead with what the
caster is out of (through the Step's Asker). Each is a function of the
operation's Step (combat/fight/step.py)."""

from combat.turns import Phase

from .cascade import spend_action, start_concentration
from .picker.costs import PactSlot
from .resources import effect_lacks, go_ahead_anyway, use_pick
from .saves import CustomEffect, OptionKind
from .spells import use_slot
from .step import Step
from .wild_shape import can_cast_or_say


def pay_for_effect(
    step: Step, caster: dict, effect: CustomEffect, label: str
) -> bool | None:
    """What `effect` (called `label`) costs caster, spent. Returns whether
    the pick's use was logged, or None when it isn't used after all (caster
    can't cast, or the GM said no)."""
    pick = effect.pick
    # Not a row of a spell cast earlier (Armor of Agathys' Cold damage).
    casts_a_spell = (
        pick is not None and pick.kind == OptionKind.SPELL and pick.counts_uses
    )
    if (
        pick is not None
        and casts_a_spell
        and not can_cast_or_say(step, caster, pick.spell_name or pick.name)
    ):
        return None
    lacks = effect_lacks(step.fight.phase, caster, effect)
    if not go_ahead_anyway(step.asker, caster, f"Use {label}", lacks):
        return None
    logged_use = False
    if pick is not None:
        used = use_pick(step, caster, effect)
        if used is None:
            return None
        logged_use = used
    if effect.slot_level is not None and spend_slot_or_say(
        step, caster, effect.slot_level
    ):
        step.result.change(caster)
        if casts_a_spell and step.fight.phase == Phase.COMBAT:
            caster["slot_spent_this_turn"] = True
    if effect.action_cost is not None:
        spend_action(step, caster, effect.action_cost)
    if effect.concentration:
        start_concentration(step, caster, label)
    return logged_use


def spend_slot_or_say(step: Step, char: dict, level: int) -> bool:
    """Spend one of char's slots of `level` (spells.py's use_slot): a Pact
    Magic slot for a PactSlot, else a spell slot, or a Pact Magic slot when
    no spell slot of that level is left. False, saying why, when there's
    none left."""
    asked_for_pact = isinstance(level, PactSlot)
    level = int(level)
    if use_slot(step, char, level, asked_for_pact) is None:
        kind = "Pact Magic slots" if asked_for_pact else "slots"
        step.result.say(
            f"Nothing spent: {char['name']} has no level {level} {kind} left."
        )
        return False
    return True
