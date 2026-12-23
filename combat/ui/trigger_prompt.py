"""The pop-up that asks the GM about what a hit triggers (Notes/active/combat-effects-plan/,
step 6.3): one per Apply, a checkbox per (target, triggered row), every one
checked to start with. Apply uses the checked ones, Edit opens the Custom
Effect dialog for each checked one with its row picked, and Skip (or Esc)
uses none. A row with damage only some targets take (Divine Smite's 1d8
more for a Fiend or an Undead) has a box for each such part, unchecked: the
GM ticks it when it's true of the target. A row that rolls (Deflect Attacks' 1d10 + 8) has a box for what was
rolled at the table; blank rolls it (plan principle 13).
TurnPanelMixin._ask_triggers shows it; tests replace that method, so no modal
event loop runs in them."""

import re

from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator

from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from combat.lasting_effects.firings import HitFiring, TriggerChoice
from combat.fight.saves import EffectOption, damage_text
from combat_effects.combat_effect import HALF_DAMAGE
from combat_effects.triggers import TriggerAim, TriggerEvent

_WIDTH = 520
# What a box for a roll made at the table takes: a total, or a sum ("7+8").
_TOTAL = r"\d+(\s*\+\s*\d+)*"


class TriggerPrompt(QDialog):
    """The question about `firings`; choice() is the answer once it's
    closed."""

    def __init__(self, parent: QWidget | None, firings: list[HitFiring]):
        super().__init__(parent)
        self.setObjectName("triggerPrompt")
        self.setWindowTitle("Use it now?")
        self.setMinimumWidth(_WIDTH)
        self._firings = list(firings)
        self._answer = ""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)
        events = {firing.row.trigger.event for firing in self._firings}
        heading = QLabel(
            "Rolling Initiative can trigger:"
            if events == {TriggerEvent.ROLLS_INITIATIVE}
            else "This hit can trigger:"
        )
        heading.setObjectName("triggerHeading")
        layout.addWidget(heading)
        self.boxes: list[QCheckBox] = []
        # A box for each firing's own roll, by its index in firings.
        self.rolls: dict[int, QLineEdit] = {}
        # For a firing aimed at other creatures, a box per creature it can go
        # on, by its index in firings.
        self.aims: dict[int, list[tuple[dict, QCheckBox]]] = {}
        # For a firing with conditional damage, a box per part, by its index
        # in firings.
        self.conditional: dict[int, list[QCheckBox]] = {}
        for index, firing in enumerate(self._firings):
            box = QCheckBox(firing.question)
            box.setObjectName("triggerBox")
            box.setChecked(True)
            option = firing.row.option
            box.setToolTip(option.tooltip if isinstance(option, EffectOption) else "")
            self.boxes.append(box)
            if firing.others:
                layout.addWidget(box)
                layout.addLayout(self._aim_boxes(index, firing))
                continue
            dice, what = _own_roll(firing)
            if not dice:
                layout.addWidget(box)
                self._add_conditional_boxes(layout, index, firing)
                continue
            line = QHBoxLayout()
            line.addWidget(box, stretch=1)
            rolled = QLineEdit()
            rolled.setObjectName("triggerRolled")
            rolled.setPlaceholderText(f"{dice}, blank rolls")
            rolled.setToolTip(
                f"What was rolled at the table for {firing.row.name} ({dice}),"
                f" {what}. Blank rolls it here."
            )
            rolled.setValidator(
                QRegularExpressionValidator(QRegularExpression(_TOTAL), rolled)
            )
            rolled.setFixedWidth(130)
            line.addWidget(rolled)
            layout.addLayout(line)
            self.rolls[index] = rolled
            self._add_conditional_boxes(layout, index, firing)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.apply_button = QPushButton("Apply")
        self.apply_button.setObjectName("triggerApply")
        self.apply_button.setDefault(True)
        self.apply_button.setToolTip(
            "Use each checked one, as picking it in the Custom Effect dialog"
            " would: it's spent and logged, and undone with the hit."
        )
        self.skip_button = QPushButton("Skip")
        self.skip_button.setObjectName("triggerSkip")
        self.skip_button.setToolTip(
            "Use none of them. The log notes it for the GM, but not a skipped"
            " Reaction. Unchecking one skips just that one."
        )
        self.edit_button = QPushButton("Edit...")
        self.edit_button.setObjectName("triggerEdit")
        self.edit_button.setToolTip(
            "Open the Custom Effect dialog for each checked one, with it picked."
        )
        for button in (self.apply_button, self.skip_button, self.edit_button):
            buttons.addWidget(button)
        layout.addLayout(buttons)
        self.apply_button.clicked.connect(lambda: self._close_with("apply"))
        self.edit_button.clicked.connect(lambda: self._close_with("edit"))
        self.skip_button.clicked.connect(self.reject)

    def _aim_boxes(self, index: int, firing: HitFiring) -> QHBoxLayout:
        """A box per creature `firing` can go on besides its target, none
        checked; for one other creature only, checking one unchecks the
        rest."""
        line = QHBoxLayout()
        line.setContentsMargins(24, 0, 0, 0)
        group = QButtonGroup(self)
        group.setExclusive(firing.row.trigger.aim is TriggerAim.ANOTHER)
        boxes = []
        for char in firing.others:
            other = QCheckBox(char["name"])
            other.setObjectName("triggerAim")
            group.addButton(other)
            line.addWidget(other)
            boxes.append((char, other))
        line.addStretch(1)
        self.aims[index] = boxes
        return line

    def _add_conditional_boxes(
        self, layout: QVBoxLayout, index: int, firing: HitFiring
    ):
        """Under firing, an unchecked box for each part of its damage only
        some targets take ("+1d8 Radiant if the target is a Fiend or an
        Undead"), for the GM to tick when it's true of firing's target."""
        option = firing.row.option
        if not isinstance(option, EffectOption):
            return
        boxes = []
        for part in option.conditional_at(option.slot_level):
            extra = QCheckBox(
                f"+{damage_text([part.roll])} if {part.when}"
                f" ({firing.target['name']})"
            )
            extra.setObjectName("triggerConditional")
            extra.setToolTip(
                f"Tick it if {part.when}: {firing.target['name']} takes"
                f" {damage_text([part.roll])} more."
            )
            row = QHBoxLayout()
            row.setContentsMargins(24, 0, 0, 0)
            row.addWidget(extra)
            layout.addLayout(row)
            boxes.append(extra)
        if boxes:
            self.conditional[index] = boxes

    def _close_with(self, answer: str):
        self._answer = answer
        self.accept()

    def choice(self) -> TriggerChoice:
        checked = tuple(
            f for f, box in zip(self._firings, self.boxes) if box.isChecked()
        )
        rolled = tuple(
            (self._firings[index], _total(box.text()))
            for index, box in self.rolls.items()
            if re.fullmatch(_TOTAL, box.text().strip())
        )
        aimed = tuple(
            (
                self._firings[index],
                tuple(char for char, box in boxes if box.isChecked()),
            )
            for index, boxes in self.aims.items()
        )
        conditional = tuple(
            (
                self._firings[index],
                tuple(n for n, box in enumerate(boxes) if box.isChecked()),
            )
            for index, boxes in self.conditional.items()
        )
        if self._answer == "apply":
            return TriggerChoice(
                apply=checked, rolled=rolled, aimed=aimed, conditional=conditional
            )
        if self._answer == "edit":
            return TriggerChoice(edit=checked)
        return TriggerChoice()


def _own_roll(firing: HitFiring) -> tuple[str, str]:
    """What a firing rolls itself, and what its box's total is: Deflect
    Attacks' reduction, Indomitable's new save. ("", "") for none."""
    reduction = firing.row.damage_reduction
    if reduction == HALF_DAMAGE:
        return "", ""  # Uncanny Dodge halves it: nothing rolled
    if reduction is not None:
        return str(reduction), "the total taken off the damage"
    bonus = firing.row.reroll_save
    if bonus is not None:
        plus = f" + {bonus}" if bonus else ""
        return (
            f"d20 + save{plus}",
            f"the new save's total, with the{plus or ' no'} bonus",
        )
    return "", ""


def _total(text: str) -> int:
    """A total typed in ("15") or a sum ("7 + 8")."""
    return sum(int(part) for part in text.split("+"))


def ask_triggers(parent: QWidget | None, firings: list[HitFiring]) -> TriggerChoice:
    """Ask about `firings` and wait for the answer."""
    prompt = TriggerPrompt(parent, firings)
    prompt.exec()
    return prompt.choice()
