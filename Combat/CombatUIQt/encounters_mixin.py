"""Encounter mixin for CombatAppQt: play the campaign's encounters from their
logs (Combat/Logs/encounter_log.py), at launch (--scenario) or from the Load
Encounter dialog, setting up an empty log from its config when it's opened,
continuing a fight in progress or restarting it; end one; and the party
between encounters, where what the party does (spells, heals, damage, ...)
is logged without turns to the between-encounters log (Combat/Logs/player_log.py)."""

import logging
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import Combat.Encounters.party_allies as PartyAllies
import Combat.Logs.player_log as PlayerLog
from Combat.Definitions import Phase
from Combat.Encounters.config import UnknownPlayer
from Combat.Logs.encounter_log import (
    ENDED_KEY,
    is_prepared,
    prepare_log,
    prepared_log,
    read_log_status,
    restart_log,
    scenario_log_path,
)
from Combat.Logs.files import BrokenLogError, read_json
from Combat.Fight.new_combatant import combatant_from_stat_block
from Combat.Encounters.scenario import CombatScenario
from Combat.Effects.sides import is_party_ally
from Combat.Effects.stats_in_use import hit_point_maximum
from Combat.Fight.log import join_fight, take_combatants_from
from Combat.Fight.rebuild import Definitions
from Core.Wording import title_from_id

from .state import CombatWindowState

_LOG = logging.getLogger(__name__)

CONTINUE = "continue"
RESTART = "restart"


class EncountersMixin(CombatWindowState):
    """Mixin for loading, continuing, restarting and ending encounters."""

    def _scenario(self, name: str | None) -> CombatScenario | None:
        return next((s for s in self._scenarios if s.name == name), None)

    def _scenario_title(self, name: str) -> str:
        scenario = self._scenario(name)
        return scenario.display_title if scenario else title_from_id(name)

    def _ask_continue_or_restart(self, path: Path, title: str) -> str | None:
        """CONTINUE or RESTART for the encounter log at `path`, asking the GM
        only when it holds a fight in progress (or one that was ended); None
        if they cancelled. A prepared log nothing happened in just opens."""
        status = read_log_status(path)
        if status is None:
            return CONTINUE
        box = QMessageBox(self._window)
        box.setIcon(QMessageBox.Icon.Question)
        if status.ended:
            box.setWindowTitle("Encounter Ended")
            box.setText(f"{title} was ended. Continuing it reopens the fight.")
        else:
            box.setWindowTitle("Encounter in Progress")
            box.setText(f"{title} has a fight in progress.")
        box.setInformativeText(
            status.describe()
            + "\n\nRestarting undoes the whole fight: the monsters come back "
            "fresh and the party is as they were before it. The old log is "
            "kept as a backup next to it."
        )
        continue_btn = box.addButton(
            "Continue Encounter", QMessageBox.ButtonRole.AcceptRole
        )
        restart_btn = box.addButton(
            "Restart Encounter", QMessageBox.ButtonRole.DestructiveRole
        )
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(continue_btn)
        box.exec()
        clicked = box.clickedButton()
        if clicked is continue_btn:
            return CONTINUE
        if clicked is restart_btn:
            return RESTART
        return None

    def _open_scenario_at_start(self, path: Path) -> bool:
        """Open the --scenario encounter's log when the window starts; False
        if the GM cancelled."""
        assert self._scenario_name is not None
        scenario = self._scenario(self._scenario_name)
        if scenario is not None:
            self._prepare_if_missing(scenario, path)
        choice = self._ask_continue_or_restart(
            path, self._scenario_title(self._scenario_name)
        )
        if choice is None:
            return False
        self._open_encounter_log(path, restart=choice == RESTART)
        return True

    def _encounter_players(self, scenario: CombatScenario, path: Path) -> list[str]:
        """Who takes part in `scenario`: from its config when the party is
        known, else as its log says (and the status line says why)."""
        if self._party_names:
            try:
                return scenario.members_taking_part(self._party_names)
            except UnknownPlayer as error:
                self._show_status(f"Encounter config: {error.args[0]}")
        if path.exists():
            return read_json(path).get("players", [])
        return []

    def _prepare_if_missing(self, scenario: CombatScenario, path: Path):
        """Set up `scenario` from its config the first time it is opened, when
        its log at `path` is missing or empty ({}): its players, and its
        monsters and allies at full HP, written into the log. A log already
        set up is left as it is (prepare_log only gives a log from before
        headers its header)."""
        if is_prepared(path):
            return
        prepare_log(
            path,
            scenario,
            self._encounter_players(scenario, path),
            sheets=self._party_sheets,
        )
        _LOG.info(f"Set up {path} from {scenario.name}'s config")

    def _open_encounter_log(
        self, path: Path, restart: bool, scenario: CombatScenario | None = None
    ):
        """Play the current scenario's prepared log at `path`: continue the
        fight saved in it, or (`restart`) put it back to its prepared state
        first, keeping a backup. A restart also takes that fight out of the
        player log, and the party goes back to how they were before it.
        Continuing a fight the GM ended reopens it. The party in the window
        becomes the players the log lists. `scenario` is the encounter's
        (by default, the window's of that name)."""
        if scenario is None:
            scenario = self._scenario(self._scenario_name)
        if restart and scenario is not None:
            fresh = prepared_log(
                scenario,
                self._encounter_players(scenario, path),
                self._party_sheets,
            )
            session_count = len(self.player_log_data["sessions"])
            backup = restart_log(
                path,
                fresh,
                self.player_log_data if self.player_log_file else None,
                self.player_log_file,
            )
            if backup is not None:
                _LOG.info(
                    f"Restarted {path.name}; the old log is backed up to: {backup}"
                )
            if len(self.player_log_data["sessions"]) != session_count:
                self._write_player_log()
                self._rebuild_players_from_log()
        data = read_json(path)
        self._set_party(data.get("players"))
        self._load_log_from_path(str(path), scenario)
        if ENDED_KEY in data:
            self._mark_encounter_ended(None)
        self._refresh_encounter_labels()
        self._refresh_views()

    def _refresh_encounter_labels(self):
        title = "DnD Combat Engine"
        if self._scenario_name:
            title += f" — {self._scenario_title(self._scenario_name)}"
        elif self.phase == Phase.PARTY and self.log_file is not None:
            title += f" — {PlayerLog.BETWEEN_ENCOUNTERS_TITLE}"
        self._window.setWindowTitle(title)
        self._log_status_label.setText(self._log_status_text())
        self._end_encounter_btn.setEnabled(self._scenario_name is not None)
        self._add_combatant_btn.setEnabled(not self._nothing_logged_here())
        self._refresh_rest_buttons()

    def _clear_encounter_state(self):
        """Round 1, nothing selected and nothing to undo."""
        self.round_number = 1
        self.round_label.setText("Round 1")
        self.history = []
        self.initiative_order = []
        self.current_turn_idx = 0
        self.selected_character = None
        self.target_characters = []
        self.selected_label.setText("Source: None")
        self._update_target_label()

    def _load_encounter(self, scenario: CombatScenario, restart: bool):
        """Swap the encounter in the window for `scenario`, from its log
        (prepared now if it has none yet): continue it, or restart it. The
        encounter being left needs no saving: its log is written on every
        event."""
        path = scenario_log_path(self._combat_log_dir, scenario.name)
        self._prepare_if_missing(scenario, path)
        self.characters = [c for c in self.characters if c.get("_is_player")]
        self.combatants_per_column = scenario.combatants_per_column
        self._scenario_name = scenario.name
        self._clear_encounter_state()
        self._open_encounter_log(path, restart, scenario)

    def _mark_encounter_ended(self, ended_at: str | None):
        """Record in the encounter log and its player-log entry that the fight
        ended at `ended_at`, or, with None, that it is going on again."""
        data = self._read_log()
        session = self._player_log_session
        targets = [data]
        if session is not None and any(
            s is session for s in self.player_log_data["sessions"]
        ):
            targets.append(session)
        for target in targets:
            if ended_at is None:
                target.pop(ENDED_KEY, None)
            else:
                target[ENDED_KEY] = ended_at
        self._write_log(data)
        self._write_player_log()

    def _end_encounter(self):
        """End the current fight: it's recorded as ended (in its encounter log
        and the player log), and the window goes back to the party between
        encounters."""
        if self._scenario_name is None:
            return
        title = self._scenario_title(self._scenario_name)
        answer = QMessageBox.question(
            self._window,
            "End Encounter",
            f"End {title}?\n\nThe fight is saved as ended and the window goes "
            "back to the party between encounters. Load Encounter can reopen it.",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        if read_log_status(self.log_file) is not None:
            self._log_event(f"--- {title} ended ---", note_turn=False, public=False)
            self._mark_encounter_ended(PlayerLog.now())
        self._leave_encounter()

    def _leave_encounter(self):
        """Back to the whole party between encounters: no monsters, and what
        happens is logged to the between-encounters log."""
        self.characters = [c for c in self.characters if c.get("_is_player")]
        self._scenario_name = None
        self._clear_encounter_state()
        self._use_log_file(None)
        self._set_party(None)
        self.phase = Phase.PARTY
        self._show_party_view()
        self._refresh_encounter_labels()
        self._refresh_views()

    # ── The party view, between encounters ───────────────────────────────

    def _show_party_view(self):
        """The party between encounters. A tracked party's cards are shown,
        with its allies and the summons still out, and everything the side
        panel does to them is logged, with no turns, to the between-encounters
        log (_start_between_encounters). Without one, a list of the party."""
        old = self._scroll_area.takeWidget()
        if old is not None and old is not self._cards_container:
            old.deleteLater()
        self._init_tracker_container.hide()
        self._turn_divider.hide()
        self._prev_turn_btn.hide()
        self._next_turn_btn.hide()
        self._initiative_widget = None
        self._show_view()
        self._start_between_encounters()
        if self.log_file is None:
            self._cards_container.hide()
            self._turn_panel.hide()
            self._scroll_area.setWidget(self._build_party_view())
        else:
            self._scroll_area.setWidget(self._cards_container)
            self._cards_container.show()
            self._turn_panel.show()
            self._rebuild_cards()
            self._refresh_cards()
        self._refresh_encounter_labels()
        self._refresh_views()

    def _start_between_encounters(self):
        """Put the party in the window as they are now, ready to log what
        they do between encounters: in the stretch the player log ends with,
        with its allies and summons as that log left them, or in a new one
        (after an encounter or a rest), with the party's allies and the
        summons still out from earlier, as the player log says they are."""
        self.characters = [c for c in self.characters if c.get("_is_player")]
        self._clear_encounter_state()
        data = self._use_between_encounters_log()
        if self.log_file is None:
            return
        for char in self.characters:
            # The action economy is a turn's; there are none here.
            char["action_uses"] = {}
        definitions = Definitions.of(
            self.characters, party_allies=self._party_ally_specs
        )
        if data is not None:
            take_combatants_from(self.fight, data, definitions)
            return
        join_fight(self.fight, self._party_allies_now(definitions))
        self._carry_summons_over(self.log_file, definitions)

    def _party_allies_now(self, definitions: Definitions | None = None) -> list[dict]:
        """The party's allies, as the player log says they are now (at full
        Hit Points without one): what the next encounter starts them with.
        The earlier logs are read with their allies built from
        `definitions` (by default, the party's)."""
        if definitions is None:
            definitions = Definitions.of(
                self.characters, party_allies=self._party_ally_specs
            )
        allies = []
        for spec in self._party_ally_specs:
            for combatant in spec.build():
                char = PartyAllies.mark(combatant_from_stat_block(combatant))
                if self.player_log_file:
                    PartyAllies.apply_state(
                        char,
                        PartyAllies.ally_state(
                            char["name"],
                            self.player_log_data["sessions"],
                            self.player_log_file,
                            read_log=definitions.read_log,
                        ),
                    )
                self._apply_bloodied_condition(char)
                allies.append(char)
        return allies

    def _party_allies_to_rest(self) -> list[dict]:
        """The party's allies a rest now applies to: those in the encounter
        loaded (not started yet), else all of them as they are now."""
        if self.phase != Phase.PARTY:
            return [c for c in self.characters if is_party_ally(c)]
        return self._party_allies_now()

    @staticmethod
    def _party_line(char: dict) -> str:
        """One member or ally of the party in the party view: HP, slots and
        conditions."""
        line = f"{char['name']}:  {char['hp']}/{hit_point_maximum(char) if 'max_hp' in char else char['hp']} HP"
        if char.get("temp_hp"):
            line += f"  (+{char['temp_hp']} temp)"
        slots = char.get("spell_slots") or {}
        if slots:
            line += "  ·  Slots " + " ".join(
                f"L{level}:{left}" for level, left in sorted(slots.items())
            )
        pact_slots = char.get("pact_slots") or {}
        if pact_slots:
            line += "  ·  Pact " + " ".join(
                f"L{level}:{left}" for level, left in sorted(pact_slots.items())
            )
        if char.get("conditions"):
            line += "  ·  " + ", ".join(char["conditions"])
        return line

    def _build_party_view(self) -> QWidget:
        """The party as they are now, and what can be done between encounters."""
        container = QWidget()
        container.setObjectName("initiativeContainer")
        outer = QVBoxLayout(container)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(8)

        header = QLabel("Between encounters")
        header.setObjectName("panelTitle")
        outer.addWidget(header)
        hint = QLabel(
            "Load an encounter (Ctrl+O) to play a fight. Run with --player-log "
            "to track the party, and what they do between encounters."
        )
        hint.setWordWrap(True)
        hint.setObjectName("muted")
        outer.addWidget(hint)
        outer.addWidget(self._make_divider())

        players = [c for c in self.characters if c.get("_is_player")]
        if not players:
            none = QLabel("No tracked party (run with --player-log to track one).")
            none.setObjectName("muted")
            outer.addWidget(none)
        for char in players:
            label = QLabel(self._party_line(char))
            label.setObjectName("partyLine")
            outer.addWidget(label)
        allies = self._party_allies_now()
        if allies:
            allies_header = QLabel("Allies")
            allies_header.setObjectName("goldHeading")
            outer.addWidget(allies_header)
        for char in allies:
            label = QLabel(self._party_line(char))
            label.setObjectName("partyAllyLine")
            outer.addWidget(label)
        outer.addStretch()
        return container

    # ── Load Encounter ───────────────────────────────────────────────────

    def _show_load_encounter_dialog(self):
        """Pick one of the campaign's encounters, see what it is and how far
        its fight got, and start, continue or restart it."""
        if not self._scenarios:
            QMessageBox.information(
                self._window,
                "Load Encounter",
                "This campaign's encounters.py lists no encounters.",
            )
            return

        dlg = QDialog(self._window)
        dlg.setWindowTitle("Load Encounter")
        dlg.setMinimumSize(560, 520)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        info = QLabel(
            "The campaign's encounters (its encounters.py). A fight in "
            "progress can be continued where it stopped, or restarted as if it "
            "never happened: fresh monsters, and the party as they were before "
            "it (the old log is kept as a backup)."
        )
        info.setWordWrap(True)
        info.setObjectName("muted")
        layout.addWidget(info)

        scenario_list = QListWidget()
        scenario_list.setObjectName("encounterList")
        statuses = {}
        # Logs that aren't valid JSON, by encounter: what BrokenLogError says.
        broken: dict[str, str] = {}
        for scenario in self._scenarios:
            path = scenario_log_path(self._combat_log_dir, scenario.name)
            try:
                statuses[scenario.name] = read_log_status(path)
            except BrokenLogError as error:
                statuses[scenario.name] = None
                broken[scenario.name] = str(error)
            heading = scenario.display_title
            if scenario.name == self._scenario_name:
                heading += "  (current)"
            if scenario.name in broken:
                detail = "Log can't be read"
            elif statuses[scenario.name] is None:
                detail = "Ready"
            else:
                detail = statuses[scenario.name].describe()
            item = QListWidgetItem(f"{heading}\n    {detail}")
            item.setData(Qt.ItemDataRole.UserRole, scenario)
            scenario_list.addItem(item)
        layout.addWidget(scenario_list, stretch=1)

        details = QLabel()
        details.setWordWrap(True)
        layout.addWidget(details)

        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel_btn)
        btn_row.addStretch()
        restart_btn = QPushButton("Restart Encounter")
        btn_row.addWidget(restart_btn)
        continue_btn = QPushButton("Start Encounter")
        continue_btn.setDefault(True)
        btn_row.addWidget(continue_btn)
        layout.addLayout(btn_row)

        def selected() -> CombatScenario | None:
            item = scenario_list.currentItem()
            return item.data(Qt.ItemDataRole.UserRole) if item else None

        def on_selection_changed():
            scenario = selected()
            if scenario is None:
                details.setText("")
                restart_btn.setEnabled(False)
                continue_btn.setEnabled(False)
                return
            lines = []
            if scenario.description:
                lines.append(scenario.description)
            if scenario.difficulty:
                lines.append(f"Difficulty: {scenario.difficulty}")
            players = (
                ", ".join(scenario.players) if scenario.players else "the whole party"
            )
            lines.append(f"Players: {players}")
            lines.append(f"Monsters: {', '.join(scenario.monster_summary) or 'none'}")
            if scenario.ally_summary:
                lines.append(f"Allies: {', '.join(scenario.ally_summary)}")
            if scenario.name in broken:
                lines.append(broken[scenario.name])
            details.setText("\n".join(lines))
            in_progress = statuses[scenario.name] is not None
            continue_btn.setEnabled(scenario.name not in broken)
            continue_btn.setText(
                "Continue Encounter" if in_progress else "Start Encounter"
            )
            restart_btn.setEnabled(in_progress)

        choice: list[str] = []
        restart_btn.clicked.connect(lambda: (choice.append(RESTART), dlg.accept()))
        continue_btn.clicked.connect(lambda: (choice.append(CONTINUE), dlg.accept()))
        scenario_list.currentItemChanged.connect(lambda *_: on_selection_changed())
        scenario_list.itemDoubleClicked.connect(
            lambda _item: continue_btn.click() if continue_btn.isEnabled() else None
        )

        current = next(
            (i for i, s in enumerate(self._scenarios) if s.name == self._scenario_name),
            0,
        )
        scenario_list.setCurrentRow(current)
        on_selection_changed()

        if dlg.exec() != QDialog.DialogCode.Accepted or not choice:
            return
        scenario = selected()
        if scenario is not None:
            self._load_encounter(scenario, restart=choice[0] == RESTART)
