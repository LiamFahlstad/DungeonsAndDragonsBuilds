"""What a described picker row says to the GM about its CombatEffect beyond
its numbers: the fields the dialog doesn't fill in by itself (what answers
a hit, a failed save or a drop to 0), who it goes on and works on, and what
it gives back (described.described_option). Qt-free.
"""

from combat_effects.combat_effect import CombatEffect, CombatRegain
from combat_effects.triggers import TriggerEvent


def plus(bonus: int) -> str:
    """ " with +3", or "" for no bonus."""
    return f" with +{bonus}" if bonus else ""


def regain_text(regain: CombatRegain) -> str:
    """What a CombatRegain gives back, in words: "every expended use of
    Monk's Focus", "uses of Bardic Inspiration until 2 are left"."""
    if regain.count is not None:
        uses = "a use" if regain.count == 1 else f"{regain.count} uses"
        return f"{uses} of {regain.feature}"
    if regain.up_to is None:
        return f"every expended use of {regain.feature}"
    if regain.up_to == 1:
        return f"a use of {regain.feature} if none is left"
    return f"uses of {regain.feature} until {regain.up_to} are left"


def effect_notes(effect: CombatEffect) -> list[str]:
    """The row's notes from `effect`: what it answers, if anything (only
    one of damage_reduction, reroll_save and drops_to can be set, each with
    its own trigger), the conditions its user must have, who it goes on, its
    own notes, who it works on and how a target's save goes
    (CombatEffect.gates), and what it gives back."""
    notes: list[str] = []
    if effect.needs_conditions:
        notes.append(
            f"Only while its user has {' and '.join(effect.needs_conditions)}."
        )
    if effect.drops_to:
        points = "Hit Point" if effect.drops_to == 1 else "Hit Points"
        notes.append(
            f"Its user drops to {effect.drops_to} {points} instead of 0, asked as"
            " damage would drop them to 0; picked here for one at 0 Hit Points"
            f" (asked too late), they regain up to {effect.drops_to}."
        )
    if effect.reroll_save is not None:
        notes.append(
            f"It rerolls the failed save it answers{plus(effect.reroll_save)},"
            " asked as a save rolled here fails; picked here, it does nothing."
        )
    if effect.damage_reduction is not None and effect.trigger is not None:
        hit = effect.trigger.event is TriggerEvent.HIT_BY
        what, when = (
            ("the hit", "that hit lands") if hit else ("the damage", "it's dealt")
        )
        notes.append(
            f"It takes {effect.damage_reduction} off the damage of {what} it"
            f" answers, asked as {when}; picked here, it takes nothing off."
        )
    if effect.targets_self:
        notes.append("It goes on its user, whoever is targeted.")
    notes += effect.notes
    if effect.gates is not None:
        notes += effect.gates.notes
    for regain in effect.regains:
        notes.append(f"Its user regains {regain_text(regain)}.")
    return notes
