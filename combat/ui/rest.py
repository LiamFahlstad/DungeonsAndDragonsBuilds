"""Long rests and the short-rest healing window.

A long rest is one line in the party's player log (combat/logs/player_log.py): the
party's state is replayed only from what came after the last one, onto
character sheets that are always built at full HP, full spell slots and zero
feature uses spent, so the party is fully rested on the next run. Nothing
before it is deleted; the statistics still count it.

A short rest reuses CombatAppQt to reconstruct the party's current state
without ever calling `.run()`, and opens a small standalone window — not the
main combat window — to manually heal each player and regain any
short-rest-cadence feature uses (e.g. Channel Divinity) and Pact Magic slots.
Those events are recorded on the short rest's own line in the player log (a
short rest has no log of its own).
"""

import sys

from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

import combat.encounters.party_allies as PartyAllies
import combat.logs.player_log as PlayerLog
from combat.encounters.campaign import Campaign
from combat.logged_actions import Action
from combat.lasting_effects.stats_in_use import hit_point_maximum
from combat.fight.rebuild import note_start
from combat.fight.rests import (
    SHORT_REST_CADENCES,
    heal_with_hit_dice,
    regain_feature_uses,
    regain_pact_slots,
)
from rules.conditions import Condition
from engine.features.feature import RegainedOn
from utils.qt_messages import install_qt_message_handler

from .app import CombatAppQt
from .styles import QSS


def _build_party_state(player_log_path: str, campaign: Campaign) -> CombatAppQt:
    """Headlessly replay player_log_path onto a fresh CombatAppQt instance
    (no window, no event loop — .run() is never called)."""
    return CombatAppQt(
        combatants=[],
        character_sheets=campaign.players(),
        combat_log_dir=campaign.combat_log_dir,
        player_log_path=player_log_path,
        scenario_name=None,
        party_allies=campaign.party_allies,
    )


def _restore_feature_uses(
    app: CombatAppQt, char: dict, cadences: set[RegainedOn], rest: RegainedOn
):
    """char regains its feature uses of a rest of `cadences`
    (regain_feature_uses), one logged event each."""
    for name in regain_feature_uses(char, cadences, rest):
        app._log_event(
            f"{char['name']} regains a use of {name} ({rest.label})",
            character=char["name"],
            action=Action.REGAIN_FEATURE_CHARGE,
            value=name,
        )


def apply_long_rest(player_log_path: str):
    """Record a long rest in the player log: from the next run on, the party
    is fully rested (see the module docstring). Never opens a window."""
    PlayerLog.append_long_rest(player_log_path)


def run_short_rest(player_log_path: str, campaign: Campaign):
    """Open the short-rest window on its own (not the main combat window),
    for `--rest short`. Heals and regains are recorded on the short rest's
    line in the player log, once anything is applied."""
    install_qt_message_handler()
    app = _build_party_state(player_log_path, campaign)
    qapp = QApplication.instance()
    if qapp is None:
        qapp = QApplication(sys.argv)
    assert isinstance(qapp, QApplication)
    qapp.setStyleSheet(QSS)
    app._record_short_rest(lambda: short_rest_dialog(app).exec())


def _restore_pact_slots(app: CombatAppQt, char: dict, note: str):
    """Give back every Pact Magic slot char has spent, one logged event each."""
    for level in regain_pact_slots(char):
        app._log_event(
            f"{char['name']} regains a Level {level} Pact Magic slot ({note})",
            character=char["name"],
            action=Action.ADD_PACT_SLOT,
            value=level,
        )


def short_rest_dialog(app: CombatAppQt, parent: QWidget | None = None) -> QDialog:
    """A short rest for the tracked party in `app` (inside
    app._record_short_rest, which records what it logs): every
    short-rest-cadence feature use and Pact Magic slot comes back right
    away, and the
    window built here lets each player be healed a manually-entered amount
    (Hit Dice spent), and so can each of the party's allies
    (combat/encounters/party_allies.py). Returned unopened; the caller exec()s it."""
    players = [c for c in app.characters if c.get("_is_player")]
    for char in players:
        _restore_feature_uses(app, char, SHORT_REST_CADENCES, RegainedOn.SHORT_REST)
        _restore_pact_slots(app, char, note="short rest")
    players += app._party_allies_to_rest()

    dlg = QDialog(parent)
    title = app.player_log_file.name if app.player_log_file else "party"
    dlg.setWindowTitle(f"Short Rest — {title}")
    dlg.setMinimumSize(420, 120 + 40 * len(players))

    outer = QVBoxLayout(dlg)
    outer.setContentsMargins(14, 14, 14, 14)
    outer.setSpacing(10)

    info_lbl = QLabel(
        "Enter a heal amount for each player who spends Hit Dice, then Apply."
    )
    info_lbl.setObjectName("secondary")
    info_lbl.setWordWrap(True)
    outer.addWidget(info_lbl)

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    outer.addWidget(scroll, stretch=1)

    grid_widget = QWidget()
    grid = QGridLayout(grid_widget)
    grid.setSpacing(8)
    scroll.setWidget(grid_widget)

    heal_inputs: dict[str, QLineEdit] = {}
    hp_labels: dict[str, QLabel] = {}
    for row, char in enumerate(players):
        name_lbl = QLabel(char["name"])
        hp_lbl = QLabel(f"{char['hp']}/{hit_point_maximum(char)} HP")
        hp_lbl.setObjectName("secondary")
        heal_input = QLineEdit()
        heal_input.setPlaceholderText("Heal amount…")
        grid.addWidget(name_lbl, row, 0)
        grid.addWidget(hp_lbl, row, 1)
        grid.addWidget(heal_input, row, 2)
        heal_inputs[char["name"]] = heal_input
        hp_labels[char["name"]] = hp_lbl

    def do_apply():
        for char in players:
            text = heal_inputs[char["name"]].text().strip()
            if not text:
                continue
            try:
                heal = int(text)
            except ValueError:
                continue
            if heal <= 0:
                continue
            regained = heal_with_hit_dice(char, heal)
            if regained is None:
                continue  # dead: no Hit Points until revived
            actual_heal = regained.amount
            heal_value = {
                "heal": actual_heal,
                "source_name": None,
                "target_name": char["name"],
            }
            app._log_event(
                f"{char['name']} heals {actual_heal} HP (short rest)",
                character=char["name"],
                action=Action.HEAL,
                value=heal_value,
            )
            if regained.came_to:
                app._remove_condition_from(char, Condition.UNCONSCIOUS.value)
            app._apply_bloodied_condition(char)
            # An ally of an encounter not started yet starts its fight here
            # (its log keeps no state until then; the rest is the player
            # log's): reopening the fight starts it here too.
            note_start(char, PartyAllies.CARRIED_KEYS)
            hp_labels[char["name"]].setText(
                f"{char['hp']}/{hit_point_maximum(char)} HP"
            )
            heal_inputs[char["name"]].clear()

    btn_row = QHBoxLayout()
    apply_btn = QPushButton("Apply Short Rest")
    apply_btn.clicked.connect(do_apply)
    close_btn = QPushButton("Close")
    close_btn.clicked.connect(dlg.accept)
    btn_row.addWidget(apply_btn)
    btn_row.addWidget(close_btn)
    outer.addLayout(btn_row)
    return dlg
