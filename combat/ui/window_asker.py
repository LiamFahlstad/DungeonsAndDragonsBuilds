"""The combat window's Asker (combat/fight/asker.py): it asks the GM with a
dialog over the window, or a menu at the mouse. No is a yes-or-no
question's default, and a No says on the status line why nothing was
done."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from combat.fight.fight import InitiativeTie, unit_label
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

    def order_ties(self, ties: list[InitiativeTie]) -> list[InitiativeTie] | None:
        """A dialog with a list per tie whose rows the GM drags into order;
        None when they go back to the Initiative screen."""
        dlg = QDialog(self._app._window)
        dlg.setWindowTitle("Resolve Initiative Ties")
        dlg.setMinimumWidth(360)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        info = QLabel(
            "Some combatants tied on initiative.\nDrag rows to set the turn order within each tied group."
        )
        info.setWordWrap(True)
        info.setObjectName("muted")
        layout.addWidget(info)

        list_widgets: list[tuple[int, QListWidget]] = []

        for tie in ties:
            grp_label = QLabel(f"Initiative {tie.total}")
            grp_label.setObjectName("goldHeading")
            layout.addWidget(grp_label)

            lw = QListWidget()
            lw.setDragDropMode(QListWidget.DragDropMode.InternalMove)
            lw.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
            lw.setFixedHeight(len(tie.units) * 32 + 4)
            lw.setObjectName("tieList")
            for unit in tie.units:
                item = QListWidgetItem(unit_label(unit))
                item.setData(Qt.ItemDataRole.UserRole, unit)
                lw.addItem(item)

            layout.addWidget(lw)
            list_widgets.append((tie.total, lw))

        btn_row = QHBoxLayout()
        back_btn = QPushButton("Go Back")
        ok_btn = QPushButton("Start Combat")
        back_btn.clicked.connect(dlg.reject)
        ok_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(back_btn)
        btn_row.addWidget(ok_btn)
        layout.addLayout(btn_row)

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return None

        ordered: list[InitiativeTie] = []
        for total, lw in list_widgets:
            units = []
            for i in range(lw.count()):
                item = lw.item(i)
                assert item is not None, i
                units.append(item.data(Qt.ItemDataRole.UserRole))
            ordered.append(InitiativeTie(total, units))
        return ordered
