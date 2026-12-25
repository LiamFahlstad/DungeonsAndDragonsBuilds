"""How the fight asks the GM something, Qt-free (Notes/active/combat-ui-refactor-plan.md,
step 5.4). When a rule needs an answer in the middle of an operation, it
asks through the Asker it was given instead of opening a dialog itself: the
combat window answers with its dialogs (combat/ui/window_asker.py), and a
test answers with a ScriptedAsker.

It asks whether to go ahead with something a combatant has run out of
(combat/fight/resources.py), and what the creatures use of what an attack,
a hit or a failed save lets them do (the trigger pop-up:
combat/fight/trigger_answers.py), and which creature a summon spell makes
(combat/fight/summons.py), and in what order turns that tied on
Initiative go (combat/fight/initiative.py)."""

from dataclasses import dataclass, field
from typing import Protocol

from combat.lasting_effects.firings import HitFiring, TriggerChoice

from .fight import InitiativeTie, unit_label
from .summoning import SummonPick


class Asker(Protocol):
    def go_ahead_anyway(self, char: dict, doing: str, missing: list[str]) -> bool:
        """Whether to go on with `doing` ("Cast Fireball") although char is
        out of each of `missing` (never empty: "Bonus Action: already used
        this turn")."""
        ...

    def answer_triggers(self, firings: list[HitFiring]) -> TriggerChoice:
        """Which of `firings` (never empty) to use now, which to open the
        Use / Cast dialog for, and what was rolled at the table for them;
        the rest are declined."""
        ...

    def pick_summon(self, picks: list[SummonPick]) -> SummonPick | None:
        """Which of `picks` a summon spell makes (asked only when there
        isn't just one); None when nothing is picked."""
        ...

    def order_ties(self, ties: list[InitiativeTie]) -> list[InitiativeTie] | None:
        """The order each of `ties` (never empty) takes its turns in: the
        same ties, each with its units in the order chosen; None when the GM
        goes back to the Initiative screen instead."""
        ...


@dataclass
class ScriptedAsker:
    """An Asker that answers from a script, for tests: each go_ahead_anyway
    takes the next of `answers` (or `default` once they run out), and every
    question asked is kept in `asked` as (char's name, doing, missing).
    answer_triggers uses each firing whose row is named in `trigger_uses`,
    with what that says was rolled for it at the table (None: rolled here),
    and declines the rest; the firings asked about are kept in
    `asked_triggers`. pick_summon picks the one whose label is
    `summon_pick` (None: nothing), and keeps each question's labels in
    `asked_summons`. order_ties puts each tie's units named (unit_label)
    in `tie_order` first, in that order, and the rest after in the order
    asked, or goes back with `ties_go_back`; each tie asked about is kept
    in `asked_ties`, one list per question, as (total, its units' labels)."""

    answers: list[bool] = field(default_factory=list)
    default: bool = False
    asked: list[tuple[str, str, list[str]]] = field(default_factory=list)
    trigger_uses: dict[str, int | None] = field(default_factory=dict)
    asked_triggers: list[list[HitFiring]] = field(default_factory=list)
    summon_pick: str | None = None
    asked_summons: list[list[str]] = field(default_factory=list)
    tie_order: list[str] = field(default_factory=list)
    ties_go_back: bool = False
    asked_ties: list[list[tuple[int, list[str]]]] = field(default_factory=list)

    def go_ahead_anyway(self, char: dict, doing: str, missing: list[str]) -> bool:
        self.asked.append((char["name"], doing, list(missing)))
        return self.answers.pop(0) if self.answers else self.default

    def answer_triggers(self, firings: list[HitFiring]) -> TriggerChoice:
        self.asked_triggers.append(list(firings))
        used = [f for f in firings if f.row.name in self.trigger_uses]
        rolled = [(f, self.trigger_uses[f.row.name]) for f in used]
        return TriggerChoice(
            apply=tuple(used),
            rolled=tuple((f, total) for f, total in rolled if total is not None),
        )

    def pick_summon(self, picks: list[SummonPick]) -> SummonPick | None:
        self.asked_summons.append([pick.label for pick in picks])
        for pick in picks:
            if pick.label == self.summon_pick:
                return pick
        return None

    def order_ties(self, ties: list[InitiativeTie]) -> list[InitiativeTie] | None:
        asked = [(tie.total, [unit_label(u) for u in tie.units]) for tie in ties]
        self.asked_ties.append(asked)
        if self.ties_go_back:
            return None
        return [InitiativeTie(tie.total, self._ordered(tie.units)) for tie in ties]

    def _ordered(self, units: list[list[dict]]) -> list[list[dict]]:
        """`units` named in tie_order first, in its order, then the rest."""
        rank = {name: i for i, name in enumerate(self.tie_order)}
        last = len(self.tie_order)
        return sorted(units, key=lambda unit: rank.get(unit_label(unit), last))
