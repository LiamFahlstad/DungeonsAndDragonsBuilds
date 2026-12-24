"""A target's saving throw against a Use / Cast effect, Qt-free: rolled
(or typed in at the table) and logged, rerolled with what the target has
for a failed save (Indomitable), or turned into a success by a Legendary
Resistance; and what the save leaves of the effect's damage, with
Evasion. Each is a function of the operation's Step (combat/fight/step.py)."""

from dataclasses import dataclass

from combat.lasting_effects.outcomes import FailedSaveOutcome

from .apply_hooks import ApplyHooks
from .monster_actions import legendary_resistances_left
from .resources import go_ahead_anyway, legendary_resistance_lack
from .saves import CustomEffect, evades, ignores_cover, roll_effect_save
from .step import Step
from .trigger_answers import reroll_failed_save


def save_against_effect(
    step: Step,
    target: dict,
    effect: CustomEffect,
    source: dict | None,
    hooks: ApplyHooks,
    *,
    ask: bool,
) -> bool:
    """Target's save against the effect, logged. A failure rolled here is
    rerolled first if target has a row for it (trigger_answers.py's
    reroll_failed_save; with `ask` off, the setting ask_triggers, it's a
    turn-column button instead),
    and a Legendary Resistance turns it into a success, if the dialog said
    to use one. The map's cover counts in a Dexterity save: from source, or
    from the area's point of origin (effect.cover_origin)."""
    assert effect.ability is not None  # the caller checks
    name = target["name"]
    no_partial_cover = ignores_cover(effect.pick)
    covered = step.fight.covered(source, target, effect.cover_origin, no_partial_cover)
    typed = effect.typed_totals.get(id(target))
    result = roll_effect_save(covered, effect, typed, source)
    ability = effect.ability.value
    against = f" against {effect.name}" if effect.name else ""
    rolled = "" if result.total is None else f", rolled {result.total}"
    note = f", {result.note}" if result.note else ""
    verb = "makes" if result.success else "skips" if result.skipped else "fails"
    step.log(
        f"{name} {verb} a DC {effect.dc} {ability} save{against}{rolled}{note}",
        character=name,
        value={"condition": effect.condition},
    )
    if result.success or result.skipped:
        return result.success
    if result.total is not None and id(target) not in effect.typed_totals:
        # What target answers a failed save rolled here with (Indomitable);
        # one rolled at the table is rerolled there.
        failed = FailedSaveOutcome(
            target, effect.ability, effect.dc, result.total, effect.name
        )
        if reroll_failed_save(step, failed, effect, hooks, ask=ask):
            return True
    if effect.use_legendary_resistance and legendary_resistances_left(target) > 0:
        use_legendary_resistance(step, target)
        return True
    return False


def use_legendary_resistance(step: Step, char: dict, *, ask: bool = False):
    """Spend one of char's Legendary Resistances, logged. With none left,
    it's used only if `ask` (the turn column's button) and the GM says yes."""
    left = legendary_resistances_left(char)
    if left <= 0 and not (
        ask
        and go_ahead_anyway(
            step.asker,
            char,
            "Use Legendary Resistance",
            [legendary_resistance_lack(char)],
        )
    ):
        return
    left = max(left - 1, 0)
    char["legendary_resistances_left"] = left
    step.log(
        f"{char['name']} uses Legendary Resistance ({left} left)",
        character=char["name"],
    )
    step.result.change(char)
    step.result.views = True


@dataclass(frozen=True)
class DamageAfterSave:
    """What a target's save does to an effect's damage: none of it
    (`avoided`), or half of it (`halved`)."""

    avoided: bool
    halved: bool


def save_damage(
    step: Step, target: dict, effect: CustomEffect, saved: bool, has_damage: bool
) -> DamageAfterSave:
    """What effect's damage does to target after its save (`saved`): none
    on a success with half_on_save off, else half on a success; with
    Evasion (saves.evades), none on a success and half on a failure, which
    the log says."""
    avoided = effect.ability is not None and saved and not effect.half_on_save
    if not (has_damage and evades(target, effect)):
        return DamageAfterSave(avoided, saved)
    said = "no" if saved else "half"
    step.log(f"{target['name']}'s Evasion: {said} damage", character=target["name"])
    return DamageAfterSave(saved, True)
