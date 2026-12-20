"""CombatWindowState: what the Combat UI's mixins share.

CombatAppQt is assembled from mixins (cards, conditions, damage, dialogs,
...) that read each other's state and call each other's methods. Each mixin
inherits this class, so those shared names are declared - with types - in one
place, and the type checker can verify every use.

- Attributes are declared here and assigned in CombatAppQt.__init__ or while
  the window is built (WindowMixin, TimerMixin).
- Methods are implemented in exactly one mixin (named in the error each stub
  raises); the stubs only declare their signatures. CombatWindowState comes
  last in CombatAppQt's method resolution order, so a stub is never called.
"""

from contextlib import AbstractContextManager
from pathlib import Path

from PyQt6.QtCore import QSettings, QTimer
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from combat.turns import ActionCost, Phase
from combat.arena.arena import ArenaSettings
from combat.arena.cover import CoverReading
from combat.arena.geometry import Cell
from combat.arena.lasting import AreaName, AreaPrompt
from combat.arena.ranges import AttackRange, RangeCheck
from combat.lasting_effects.sight import Seen
from combat.fight.asker import Asker
from combat.fight.logger import Logger
from combat.fight.rebuild import Definitions
from combat.fight.fight import Fight
from combat.lasting_effects.firings import (
    Firing,
    HitFiring,
    OpportunityAttack,
    PendingAttack,
)
from combat.lasting_effects.outcomes import (
    AttackOutcome,
    DropOutcome,
    Outcome,
    TriggerOutcome,
)
from rules.reference import Rule
from combat.encounters.scenario import CombatScenario
from combat.fight.summoning import SummonOption
from combat_effects.area import AreaTiming
from combat_effects.combat_effect import CombatPush
from engine.features.feature import Feature
from engine.creatures.combatants import BasicCombatantData

from combat.fight.attack_rolls import AttackRoll
from combat.fight.monster_actions import MonsterAction
from .player_server import PlayerServer
from combat.fight.saves import CustomEffect, EffectOption
from .settings import CombatSettings
from .undo import UndoPoint


def saved_label(saved: bool) -> str:
    """The text of a ½ Saved button: a question until it's marked."""
    return "½ Saved" if saved else "Saved?"


class CombatWindowState:
    # ── Class constants (CombatAppQt) ──────────────────────────────────────

    ACTION_ECONOMY_TYPES: list[ActionCost]

    # ── Data (CombatAppQt.__init__) and widgets (WindowMixin, TimerMixin) ─

    # The fight's state lives in a Fight (combat/fight/fight.py); these
    # names read and write it, as they did when they were attributes.
    fight: Fight
    # How the fight's rules ask the GM something (combat/fight/asker.py):
    # with the window's dialogs (window_asker.py's WindowAsker).
    asker: Asker
    # How they log what they did (combat/fight/logger.py): through
    # _log_event (window_logger.py's WindowLogger).
    logger: Logger

    @property
    def characters(self) -> list[dict]:
        return self.fight.characters

    @characters.setter
    def characters(self, value: list[dict]):
        self.fight.characters = value

    @property
    def initiative_order(self) -> list[dict]:
        return self.fight.initiative_order

    @initiative_order.setter
    def initiative_order(self, value: list[dict]):
        self.fight.initiative_order = value

    @property
    def current_turn_idx(self) -> int:
        return self.fight.current_turn_idx

    @current_turn_idx.setter
    def current_turn_idx(self, value: int):
        self.fight.current_turn_idx = value

    @property
    def round_number(self) -> int:
        return self.fight.round_number

    @round_number.setter
    def round_number(self, value: int):
        self.fight.round_number = value

    @property
    def phase(self) -> Phase:
        return self.fight.phase

    @phase.setter
    def phase(self, value: Phase):
        self.fight.phase = value

    @property
    def arena_settings(self) -> ArenaSettings:
        return self.fight.arena_settings

    @arena_settings.setter
    def arena_settings(self, value: ArenaSettings):
        self.fight.arena_settings = value

    combatants_per_column: int
    conditions: list[str]
    visibility_states: list[str]
    selected_character: dict | None
    target_characters: list[dict]
    # The card a Shift + right click range of targets starts from.
    _target_anchor: dict | None
    # Targets marked as having saved, for half damage (DamageMixin).
    _saved_targets: list[dict]
    # The Custom dialog's saving throw, as last used.
    _custom_save: dict
    # What a monster's action rolled into the Damage field, if it's there.
    _rolled_damage_text: str
    # What to remember this turn, and what starting it did (TurnPanelMixin).
    _turn_reminders: list[str]
    _turn_start_notes: list[str]
    # What the turn's triggers ask the GM, and those found as it started.
    _turn_prompts: list[Firing | AreaPrompt]
    _turn_start_prompts: list[Firing | AreaPrompt]
    # What hits triggered, asked as turn-column buttons (the setting
    # ask_triggers off), and the Opportunity Attacks a walk provoked
    # (ArenaMixin), and what a kept area does to whoever it's moved onto or
    # enters it (AreaPrompt), for the rest of the turn (TurnPanelMixin).
    _hit_prompts: tuple[HitFiring | OpportunityAttack | AreaPrompt, ...] = ()
    # One Apply's attack outcomes, while its hits are being dealt: their
    # triggers are asked about together once it's done (None: no Apply is
    # collecting them; TurnPanelMixin._one_trigger_prompt).
    # Damage dealt from a creature is one too (Hellish Rebuke's), and a
    # creature reduced to 0 Hit Points (Dark One's Blessing's).
    _attack_outcomes: tuple[Outcome, ...] | None = None
    # An attack rolled in one step whose damage the next applies: a monster's
    # action button's (valid while _rolled_damage_text is), and the Attack
    # roll field's Enter (valid while its step is the last undo step).
    _rolled_attack: PendingAttack | None = None
    # Built with the window (ArenaMixin._build_view_stack); None before.
    _view_stack: QStackedWidget | None = None
    # Read the first time they're needed (DialogsMixin, SpellsMixin).
    _rules_cache: list[Rule] | None = None
    _spells_cache: list | None = None
    # Whether _status_label holds a _show_status message to clear.
    _status_shown: bool = False
    _checked_attack: PendingAttack | None = None
    # The player link. It listens only once the GM starts it (TurnPanelMixin
    # publishes to it, DialogsMixin._show_player_link_dialog controls it).
    _player_server: PlayerServer
    # Settings (DialogsMixin._show_settings_dialog), kept between runs in
    # _settings_store; None (tests, scripts) keeps them for this run only.
    settings: CombatSettings
    _settings_store: QSettings | None
    # Whether combat shows the map in place of the cards (ArenaMixin), the
    # view last used.
    arena_view_on: bool
    # An area aimed on the map for the Custom Effect opened again after it
    # (ArenaMixin._area_picked): whose it is, the "area" record an active
    # spell keeps (combat/arena/lasting.py), its text, and whether to keep
    # it on the map. None when there's none; the dialog takes it as it opens.
    _aimed_area: dict | None
    # Undo steps, oldest first, and the one being recorded (undo.py).
    history: list[UndoPoint]
    _open_undo_point: UndoPoint | None
    player_log_file: Path | None
    # The log events are written to: the encounter's
    # (LoggingMixin._use_log_file), or between encounters the
    # between-encounters log (_use_between_encounters_log); None when nothing
    # is logged (no tracked party between encounters).
    log_file: Path | None
    # The tracked party's character sheets by character name (_set_party).
    _party_sheets: dict
    # The campaign party's character names, tracked or not: who an encounter
    # log is prepared with (EncountersMixin._prepare_if_missing).
    _party_names: list[str]
    # The allies who travel with the party (PartySpec.allies, CombatantSpecs),
    # tracked from fight to fight (combat/encounters/party_allies.py).
    _party_ally_specs: list
    # A short rest's events while it's being taken (RestsMixin).
    _rest_events: list[dict] | None
    _initiative_widget: QWidget | None
    player_log_data: dict
    # This run's entry in the party's journal (see combat/logs/player_log.py).
    _player_log_session: dict | None
    _scenario_name: str | None
    # The campaign's scenarios, offered by Load Encounter, and the folder
    # holding their encounter logs.
    _scenarios: list[CombatScenario]
    _combat_log_dir: Path
    # The Map Painter last opened (map_painter.py; tests read it).
    _map_painter: QDialog | None
    _card_widgets: dict
    _initiative_inputs: dict
    _initiative_hp_inputs: dict
    _window: QMainWindow
    _scroll_area: QScrollArea
    _cards_container: QWidget
    _grid_layout: QGridLayout
    _init_tracker_container: QWidget
    _turn_divider: QFrame
    _turn_counter_label: QLabel
    _prev_turn_btn: QPushButton
    _next_turn_btn: QPushButton
    round_label: QLabel
    _end_encounter_btn: QPushButton
    _add_combatant_btn: QPushButton
    _short_rest_btn: QPushButton
    _long_rest_btn: QPushButton
    _log_status_label: QLabel
    selected_label: QLabel
    target_label: QLabel
    _status_label: QLabel
    _status_timer: QTimer
    _views_timer: QTimer
    _player_link_btn: QPushButton
    _half_btn: QPushButton
    _more_controls: QWidget
    _more_controls_btn: QPushButton
    _turn_panel: QSplitter
    _action_result_label: QLabel
    roll_result_label: QLabel
    attack_roll_input: QLineEdit
    damage_input: QLineEdit
    heal_input: QLineEdit
    temp_hp_input: QLineEdit
    damage_type_combo: QComboBox
    condition_combo: QComboBox
    visibility_combo: QComboBox
    roll_mode_combo: QComboBox
    spell_combo: QComboBox

    # ── Methods one mixin calls on another ──────────────────────────────────

    def _add_action_use(
        self, action_type: ActionCost, char: dict | None = None, *, ask: bool = True
    ):
        raise NotImplementedError("ConditionsMixin._add_action_use")

    def _action_lack(self, char: dict, action_type: ActionCost | None) -> str | None:
        raise NotImplementedError("ResourcesMixin._action_lack")

    def _go_ahead_anyway(self, char: dict, doing: str, lacks: list[str | None]) -> bool:
        raise NotImplementedError("ResourcesMixin._go_ahead_anyway")

    def _add_ad_hoc_combatant(self, name: str, hp: int = 10, ac: int = 10):
        raise NotImplementedError("TurnsMixin._add_ad_hoc_combatant")

    def _add_from_character_sheet(self, character_sheet):
        raise NotImplementedError("CombatAppQt._add_from_character_sheet")

    def _add_basic_combatant(self, combatant: BasicCombatantData):
        raise NotImplementedError("CombatAppQt._add_basic_combatant")

    def _add_condition(self):
        raise NotImplementedError("ConditionsMixin._add_condition")

    def _add_condition_to(self, char: dict, cond: str, source: dict | None = None):
        raise NotImplementedError("ConditionsMixin._add_condition_to")

    def _add_visibility(self):
        raise NotImplementedError("ConditionsMixin._add_visibility")

    def _advance_turn(self):
        raise NotImplementedError("TurnsMixin._advance_turn")

    def _apply_bloodied_condition(self, char: dict, source: dict | None = None):
        raise NotImplementedError("DamageMixin._apply_bloodied_condition")

    def _apply_attack_roll(self):
        raise NotImplementedError("DamageMixin._apply_attack_roll")

    def _apply_damage(self):
        raise NotImplementedError("DamageMixin._apply_damage")

    def _apply_damage_checked(self):
        raise NotImplementedError("DamageMixin._apply_damage_checked")

    def _apply_heal(self):
        raise NotImplementedError("DamageMixin._apply_heal")

    def _apply_temp_hp(self):
        raise NotImplementedError("DamageMixin._apply_temp_hp")

    def _build_initiative_widget(self) -> QWidget:
        raise NotImplementedError("TurnsMixin._build_initiative_widget")

    def _build_turn_panel(self) -> QWidget:
        raise NotImplementedError("TurnPanelMixin._build_turn_panel")

    def _build_timer_section(self) -> QWidget:
        raise NotImplementedError("TimerMixin._build_timer_section")

    def _cast_spell_slot_level(self, level: int):
        raise NotImplementedError("SpellsMixin._cast_spell_slot_level")

    @staticmethod
    def _char_death_state(char: dict) -> str:
        raise NotImplementedError("CardsMixin._char_death_state")

    def _clear_status(self):
        raise NotImplementedError("WindowMixin._clear_status")

    def _report_uncaught_error(self, error_type, error, traceback_):
        raise NotImplementedError("WindowMixin._report_uncaught_error")

    def _held_by_effect(self, applied: dict, excluding: dict | None = None) -> bool:
        raise NotImplementedError("SpellsMixin._held_by_effect")

    def _end_spell_effects(self, entry: dict):
        raise NotImplementedError("SpellsMixin._end_spell_effects")

    def _end_of_turn_saves(self, char: dict, escalating: bool = False):
        raise NotImplementedError("ConditionsMixin._end_of_turn_saves")

    def _start_concentration(self, source: dict, name: str):
        raise NotImplementedError("SpellsMixin._start_concentration")

    def _death_save_buttons(self, char: dict) -> QHBoxLayout:
        raise NotImplementedError("DamageMixin._death_save_buttons")

    def _deal_damage(
        self,
        target: dict,
        parts: list[tuple[int, str]],
        source: dict | None,
        check_resistance: bool,
        saved: bool,
        critical: bool = False,
    ) -> int:
        raise NotImplementedError("DamageMixin._deal_damage")

    def _after_attack(self, outcome: Outcome):
        raise NotImplementedError("TurnPanelMixin._after_attack")

    def _drop_firings(self, outcome: DropOutcome) -> tuple[list[HitFiring], list[str]]:
        raise NotImplementedError("TurnPanelMixin._drop_firings")

    def _use_trigger(
        self, firing: HitFiring, notes: list[str], targets: list[dict] | None = None
    ) -> bool:
        raise NotImplementedError("TurnPanelMixin._use_trigger")

    def _answer_firings(
        self, asks: list[HitFiring], notes: list[str]
    ) -> list[tuple[HitFiring, int | None]]:
        raise NotImplementedError("TurnPanelMixin._answer_firings")

    def _refresh_turn_prompts(self):
        raise NotImplementedError("TurnPanelMixin._refresh_turn_prompts")

    def _before_attack_roll(self, attacker: dict | None, target: dict | None):
        raise NotImplementedError("TurnPanelMixin._before_attack_roll")

    def _before_hit(self, outcome: AttackOutcome) -> tuple[bool, int]:
        raise NotImplementedError("TurnPanelMixin._before_hit")

    def _one_trigger_prompt(self) -> AbstractContextManager[None]:
        raise NotImplementedError("TurnPanelMixin._one_trigger_prompt")

    def _resolve_attack_triggers(self, outcomes: list[Outcome]):
        raise NotImplementedError("TurnPanelMixin._resolve_attack_triggers")

    def _apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None = None,
    ) -> bool:
        raise NotImplementedError("ConditionsMixin._apply_row")

    def _resolve_attack_roll(
        self,
        target: dict,
        roll: AttackRoll,
        source: dict | None,
        notes: tuple[str, ...] = (),
        ignores_cover: bool = False,
    ) -> tuple[bool | None, str]:
        raise NotImplementedError("DamageMixin._resolve_attack_roll")

    def _attacker_distance_ft(
        self, attacker: dict | None, target: dict | None
    ) -> int | None:
        raise NotImplementedError("DamageMixin._attacker_distance_ft")

    def _sees(self, viewer: dict | None, other: dict | None) -> Seen:
        raise NotImplementedError("DamageMixin._sees")

    def _sees_of(self, viewer: dict, other: dict) -> bool | None:
        raise NotImplementedError("DamageMixin._sees_of")

    def _map_cover(
        self,
        source: dict | None,
        target: dict | None,
        origin: list[Cell] | None = None,
    ) -> CoverReading:
        raise NotImplementedError("DamageMixin._map_cover")

    def _covered(
        self,
        source: dict | None,
        target: dict,
        origin: list[Cell] | None = None,
        ignores_cover: bool = False,
    ) -> dict:
        raise NotImplementedError("DamageMixin._covered")

    def _cover_warning(self, source: dict | None, target: dict) -> str:
        raise NotImplementedError("DamageMixin._cover_warning")

    def _range_check(
        self, source: dict | None, target: dict | None, attack: AttackRange | None
    ) -> RangeCheck:
        raise NotImplementedError("DamageMixin._range_check")

    def _critical_against(self, attacker: dict | None, target: dict | None) -> bool:
        raise NotImplementedError("DamageMixin._critical_against")

    def _use_up_badges(self, attacker: dict | None, target: dict | None):
        raise NotImplementedError("DamageMixin._use_up_badges")

    def _push_targets(
        self, pusher: dict, push: CombatPush, targets: list[dict], label: str
    ) -> list[str]:
        raise NotImplementedError("ArenaMixin._push_targets")

    def _use_legendary_resistance(self, char: dict, *, ask: bool = False):
        raise NotImplementedError("TurnPanelMixin._use_legendary_resistance")

    def _spend_monster_action(
        self, char: dict, action: MonsterAction, *, ask: bool = True
    ) -> bool | None:
        raise NotImplementedError("TurnPanelMixin._spend_monster_action")

    def _all_spells(self) -> list:
        raise NotImplementedError("SpellsMixin._all_spells")

    def _spell_named(self, name: str):
        raise NotImplementedError("SpellsMixin._spell_named")

    def _count_spell_cast(
        self, caster: dict, name: str, level: int, slot_level: int | None
    ):
        raise NotImplementedError("SpellsMixin._count_spell_cast")

    def _count_feature_use(
        self, source: dict, name: str, counts_uses: bool, count: int = 1
    ):
        raise NotImplementedError("FeaturesMixin._count_feature_use")

    def _give_temp_hp(self, target: dict, amount: int, source: dict | None):
        raise NotImplementedError("DamageMixin._give_temp_hp")

    def _heal_target(self, char: dict, heal: int, source: dict | None) -> bool:
        raise NotImplementedError("DamageMixin._heal_target")

    def _give_badge_modifiers(
        self,
        char: dict,
        name: str,
        modifiers,
        *,
        levels_up: int = 0,
        source: dict | None = None,
    ):
        raise NotImplementedError("ConditionsMixin._give_badge_modifiers")

    def _custom_condition_suggestions(self) -> list[str]:
        raise NotImplementedError("ConditionsMixin._custom_condition_suggestions")

    def _apply_custom_effect(self, effect: CustomEffect):
        raise NotImplementedError("ConditionsMixin._apply_custom_effect")

    def _apply_custom_effects(self, effects: list[CustomEffect]):
        raise NotImplementedError("ConditionsMixin._apply_custom_effects")

    def _effect_picker(
        self, source: dict | None
    ) -> tuple[QLineEdit, QTreeWidget, dict[str, QTreeWidgetItem]]:
        raise NotImplementedError("ConditionsMixin._effect_picker")

    def _give_effect_conditions(self, target: dict, effect: CustomEffect) -> list[dict]:
        raise NotImplementedError("ConditionsMixin._give_effect_conditions")

    def _summon_owner(self, char: dict) -> dict | None:
        raise NotImplementedError("SummonsMixin._summon_owner")

    def _add_summon_actions(self, menu: QMenu, char: dict):
        raise NotImplementedError("SummonsMixin._add_summon_actions")

    def _pick_summon(self, owner: dict, feature: Feature):
        raise NotImplementedError("SummonsMixin._pick_summon")

    def _summons_die_with(self, owner: dict):
        raise NotImplementedError("SummonsMixin._summons_die_with")

    def _carry_summons_over(self, log_path: Path, definitions: Definitions):
        raise NotImplementedError("SummonsMixin._carry_summons_over")

    def _already_summoned_options(self) -> list[SummonOption]:
        raise NotImplementedError("SummonsMixin._already_summoned_options")

    def _add_already_summoned(self, option: SummonOption):
        raise NotImplementedError("SummonsMixin._add_already_summoned")

    def _spend_slot(self, char: dict, level: int) -> bool:
        raise NotImplementedError("SpellsMixin._spend_slot")

    def _add_initiative_row(self, unit: list[dict]):
        raise NotImplementedError("TurnsMixin._add_initiative_row")

    def _remove_initiative_row(self, char: dict):
        raise NotImplementedError("TurnsMixin._remove_initiative_row")

    def _forget_removed(self, char: dict):
        raise NotImplementedError("SummonsMixin._forget_removed")

    def _roll_into_turn_order(self, char: dict) -> int:
        raise NotImplementedError("TurnsMixin._roll_into_turn_order")

    def _can_set_initiative(self, char: dict) -> bool:
        raise NotImplementedError("TurnsMixin._can_set_initiative")

    def _ask_initiative(self, char: dict):
        raise NotImplementedError("TurnsMixin._ask_initiative")

    def _check_start_button(self):
        raise NotImplementedError("TurnsMixin._check_start_button")

    def _turn_span(self, idx: int) -> tuple[int, int]:
        raise NotImplementedError("TurnsMixin._turn_span")

    def _wild_shape_menu(self, char: dict) -> QMenu | None:
        raise NotImplementedError("WildShapeMixin._wild_shape_menu")

    def _pick_wild_shape_form(self, char: dict):
        raise NotImplementedError("WildShapeMixin._pick_wild_shape_form")

    def _leave_wild_shape(
        self, char: dict, reason: str | None = None, *, ask: bool = True
    ):
        raise NotImplementedError("WildShapeMixin._leave_wild_shape")

    def _can_cast_or_say(self, caster: dict, spell_name: str) -> bool:
        raise NotImplementedError("WildShapeMixin._can_cast_or_say")

    def _con_save_mod(self, char: dict) -> int:
        raise NotImplementedError("DamageMixin._con_save_mod")

    def _apply_panel_settings(self):
        raise NotImplementedError("WindowMixin._apply_panel_settings")

    def _card_right_clicked(self, char: dict, ctrl: bool, shift: bool):
        raise NotImplementedError("CardsMixin._card_right_clicked")

    def _focus_attack_roll_input(self):
        raise NotImplementedError("WindowMixin._focus_attack_roll_input")

    def _focus_damage_input(self):
        raise NotImplementedError("WindowMixin._focus_damage_input")

    def _focus_heal_input(self):
        raise NotImplementedError("WindowMixin._focus_heal_input")

    def _focus_temp_hp_input(self):
        raise NotImplementedError("WindowMixin._focus_temp_hp_input")

    def _refresh_next_button(self):
        raise NotImplementedError("TurnsMixin._refresh_next_button")

    def _refresh_views(self):
        raise NotImplementedError("TurnPanelMixin._refresh_views")

    def _build_view_stack(self, cards: QWidget) -> QStackedWidget:
        raise NotImplementedError("ArenaMixin._build_view_stack")

    def _build_view_toggle(self) -> QPushButton:
        raise NotImplementedError("ArenaMixin._build_view_toggle")

    def _toggle_view(self):
        raise NotImplementedError("ArenaMixin._toggle_view")

    def _show_view(self):
        raise NotImplementedError("ArenaMixin._show_view")

    def _place_on_arena(self):
        raise NotImplementedError("ArenaMixin._place_on_arena")

    def _refresh_arena(self):
        raise NotImplementedError("ArenaMixin._refresh_arena")

    def _distance_note(self, target: dict) -> str:
        raise NotImplementedError("ArenaMixin._distance_note")

    def _start_area_targeting(self, option, what: str = "") -> bool:
        raise NotImplementedError("ArenaMixin._start_area_targeting")

    def _cancel_area_targeting(self) -> bool:
        raise NotImplementedError("ArenaMixin._cancel_area_targeting")

    def _hold_area(self, holder: dict, label: str, effect) -> None:
        raise NotImplementedError("ArenaMixin._hold_area")

    def _area_entered(self, who: str, area: AreaName, when: AreaTiming):
        raise NotImplementedError("ArenaMixin._area_entered")

    def _remind_lasting_areas(self, group: list[dict], ended: list[dict] | None = None):
        raise NotImplementedError("ArenaMixin._remind_lasting_areas")

    def _kept_area_answers(self, firing: Firing) -> bool:
        raise NotImplementedError("ArenaMixin._kept_area_answers")

    def _use_area_prompt(self, prompt: AreaPrompt):
        raise NotImplementedError("ArenaMixin._use_area_prompt")

    def _deselect_area(self) -> bool:
        raise NotImplementedError("ArenaMixin._deselect_area")

    def _map_settings(self) -> ArenaSettings:
        raise NotImplementedError("ArenaMixin._map_settings")

    def _land_fallers(self):
        raise NotImplementedError("ArenaMixin._land_fallers")

    def _show_map_painter(self):
        raise NotImplementedError("MapPainterMixin._show_map_painter")

    def _encounter_map(self, encounter_id: str | None):
        raise NotImplementedError("MapPainterMixin._encounter_map")

    def _scenario(self, name: str | None) -> CombatScenario | None:
        raise NotImplementedError("EncountersMixin._scenario")

    def _scenario_title(self, name: str) -> str:
        raise NotImplementedError("EncountersMixin._scenario_title")

    def _roll_concentration(self, char: dict, dc: int):
        raise NotImplementedError("DamageMixin._roll_concentration")

    @staticmethod
    def _section_header(text: str) -> QLabel:
        raise NotImplementedError("WindowMixin._section_header")

    def _set_targets(self, targets: list[dict]):
        raise NotImplementedError("WindowMixin._set_targets")

    def _settle_concentration(
        self,
        char: dict,
        dc: int,
        kept: bool,
        roll: int | None = None,
        note: str = "",
    ):
        raise NotImplementedError("DamageMixin._settle_concentration")

    def _show_source_damage_type(self, source: dict | None):
        raise NotImplementedError("DamageMixin._show_source_damage_type")

    def _show_typed_damage_type(self, text: str):
        raise NotImplementedError("DamageMixin._show_typed_damage_type")

    def _start_monster_turn(self, char: dict):
        raise NotImplementedError("TurnPanelMixin._start_monster_turn")

    def _start_player_server(self, host: str):
        raise NotImplementedError("TurnPanelMixin._start_player_server")

    def _take_turn_reminders(self):
        raise NotImplementedError("TurnPanelMixin._take_turn_reminders")

    def _turn_triggers(self, turn: list[dict], kind: type):
        raise NotImplementedError("TurnPanelMixin._turn_triggers")

    def _toggle_hidden_from_players(self, char: dict):
        raise NotImplementedError("ConditionsMixin._toggle_hidden_from_players")

    def _toggle_player_view(self):
        raise NotImplementedError("TurnPanelMixin._toggle_player_view")

    def _toggle_saved(self, char: dict):
        raise NotImplementedError("DamageMixin._toggle_saved")

    def _toggle_saved_for_all(self):
        raise NotImplementedError("DamageMixin._toggle_saved_for_all")

    def _upcoming_turns(self) -> list[list[dict]]:
        raise NotImplementedError("TurnsMixin._upcoming_turns")

    def _compute_player_log_stats(self) -> dict[str, dict]:
        raise NotImplementedError("LoggingMixin._compute_player_log_stats")

    def _current_turn_character(self) -> dict | None:
        raise NotImplementedError("LoggingMixin._current_turn_character")

    def _current_turn_group(self) -> list[dict]:
        raise NotImplementedError("TurnsMixin._current_turn_group")

    def _current_turn_name(self) -> str | None:
        raise NotImplementedError("LoggingMixin._current_turn_name")

    def _end_concentration_spells(self, char: dict, reason: str = "concentration lost"):
        raise NotImplementedError("SpellsMixin._end_concentration_spells")

    def _feature_condition_tooltip(self, char: dict, feature) -> str:
        raise NotImplementedError("FeaturesMixin._feature_condition_tooltip")

    def _find_character_by_name(self, name: str) -> dict | None:
        raise NotImplementedError("LoggingMixin._find_character_by_name")

    @staticmethod
    def _hp_not_set(char: dict) -> bool:
        raise NotImplementedError("TurnsMixin._hp_not_set")

    def _load_log_from_path(self, path: str, scenario: CombatScenario | None = None):
        raise NotImplementedError("LoggingMixin._load_log_from_path")

    def _log_event(
        self,
        text: str,
        note_turn: bool = True,
        character: str | None = None,
        action=None,
        value=None,
        public: bool = True,
    ) -> bool:
        raise NotImplementedError("LoggingMixin._log_event")

    def _follow_turn_with_source(self):
        raise NotImplementedError("TurnsMixin._follow_turn_with_source")

    def _on_turn_changed(self):
        raise NotImplementedError("TurnsMixin._on_turn_changed")

    def _log_status_text(self) -> str:
        raise NotImplementedError("LoggingMixin._log_status_text")

    @staticmethod
    def _make_divider() -> QFrame:
        raise NotImplementedError("WindowMixin._make_divider")

    def _previous_turn(self):
        raise NotImplementedError("TurnsMixin._previous_turn")

    def _rebuild_card(self, char: dict):
        raise NotImplementedError("CardsMixin._rebuild_card")

    def _rebuild_cards(self):
        raise NotImplementedError("CardsMixin._rebuild_cards")

    def _refresh_cards(self):
        raise NotImplementedError("CardsMixin._refresh_cards")

    def _refresh_initiative_tracker(self):
        raise NotImplementedError("TurnsMixin._refresh_initiative_tracker")

    def _refresh_rest_buttons(self):
        raise NotImplementedError("RestsMixin._refresh_rest_buttons")

    def _long_rest(self):
        raise NotImplementedError("RestsMixin._long_rest")

    def _short_rest(self):
        raise NotImplementedError("RestsMixin._short_rest")

    def _rebuild_players_from_log(self):
        raise NotImplementedError("LoggingMixin._rebuild_players_from_log")

    def _refresh_turn(self):
        raise NotImplementedError("TurnsMixin._refresh_turn")

    def _refresh_selected_card(self):
        raise NotImplementedError("CardsMixin._refresh_selected_card")

    def _regain_spell_slot(self):
        raise NotImplementedError("SpellsMixin._regain_spell_slot")

    def _remove_action_use(self, action_type: ActionCost):
        raise NotImplementedError("ConditionsMixin._remove_action_use")

    def _remove_active_feature(self, char: dict, entry: dict):
        raise NotImplementedError("FeaturesMixin._remove_active_feature")

    def _remove_active_spell(self, char: dict, entry: dict):
        raise NotImplementedError("SpellsMixin._remove_active_spell")

    def _remove_condition(self):
        raise NotImplementedError("ConditionsMixin._remove_condition")

    def _remove_condition_from(self, char: dict, cond: str, source: dict | None = None):
        raise NotImplementedError("ConditionsMixin._remove_condition_from")

    def _remove_all_conditions_from(self, char: dict, source: dict | None = None):
        raise NotImplementedError("ConditionsMixin._remove_all_conditions_from")

    def _remove_visibility(self):
        raise NotImplementedError("ConditionsMixin._remove_visibility")

    def _reset_player_timer(self):
        raise NotImplementedError("TimerMixin._reset_player_timer")

    def _revive(self, char: dict):
        raise NotImplementedError("DamageMixin._revive")

    def _roll_d20(self):
        raise NotImplementedError("RollsMixin._roll_d20")

    def _select_character(self, char: dict):
        raise NotImplementedError("WindowMixin._select_character")

    def _select_target_character(
        self, char: dict, ctrl: bool = False, shift: bool = False
    ):
        raise NotImplementedError("WindowMixin._select_target_character")

    def _shortcut_add_concentration(self):
        raise NotImplementedError("ConditionsMixin._shortcut_add_concentration")

    def _shortcut_clear_target_conditions(self):
        raise NotImplementedError("ConditionsMixin._shortcut_clear_target_conditions")

    def _shortcut_next_turn(self):
        raise NotImplementedError("TurnsMixin._shortcut_next_turn")

    def _shortcut_previous_turn(self):
        raise NotImplementedError("TurnsMixin._shortcut_previous_turn")

    def _shortcut_remove_concentration(self):
        raise NotImplementedError("ConditionsMixin._shortcut_remove_concentration")

    def _show_add_combatant_dialog(self):
        raise NotImplementedError("DialogsMixin._show_add_combatant_dialog")

    def _show_condition_info(self, condition_name: str):
        raise NotImplementedError("DialogsMixin._show_condition_info")

    def _show_custom_condition_dialog(
        self, pick: str = "", cost: ActionCost | None = None, kept_area: str = ""
    ):
        raise NotImplementedError("ConditionsMixin._show_custom_condition_dialog")

    def _show_current_log(self):
        raise NotImplementedError("LoggingMixin._show_current_log")

    def _end_encounter(self):
        raise NotImplementedError("EncountersMixin._end_encounter")

    def _show_load_encounter_dialog(self):
        raise NotImplementedError("EncountersMixin._show_load_encounter_dialog")

    def _show_more_info(self):
        raise NotImplementedError("DialogsMixin._show_more_info")

    def _show_player_log(self):
        raise NotImplementedError("LoggingMixin._show_player_log")

    def _show_rule_popup(self, title: str, heading: str, body: str):
        raise NotImplementedError("DialogsMixin._show_rule_popup")

    def _show_rules(self):
        raise NotImplementedError("DialogsMixin._show_rules")

    def _show_player_link_dialog(self):
        raise NotImplementedError("DialogsMixin._show_player_link_dialog")

    def _show_settings_dialog(self):
        raise NotImplementedError("DialogsMixin._show_settings_dialog")

    def _show_status(self, text: str):
        raise NotImplementedError("WindowMixin._show_status")

    def _show_statistics(self):
        raise NotImplementedError("DialogsMixin._show_statistics")

    def _show_visibility_info(self, visibility_name: str):
        raise NotImplementedError("DialogsMixin._show_visibility_info")

    def _save_fight_state(self):
        raise NotImplementedError("LoggingMixin._save_fight_state")

    def _read_log(self) -> dict:
        raise NotImplementedError("LoggingMixin._read_log")

    def _public_log(self) -> list[dict]:
        raise NotImplementedError("LoggingMixin._public_log")

    def _set_party(self, names: list[str] | None):
        raise NotImplementedError("LoggingMixin._set_party")

    def _show_party_view(self):
        raise NotImplementedError("EncountersMixin._show_party_view")

    def _start_between_encounters(self):
        raise NotImplementedError("EncountersMixin._start_between_encounters")

    def _use_between_encounters_log(self) -> dict | None:
        raise NotImplementedError("LoggingMixin._use_between_encounters_log")

    def _nothing_logged_here(self) -> bool:
        raise NotImplementedError("WindowMixin._nothing_logged_here")

    def _build_party_view(self) -> QWidget:
        raise NotImplementedError("EncountersMixin._build_party_view")

    def _use_log_file(self, path: Path | None):
        raise NotImplementedError("LoggingMixin._use_log_file")

    def _write_log(self, data: dict):
        raise NotImplementedError("LoggingMixin._write_log")

    def _write_player_log(self):
        raise NotImplementedError("LoggingMixin._write_player_log")

    def _switch_to_combat(self):
        raise NotImplementedError("TurnsMixin._switch_to_combat")

    def _start_player_timer(self):
        raise NotImplementedError("TimerMixin._start_player_timer")

    def _switch_to_initiative(self):
        raise NotImplementedError("TurnsMixin._switch_to_initiative")

    def _tick_active_features(self):
        raise NotImplementedError("FeaturesMixin._tick_active_features")

    def _tick_active_spells(self, started: list[dict], new_round: bool):
        raise NotImplementedError("SpellsMixin._tick_active_spells")

    def _tick_effect_durations(
        self, ended: list[dict], started: list[dict], new_round: bool
    ):
        raise NotImplementedError("ConditionsMixin._tick_effect_durations")

    def _undo_last(self):
        raise NotImplementedError("LoggingMixin._undo_last")

    def _update_target_label(self):
        raise NotImplementedError("WindowMixin._update_target_label")

    def _visibility_rule(self, visibility_name: str) -> Rule | None:
        raise NotImplementedError("DialogsMixin._visibility_rule")
