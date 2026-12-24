"""The combat window's Asker (combat/fight/asker.py): it asks the GM with a
dialog over the window, or a menu at the mouse. No is a yes-or-no
question's default, and a No says on the status line why nothing was
done."""

from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QMenu, QMessageBox

from combat.fight.summoning import SummonPick
from combat.lasting_effects.firings import HitFiring, TriggerChoice

from .state import CombatWindowState


class WindowAsker:
    def __init__(self, app: CombatWindowState):
        self._app = app

    def go_ahead_anyway(self, char: dict, doing: str, missing: list[str]) -> bool:
        """A warning listing what char is out of, asking whether to go on
        with `doing` anyway."""
        listed = "\n".join(f"•  {lack}" for lack in missing)
        answer = QMessageBox.question(
            self._app._window,
            "Out of resources",
            f"{char['name']} is out of:\n\n{listed}\n\n{doing} anyway?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            return True
        self._app._show_status(f"Nothing done: {char['name']} is out of resources.")
        return False

    def answer_triggers(self, firings: list[HitFiring]) -> TriggerChoice:
        """The trigger pop-up (trigger_prompt.py), through the window's
        _ask_triggers, which tests replace so no modal event loop runs."""
        return self._app._ask_triggers(firings)

    def pick_summon(self, picks: list[SummonPick]) -> SummonPick | None:
        """A menu of `picks` at the mouse, styled by the application's style
        sheet (CombatAppQt.run)."""
        menu = QMenu(self._app._window)
        actions = [menu.addAction(pick.label) for pick in picks]
        picked = menu.exec(QCursor.pos())
        for action, pick in zip(actions, picks):
            if action is picked:
                return pick
        return None
