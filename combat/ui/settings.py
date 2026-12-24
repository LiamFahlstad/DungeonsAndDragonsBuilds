"""The combat UI's settings (the Settings dialog, DialogsMixin): what each one
does, its default (how the window behaved before the setting existed), and how
they're kept between runs."""

from dataclasses import dataclass, fields

from PyQt6.QtCore import QSettings


@dataclass
class CombatSettings:
    # Turns (TurnsMixin._on_turn_changed)
    source_follows_turn: bool = True
    clear_targets_on_turn: bool = True
    restart_player_timer_on_turn: bool = False
    scroll_to_active_card: bool = True
    skip_dead_turns: bool = True
    # Damage (DamageMixin._do_apply_damage)
    remember_damage_type: bool = True
    reset_damage_type_after_hit: bool = True
    ask_concentration_saves: bool = True
    monsters_roll_concentration: bool = False
    focus_damage_on_target: bool = False
    # Triggers (TurnPanelMixin._resolve_attack_triggers): what a hit
    # triggers is asked in a pop-up, or off, as turn-column buttons (Q40).
    ask_triggers: bool = True
    # Dice nobody is asked about (in the Damage section, which has room) (turn_start.py's start_monster_turn,
    # repeat_saves.py's end_of_turn_saves): off, each is a turn reminder,
    # rolled at the table (plan principle 13).
    monsters_roll_turn_dice: bool = True
    # Initiative (TurnsMixin._start_combat)
    ask_initiative_ties: bool = True
    # Display (WindowMixin._apply_panel_settings)
    # Renamed from show_more_controls when Conditions moved in (2026-11-15),
    # so a saved "shown" doesn't carry over: it starts collapsed.
    show_rare_controls: bool = False
    # Off is the Informative view (TurnPanelMixin._player_view_content)
    limited_player_view: bool = False

    def load(self, store: QSettings):
        """Take each setting saved in `store`, keeping the default for the rest."""
        for f in fields(self):
            setattr(self, f.name, store.value(f.name, getattr(self, f.name), type=bool))

    def save(self, store: QSettings):
        for f in fields(self):
            store.setValue(f.name, getattr(self, f.name))


# Whether combat shows the battle map in place of the cards (ArenaMixin): the
# view last used, kept in the same store but not a setting of the dialog (G
# and the turn column's button switch it).
ARENA_VIEW_KEY = "view/arena"


def open_settings_store() -> QSettings:
    """Where the combat UI keeps its settings between runs (the registry on
    Windows)."""
    return QSettings("DungeonsAndDragonsBuilds", "CombatEngine")


@dataclass(frozen=True)
class SettingInfo:
    name: str  # the CombatSettings field
    label: str
    hint: str


# The Settings dialog's sections, in order: half in each of its two columns.
SETTING_SECTIONS: list[tuple[str, list[SettingInfo]]] = [
    (
        "Turns",
        [
            SettingInfo(
                "source_follows_turn",
                "Source follows the turn",
                "When the turn changes, whoever's turn it is becomes the source"
                " (an initiative group's first member). You can still click"
                " another source; it stays until the next turn.",
            ),
            SettingInfo(
                "clear_targets_on_turn",
                "Clear targets when the turn changes",
                "Start every turn with no targets picked. Off keeps them for"
                " the next turn.",
            ),
            SettingInfo(
                "restart_player_timer_on_turn",
                "Restart the player timer each turn",
                "When the turn changes, the player timer goes back to 00:00 and"
                " runs during a player's turn (it stays stopped on others').",
            ),
            SettingInfo(
                "scroll_to_active_card",
                "Scroll to the active card",
                "Scroll the card grid so whoever's turn it is can be seen.",
            ),
            SettingInfo(
                "skip_dead_turns",
                "Skip dead combatants' turns",
                "Next passes straight over a turn where everyone is dead. Anyone"
                " dying still gets theirs, for the death save, and durations"
                " count skipped turns as usual.",
            ),
        ],
    ),
    (
        # The triggers' setting is here, not beside the Concentration saves,
        # as that column has no room left (the dialog fits a 600-high window).
        "Initiative and triggers",
        [
            SettingInfo(
                "ask_initiative_ties",
                "Ask how to break initiative ties",
                "Off puts the higher Dexterity first and starts straight away.",
            ),
            SettingInfo(
                "ask_triggers",
                "Ask what a hit triggers in a pop-up",
                "Hill's Tumble and the like. Off: as turn-column buttons.",
            ),
        ],
    ),
    (
        "Damage",
        [
            SettingInfo(
                "remember_damage_type",
                "Remember each source's damage type",
                "Picking a source sets the type it last dealt. A type typed"
                " with the amount (12 fi) wins.",
            ),
            SettingInfo(
                "reset_damage_type_after_hit",
                "Reset the damage type after each hit",
                "Back to the source's remembered type, or blank. Off keeps the"
                " last one picked, for hits of a type in a row.",
            ),
            SettingInfo(
                "ask_concentration_saves",
                "Ask for a Concentration save",
                "When a concentrating creature takes damage, show the save"
                " on its card. Off: up to you (Ctrl+C ends Concentrating).",
            ),
            SettingInfo(
                "monsters_roll_concentration",
                "Roll monsters' Concentration saves",
                "Logged; players' saves stay on their cards.",
            ),
            SettingInfo(
                "monsters_roll_turn_dice",
                "Roll monsters' recharges and repeat saves",
                "Off: turn reminders, to roll at the table.",
            ),
            SettingInfo(
                "focus_damage_on_target",
                "Jump to Damage after picking a target",
                "Right-click a card, then just type the amount. Shortcuts"
                " type into the field until Esc.",
            ),
        ],
    ),
    (
        "Display",
        [
            SettingInfo(
                "show_rare_controls",
                "Show Conditions, Visibility, Spell Slots and Action Economy",
                "Their keyboard shortcuts work either way.",
            ),
            SettingInfo(
                "limited_player_view",
                "Limited player view",
                "Monsters' HP as a word, plus damage.",
            ),
        ],
    ),
]
