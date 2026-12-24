"""One of the GM's operations on the fight, Qt-free (Notes/active/combat-ui-refactor-plan.md,
section 2 and R34): what it's given (the fight, how to log and how to ask
the GM) and what it hands back for the window to show (a StepResult).

The rules change the fight and log as they go. What only the window can do
(redraw a card, set the status line, save the fight state, bring the turn
column and the players' screen up to date) they put in the StepResult
instead, and the window does it once, when the operation is over
(combat/ui/steps.py's run_step)."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from combat.arena.lasting import AreaName, AreaPrompt
from combat.turns import ActionCost
from combat.lasting_effects.firings import Firing, HitFiring, OpportunityAttack
from combat.lasting_effects.outcomes import Outcome
from combat_effects.area import AreaTiming

from .asker import Asker
from .fight import Fight
from .logger import Logger


@dataclass(frozen=True)
class AreaEntered:
    """`who` is in kept area `area` now that wasn't: walked in (ENTERS), or
    the area came onto it (MOVED_ONTO). The window offers the area's button
    for it, when the area's rules act then."""

    who: str
    area: AreaName
    when: AreaTiming


@dataclass(frozen=True)
class StatusLine:
    """A line the status line says in place of what it said."""

    text: str


@dataclass(frozen=True)
class StatusNotes:
    """Notes added to the end of the status line as it stands when they
    come (what a hit's triggers spent or couldn't use, after the hit's own
    line), rather than a line of their own in its place."""

    notes: tuple[str, ...]


@dataclass
class StepResult:
    """What an operation leaves for the window to show."""

    # Whose cards to redraw, each once (kept by identity: two combatants'
    # dicts can be equal).
    changed: list[dict] = field(default_factory=list)
    # What the status line says, in order: a line in place of what it said
    # (StatusLine), or notes added to it (StatusNotes). A line logged after
    # one clears it, as the window's _log_event clears the status line.
    status: list[StatusLine | StatusNotes] = field(default_factory=list)
    # Whether to save the fight state now: something changed after the
    # last line logged saved it (what the players have seen of a creature).
    save: bool = False
    # Whether to save it only if the fight has begun to be logged
    # (_save_fight_state): a log that's still as prepared stays so.
    save_begun: bool = False
    # Whether to bring the turn column, the map and the players' screen up
    # to date (leaving a Wild Shape form changes the turn column's buttons).
    views: bool = False
    # The actions spent, (who, which): a
    # spent Reaction takes away its Opportunity Attack buttons, and the
    # selected card shows what's left.
    spent: list[tuple[dict, ActionCost]] = field(default_factory=list)
    # Who left the fight (a summon vanishing at 0 Hit Points): the window
    # takes them off the initiative screen, the selection and the targets.
    removed: list[dict] = field(default_factory=list)
    # Who of `removed` left on a turn that was theirs alone: they are still
    # in the fight, so the window passes their turn as Next passes it, then
    # takes them out of it (Fight.remove).
    leaving_on_own_turn: list[dict] = field(default_factory=list)
    # Who joined before the fight with an initiative of their own to roll
    # (a summon): the window gives each a row of its own on the initiative
    # screen.
    initiative_rows: list[dict] = field(default_factory=list)
    # Whether to rebuild every card (one left the grid) and bring the turn
    # highlight, tracker and turn buttons up to date.
    all_cards: bool = False
    turn: bool = False
    # The turn-column buttons a move came to, in order: an Opportunity
    # Attack (or Reactive Strike) its walk allows, and whoever entered a
    # kept area. The window adds them to its hit prompts.
    # A trigger the GM is offered later instead of asked now (the setting
    # ask_triggers off: Stone's Endurance, Relentless Endurance) is one too.
    prompts: list[OpportunityAttack | AreaEntered | HitFiring] = field(
        default_factory=list
    )
    # What passing the turn noted for the turn column, in order: a save
    # rolled as a turn ended, or a reminder to roll it at the table. The
    # window shows them with the next turn's reminders.
    turn_notes: list[str] = field(default_factory=list)
    # The turn-column buttons passing the turn came to, in order: a badge's
    # trigger as a turn starts or ends that the GM answers (turn_triggers.py),
    # then a kept area acting on who starts or ends its turn in it
    # (area_reminders.py).
    turn_prompts: list[Firing | AreaPrompt] = field(default_factory=list)
    # How the last effect applied went, for the turn column's result line
    # (apply.py's applied_summary); None leaves the line as it is.
    summary: str | None = None

    def change(self, char: dict):
        """char's card needs redrawing."""
        if not any(c is char for c in self.changed):
            self.changed.append(char)

    def say(self, text: str):
        self.status.append(StatusLine(text))

    def add_to_status(self, notes: list[str]):
        """Add `notes`, if there are any, to the end of the status line as
        it stands then."""
        if notes:
            self.status.append(StatusNotes(tuple(notes)))


def status_with(said: str, notes: list[str] | tuple[str, ...]) -> str:
    """The status line `said` with `notes` added to its end."""
    return "; ".join(part for part in (said, *notes) if part)


def said_line(status: list[StatusLine | StatusNotes]) -> str:
    """What the status line says once each of `status` is shown in turn,
    from a blank line: a StatusLine in place of it, StatusNotes added to
    it."""
    line = ""
    for entry in status:
        if isinstance(entry, StatusNotes):
            line = status_with(line, entry.notes)
        else:
            line = entry.text
    return line


# A triggered row as one collection counts it applied: (id of its owner, id
# of its target, its row's name).
FiringKey = tuple[int, int, str]


@dataclass
class OutcomeCollector:
    """The outcomes an operation is collecting, to ask about what they
    trigger once, at its end (outcome_triggers.py's collect_outcomes), and
    the rows that happen by themselves (AUTO) applied already as each
    outcome came. `outcomes` is None while nothing is collecting."""

    outcomes: tuple[Outcome, ...] | None = None
    auto_fired: frozenset[FiringKey] = frozenset()


@dataclass
class Step:
    """What an operation is given: the fight, the window's (or a test's)
    Logger and Asker, and the StepResult it fills in. A Step is a Logger
    itself, so what's logged through it clears the status said before.
    `shows`: who shows a StepResult partway through, and returns what the
    status line says then (the combat window, before it asks the GM
    something); None when nobody does. `collector`: the outcomes being
    collected; a caller that runs one operation as several Steps (the
    combat window: one for each of its methods) gives them all the same."""

    fight: Fight
    logger: Logger
    asker: Asker
    result: StepResult = field(default_factory=StepResult)
    shows: Callable[[StepResult], str] | None = None
    collector: OutcomeCollector = field(default_factory=OutcomeCollector)

    def say_now(self, text: str):
        """The status line says `text`, shown now: what's logged after it in
        the same operation clears it, as it would the window's line."""
        self.result.say(text)
        self.show_so_far()

    def show_so_far(self) -> str:
        """Hand what the operation has left to show so far to `shows`, and
        return what the status line says then: before the GM is asked
        something, and for a rule that puts the line back after what it
        logs cleared it (a hit's line, once its triggers are answered).
        With nobody showing it, it's kept for the end, and the line is what
        this operation has said since it last logged (said_line)."""
        if self.shows is None:
            return said_line(self.result.status)
        return self.shows(self.take_result())

    def take_result(self) -> StepResult:
        """What the operation has left to show so far, handed over, and a
        new StepResult begun for the rest: for a caller that shows it
        partway (the combat window, before one of its own pop-ups)."""
        taken, self.result = self.result, StepResult()
        return taken

    def log(
        self,
        text: str,
        *,
        note_turn: bool = True,
        character: str | None = None,
        action: str | None = None,
        value: Any = None,
        public: bool = True,
    ) -> bool:
        self.result.status.clear()
        return self.logger.log(
            text,
            note_turn=note_turn,
            character=character,
            action=action,
            value=value,
            public=public,
        )
