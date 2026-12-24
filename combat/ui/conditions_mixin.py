"""Conditions mixin for CombatAppQt."""

from dataclasses import replace
from html import escape

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QHeaderView,
    QLineEdit,
    QTreeWidget,
    QTreeWidgetItem,
)

from combat.turns import ActionCost, Phase
from combat.statuses import CombatStatus
from combat.lasting_effects.active_effects import (
    DurationRequest,
    active_effects,
    drop_repeat_save,
    repeat_saves,
    tick,
)
from combat.lasting_effects.outcomes import FailedSaveOutcome, TriggerOutcome
from combat.lasting_effects.triggers import outcome_firings
from combat.fight.apply import EffectApplied, apply_effect
from combat.fight.effect_saves import save_against_effect
from combat.fight.picker.effect_options import COLLAPSED_CATEGORIES, effect_options
from combat.fight.picker.trigger_rows import triggered_rows
from combat.fight.effects_given import (
    add_custom_condition,
    give_badge_modifiers,
    give_effect_condition,
    give_effect_conditions,
)
from combat.fight.picked import option_duration, picked_effect
from combat.fight.resources import effect_lacks
from combat.fight.saves import CustomEffect, EffectOption, roll_effect_save
from combat.fight.cascade import (
    add_condition,
    keep_hit_points_in_maximum,
    remove_condition,
    spend_action,
)
from combat.fight.repeat_saves import escalates, reminder, roll_repeat
from combat.fight.step import Step

from .state import CombatWindowState
from .steps import run_step, show_step
from .tree_filter import filter_category_tree
from .undo import undoable
from .use_cast.dialog import UseCastDialog
from .use_cast.texts import SUMMARY_COLOR, where_from
from .window_apply_hooks import WindowApplyHooks


def hit_rider(option: EffectOption) -> CustomEffect | None:
    """What a hit with `option` gives the target beside its damage (Molten
    Strike's Prone), as the Custom Effect dialog would, with no damage of its
    own: for a monster's action button, whose damage goes through the Damage
    field (DI-082). None when the row gives nothing."""
    if not option.condition:
        return None
    return CustomEffect(
        name=option.name,
        condition=option.condition,
        duration=option_duration(option),
        pick=option,
    )


_SUMMARY_WIDTH = 150  # a picker row's numbers ("+6  1d8 + 4 Slashing")
# A row the source is out of (spent, too few legendary actions left).
_UNAVAILABLE_COLOR = "#6a6a7a"


def _option_tooltip(option: EffectOption) -> str:
    """A picker row's tooltip: what the row says, then its rules text. Rich
    text, so Qt wraps it."""
    text = escape(option.tooltip, quote=False).replace("\n", "<br>")
    where = where_from(option)
    source = f"<i>{where}</i><br>" if where else ""
    return f"<b>{escape(option.row_text, quote=False)}</b><br>{source}{text}"


class ConditionsMixin(CombatWindowState):
    """Mixin for condition and visibility management."""

    @undoable
    def _add_condition_to(
        self,
        char: dict,
        cond: str,
        source: dict | None = None,
        *,
        counted: bool = True,
    ):
        """char gets `cond` from `source`, logged, and what that sets off:
        combat/fight/cascade.py's add_condition."""
        run_step(self, add_condition, char, cond, source, counted=counted)

    def _give_badge_modifiers(
        self,
        char: dict,
        name: str,
        modifiers,
        *,
        levels_up: int = 0,
        source: dict | None = None,
        rolled_maximum: int | None = None,
    ):
        """char's badge `name` gives `modifiers` while it's on:
        combat/fight/effects_given.py's give_badge_modifiers."""
        run_step(
            self,
            give_badge_modifiers,
            char,
            name,
            modifiers,
            levels_up=levels_up,
            source=source,
            rolled_maximum=rolled_maximum,
        )

    def _keep_hit_points_in_maximum(self, char: dict, reason: str):
        """char has no more Hit Points than its maximum, now that `reason`
        changed it: cascade.py's keep_hit_points_in_maximum."""
        run_step(self, keep_hit_points_in_maximum, char, reason)

    @undoable
    def _remove_condition_from(self, char: dict, cond: str, source: dict | None = None):
        """char loses `cond`, logged, and what that sets off:
        combat/fight/cascade.py's remove_condition."""
        run_step(self, remove_condition, char, cond, source)

    @undoable
    def _add_condition(self):
        """Add the selected condition to every target, attributed to the source
        (mirrors Damage/Heal/Temp HP's source → target model)."""
        if not self.target_characters:
            self._show_status("Nothing applied: right-click a card to pick a target.")
            return
        source = self.selected_character or self._current_turn_character()
        cond = self.condition_combo.currentText()
        for target in list(self.target_characters):
            self._add_condition_to(target, cond, source=source)

    @undoable
    def _remove_condition(self):
        if not self.target_characters:
            self._show_status("Nothing removed: right-click a card to pick a target.")
            return
        source = self.selected_character or self._current_turn_character()
        cond = self.condition_combo.currentText()
        if not any(cond in t["conditions"] for t in self.target_characters):
            self._show_status(f"Nothing removed: no target has {cond}.")
            return
        for target in list(self.target_characters):
            self._remove_condition_from(target, cond, source=source)

    @undoable
    def _add_custom_condition(
        self,
        cond: str,
        duration: DurationRequest | None = None,
        notes: str = "",
        targets: list[dict] | None = None,
    ):
        """Give every target (or those of `targets`) `cond`, attributed to
        the source: effects_given.py's add_custom_condition."""
        targets = self.target_characters if targets is None else targets
        source = self.selected_character or self._current_turn_character()
        run_step(self, add_custom_condition, cond, duration, notes, targets, source)

    def _tick_effect_durations(
        self, ended: list[dict], started: list[dict], new_round: bool
    ):
        """Count the effects' durations down as the turn passes from `ended`
        to `started` (`new_round` when that begins a round), ending each one
        whose time or turns run out."""
        ended_names = {c["name"] for c in ended}
        started_names = {c["name"] for c in started}
        in_order = {c["name"] for c in self.initiative_order}
        for char in self.characters:
            effects = active_effects(char)
            if not any(e["duration"] is not None for e in effects):
                continue
            for effect in list(effects):
                duration = effect["duration"]
                if duration is None:
                    continue
                if tick(duration, ended_names, started_names, new_round, in_order):
                    self._log_event(
                        f"{char['name']}'s {effect['name']} expires",
                        note_turn=False,
                        character=char["name"],
                    )
                    self._remove_condition_from(char, effect["name"])
            self._rebuild_card(char)

    def _custom_condition_suggestions(self) -> list[str]:
        """What the Custom Condition dialog's name box offers: the rules
        conditions, then everything else a combatant has right now."""
        others = {
            cond
            for char in self.characters
            for cond in char.get("conditions", [])
            if cond not in self.conditions
        }
        return list(self.conditions) + sorted(others)

    @undoable
    def _apply_custom_effect(self, effect: CustomEffect):
        """Apply a Custom dialog effect to every living target
        (_apply_effect_to_targets), then ask about what its hits trigger
        (Hill's Tumble), in the same undo step. A pick that goes on its user
        (Second Wind: targets_self) goes on the source alone, whoever is
        targeted; the targets stay as they were."""
        owner = self.selected_character or self._current_turn_character()
        if effect.pick is not None and effect.pick.targets_self and owner is not None:
            targets, saved_targets = self.target_characters, self._saved_targets
            self.target_characters, self._saved_targets = [owner], []
            try:
                with self._one_trigger_prompt():
                    self._apply_effect_to_targets(effect)
            finally:
                self.target_characters, self._saved_targets = targets, saved_targets
                self._update_target_label()
            return
        with self._one_trigger_prompt():
            self._apply_effect_to_targets(effect)

    def _apply_effect_to_targets(self, effect: CustomEffect):
        """Apply a Custom dialog effect to every living target: combat/fight/
        apply.py's apply_effect, from the selected card (else whose turn it
        is), paid for by the selected card, with the targets marked ½ Saved
        counted as saved. Then the end of the Apply is drawn
        (_show_applied)."""
        step = Step(self.fight, self.logger, self.asker)
        applied = apply_effect(
            step,
            effect,
            list(self.target_characters),
            source=self.selected_character or self._current_turn_character(),
            caster=self.selected_character,
            saved_targets=list(self._saved_targets),
            hooks=WindowApplyHooks(self, step),
        )
        show_step(self, step.result)
        if applied is not None:
            self._show_applied(effect, applied)

    def _show_applied(self, effect: CustomEffect, applied: EffectApplied):
        """The end of an Apply: the ½ Saved marks gone, the targets' cards
        redrawn, the fight state saved, how it went in the turn column, and
        the attack rolls' and the push's lines on the status line."""
        self._saved_targets = []
        self._update_target_label()
        for target in self.target_characters:
            self._rebuild_card(target)
        self._save_fight_state()
        self._show_effect_summary(effect, applied.rolls)
        if applied.pushed:
            self._refresh_views()  # the tokens where they were pushed to
        elif applied.used_monster_action:
            self._refresh_views()  # the turn column's button shows it spent
        if applied.attacks or applied.pushed:  # last, as logging clears it
            attacks = "; ".join(applied.attacks)
            self._show_status(" ".join(filter(None, [attacks, *applied.pushed])))

    @undoable
    def _apply_custom_effects(self, effects: list[CustomEffect]):
        """Several Custom dialog effects as one step (the rays of one
        Scorching Ray): undone together, and what their hits trigger asked
        about once (Q41)."""
        with self._one_trigger_prompt():
            for effect in effects:
                self._apply_custom_effect(effect)

    def _apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None = None,
        ticked: tuple[int, ...] = (),
    ) -> bool:
        """Use one picker row of owner's on target, as picking it in the
        Custom Effect dialog and applying it as it's filled in would: what
        it costs (a use, logged), its roll, damage and conditions. What a
        hit triggers comes this way (TurnPanelMixin._use_trigger), with the
        hit it `answers` (picked.py: a Critical Hit's dice twice), and the
        conditional damage `ticked` for target in the trigger pop-up. Returns
        whether it was applied: not if owner is out of what it spends (no
        uses left, the action used), which the caller says."""
        effect = picked_effect(
            option, self._custom_save, answers, owner, ticked=ticked, target=target
        )
        if effect is None or any(self._effect_lacks(owner, effect)):
            return False
        if option.note:
            # No dialog shows its note, so what it gives carries it (a
            # grapple's escape DC).
            effect = replace(effect, notes=option.note)
        source, targets = self.selected_character, self.target_characters
        saved_targets = self._saved_targets
        self.selected_character, self.target_characters = owner, [target]
        self._saved_targets = []
        try:
            self._apply_custom_effect(effect)
        finally:
            self.selected_character, self.target_characters = source, targets
            self._saved_targets = saved_targets
            self._update_target_label()
        return True

    def _effect_lacks(self, caster: dict, effect: CustomEffect) -> list[str | None]:
        """What caster is out of that the effect spends: resources.py's
        effect_lacks."""
        return effect_lacks(self.phase, caster, effect)

    def _effect_picker(
        self, source: dict | None
    ) -> tuple[QLineEdit, QTreeWidget, dict[str, QTreeWidgetItem]]:
        """The Custom Effect dialog's search box and list of what the source
        can use (effect_options), by category: a row's name, then its numbers.
        What the source is out of now is greyed out, but can still be
        picked: applying it asks first (_go_ahead_anyway)."""
        search_box = QLineEdit()
        search_box.setObjectName("effectSearch")
        search_box.setPlaceholderText("Search attacks, spells, features…")
        search_box.setClearButtonEnabled(True)
        search_box.setToolTip(
            "Type part of a name. ↑/↓ move through the list, Enter picks the"
            " top match and Enter again applies it. Esc empties the search."
        )
        tree = QTreeWidget()
        tree.setObjectName("effectOptions")
        tree.setHeaderHidden(True)
        tree.setColumnCount(2)
        tree.setUniformRowHeights(True)
        tree.setTextElideMode(Qt.TextElideMode.ElideRight)
        header = tree.header()
        assert header is not None  # a tree always has one
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        tree.setColumnWidth(1, _SUMMARY_WIDTH)
        summary_color = QColor(SUMMARY_COLOR)
        unavailable_color = QColor(_UNAVAILABLE_COLOR)
        category_items: dict[str, QTreeWidgetItem] = {}
        for title, options in effect_options(source, self._all_spells()):
            category = QTreeWidgetItem([title])
            category.setFirstColumnSpanned(True)
            tree.addTopLevelItem(category)
            category_items[title] = category
            for option in options:
                item = QTreeWidgetItem([option.row_name or option.name, option.summary])
                item.setData(0, Qt.ItemDataRole.UserRole, option)
                tooltip = _option_tooltip(option)
                item.setToolTip(0, tooltip)
                item.setToolTip(1, tooltip)
                if option.is_unavailable:
                    # Still the GM's to pick: applying it asks first.
                    item.setForeground(0, unavailable_color)
                    item.setForeground(1, unavailable_color)
                else:
                    item.setForeground(1, summary_color)
                category.addChild(item)
            category.setExpanded(title not in COLLAPSED_CATEGORIES)

        def apply_filter(query: str):
            filter_category_tree(
                category_items,
                query.strip().lower(),
                lambda option, typed: typed in option.name.lower(),
            )

        search_box.textChanged.connect(apply_filter)
        return search_box, tree, category_items

    def _give_effect_conditions(self, target: dict, effect: CustomEffect) -> list[dict]:
        """Give target what of effect lands: effects_given.py's
        give_effect_conditions."""
        source = self.selected_character or self._current_turn_character()
        return run_step(self, give_effect_conditions, target, effect, source)

    def _give_effect_condition(
        self, target: dict, effect: CustomEffect, condition: str
    ) -> bool:
        """Give target one of the effect's conditions: effects_given.py's
        give_effect_condition."""
        source = self.selected_character or self._current_turn_character()
        return run_step(self, give_effect_condition, target, effect, condition, source)

    def _roll_effect_save(
        self, target: dict, effect: CustomEffect, source: dict | None = None
    ) -> bool:
        """Target's save against the effect, logged: combat/fight/
        effect_saves.py's save_against_effect."""
        step = Step(self.fight, self.logger, self.asker)
        hooks = WindowApplyHooks(self, step)
        saved = save_against_effect(step, target, effect, source, hooks)
        show_step(self, step.result)
        return saved

    def _reroll_failed_save(
        self, failed: FailedSaveOutcome, effect: CustomEffect
    ) -> bool:
        """Ask the creature that failed a save rolled here about its FAILS_SAVE
        rows (Indomitable), now, in a pop-up of its own; one applied spends its
        use, and the save is rolled again with its bonus, which it must keep.
        Returns whether the new roll succeeds. With the setting ask_triggers
        off, it's a turn-column button instead, and the save stays failed."""
        found, spent = outcome_firings([failed], triggered_rows)
        found = [f for f in found if f.row.reroll_save is not None]
        if not found:
            return False
        if not self.settings.ask_triggers:
            self._hit_prompts = (*self._hit_prompts, *found)
            self._refresh_turn_prompts()
            return False
        status = self._status_label.text()
        notes = list(spent)
        applied = self._answer_firings(found[:1], notes)
        success = False
        for firing, at_table in applied:
            bonus = firing.row.reroll_save or 0
            plus = f" + {bonus}" if bonus else ""
            if at_table is not None:
                # The new total as rolled at the table, the bonus in it.
                total, how = at_table, f"{at_table}, rolled at the table"
            else:
                again = roll_effect_save(failed.char, effect)
                if again.total is None:
                    continue
                total = again.total + bonus
                how = f"{again.total}{plus} = {total}"
            success = total >= failed.dc
            verb = "makes" if success else "fails"
            self._log_event(
                f"{failed.char['name']} rerolls the save with {firing.row.name}:"
                f" {how}, {verb} it",
                character=failed.char["name"],
            )
        self._show_status("; ".join(part for part in (status, *notes) if part))
        return success

    def _end_of_turn_saves(self, char: dict, escalating: bool = False):
        """As char's turn ends, the saves that could end a condition on it
        (combat/fight/repeat_saves.py). A monster rolls, keeping the roll if
        the turn is undone and passed again; a player rolls at the table, so
        they get a reminder, as a monster does with the setting
        monsters_roll_turn_dice off. `escalating`: only the saves whose
        failure gives more (Sleep's), made before what they're against runs
        out at this turn's end; otherwise only the others."""
        if self._char_death_state(char) == "dead":
            return
        for effect in list(repeat_saves(char)):
            condition = effect["name"]
            if condition not in char["conditions"]:
                drop_repeat_save(char, condition)
                continue
            entry = effect["repeat_save"]
            if entry is None or escalates(effect) != escalating:
                continue  # dropped by an earlier save this turn, or not now
            if char.get("_is_player") or not self.settings.monsters_roll_turn_dice:
                self._turn_start_notes.append(reminder(char, effect))
                continue
            rolls = char.setdefault("_repeat_rolls", {})
            key = (
                self.round_number,
                self.current_turn_idx,
                condition,
                entry["ability"],
            )
            line, rolls[key] = run_step(self, roll_repeat, char, effect, rolls.get(key))
            self._turn_start_notes.append(line)

    def _show_effect_summary(self, effect: CustomEffect, results: tuple[bool, ...]):
        """Say how it went in the turn column; the log has each target's roll."""
        words = [effect.name] if effect.name else []
        if effect.attack_bonus is not None:
            hits = sum(results)
            words.append(f"Attack: {hits} hit, {len(results) - hits} missed")
        if effect.ability is not None:
            saved = sum(results)
            words.append(
                f"DC {effect.dc} {effect.ability.short_name}: {saved} saved,"
                f" {len(results) - saved} failed"
            )
        words += [f"{amount} {damage_type}" for amount, damage_type in effect.damage]
        if effect.healing:
            words.append(f"heals {effect.healing}")
        if effect.temp_hp:
            words.append(f"{effect.temp_hp} temp HP")
        if effect.condition:
            words.append(effect.condition)
        if effect.pick is not None and effect.pick.ends_conditions:
            words.append(f"ends {' or '.join(effect.pick.ends_conditions)}")
        self._action_result_label.setText(" · ".join(words))
        self._action_result_label.setToolTip("")

    def _show_custom_condition_dialog(
        self, pick: str = "", cost: ActionCost | None = None, kept_area: str = ""
    ):
        """Set up an effect on every target (see _apply_custom_effect): what
        it costs the source, a saving throw or an attack roll, damage, and a
        condition with its duration and a note. What the source can use is
        listed on the left, and a pick fills in the form. `pick` names a row
        to start with picked (a trigger's prompt: "Spirit Guardians:
        damage"). `cost`, if given, is what using it costs whatever row is
        picked (an Opportunity Attack's Reaction). An area just aimed on the
        map for it (ArenaMixin's _aimed_area) is offered to keep on the map,
        and kept, it can be applied with no targets (Moonbeam put on empty
        ground). `kept_area`, the key of an area kept on the map, makes it
        that area acting again (its turn-column prompt, arena step 24): it
        costs nothing, as its cast was spent, its damage is at the slot it
        was cast with, the map's cover is counted from where it was aimed,
        and a condition it gives is held by its concentration.

        It opens with or without targets: a box per target at the top,
        prefilled with the targets picked on the cards or the map, picks
        anyone, + adds a box (up to what the pick may target) and × takes one
        away. A pick that needs a target says "Target: missing" while it has
        none, and Apply makes the boxes' picks the targets."""
        UseCastDialog(self).run(pick, cost, kept_area)

    @undoable
    def _shortcut_add_concentration(self):
        """Keyboard shortcut 'C': the source starts Concentrating. Self-applied —
        a caster is always the source of their own concentration."""
        if not self.selected_character:
            self._show_status("Nothing applied: left-click a card to pick a source.")
            return
        self._add_condition_to(
            self.selected_character,
            CombatStatus.CONCENTRATING.value,
            source=self.selected_character,
        )

    @undoable
    def _shortcut_remove_concentration(self):
        """Keyboard shortcut 'Ctrl+C': remove Concentrating from the source."""
        if not self.selected_character:
            self._show_status("Nothing removed: left-click a card to pick a source.")
            return
        self._remove_condition_from(
            self.selected_character,
            CombatStatus.CONCENTRATING.value,
            source=self.selected_character,
        )

    @undoable
    def _shortcut_clear_target_conditions(self):
        """Keyboard shortcut 'Ctrl+Shift+C': remove every condition from every target."""
        if not self.target_characters:
            self._show_status("Nothing removed: right-click a card to pick a target.")
            return
        for target in list(self.target_characters):
            for cond in list(target.get("conditions", [])):
                self._remove_condition_from(target, cond)

    @undoable
    def _add_action_use(
        self, action_type: ActionCost, char: dict | None = None, *, ask: bool = True
    ):
        """Log a use of Action/Bonus Action/Reaction for char (the source if
        None), this round. Tallies reset when it becomes that combatant's turn
        again (see _advance_turn). When char has used it already this round,
        the GM is asked whether to log it anyway, unless the caller asked
        already, along with the rest of what it costs (ask=False).
        """
        if self.phase == Phase.PARTY:
            return  # between encounters there are no turns to spend them in
        char = char or self.selected_character
        if not char:
            self._show_status("Nothing logged: left-click a card to pick a source.")
            return
        if ask and not self._go_ahead_anyway(
            char,
            f"Log another {action_type}",
            [self._action_lack(char, action_type)],
        ):
            return
        # A spent Reaction's other Opportunity Attack buttons go (arena step
        # 23), and the selected card shows what's left: steps.py's show_step.
        run_step(self, spend_action, char, action_type)

    @undoable
    def _remove_action_use(self, action_type: ActionCost):
        """Correct a mis-logged Action/Bonus Action/Reaction use for the source."""
        if not self.selected_character:
            self._show_status("Nothing logged: left-click a card to pick a source.")
            return
        counts = self.selected_character.setdefault("action_uses", {})
        name = self.selected_character["name"]
        if counts.get(action_type, 0) <= 0:
            self._show_status(f"Nothing refunded: {name} has no {action_type} logged.")
        else:
            counts[action_type] -= 1
            self._log_event(
                f"{self.selected_character['name']} refunds {action_type}",
                character=self.selected_character["name"],
            )
            self._refresh_selected_card()

    @undoable
    def _add_visibility(self):
        if not self.selected_character:
            self._show_status("Nothing applied: left-click a card to pick a source.")
            return
        vis = self.visibility_combo.currentText()
        visibility_states = self.selected_character.get("visibility_states", [])
        if vis not in visibility_states:
            visibility_states.append(vis)
            self._log_event(
                f"{self.selected_character['name']} gains {vis}",
                character=self.selected_character["name"],
                value={"condition": vis},
            )
            self._refresh_selected_card()

    @undoable
    def _remove_visibility(self):
        if not self.selected_character:
            self._show_status("Nothing removed: left-click a card to pick a source.")
            return
        vis = self.visibility_combo.currentText()
        visibility_states = self.selected_character.get("visibility_states", [])
        if vis in visibility_states:
            visibility_states.remove(vis)
            self._log_event(
                f"{self.selected_character['name']} loses {vis}",
                character=self.selected_character["name"],
                value={"condition": vis},
            )
            self._refresh_selected_card()

    @undoable
    def _toggle_hidden_from_players(self, char: dict):
        """Take a monster off the players' screen, or reveal it there, as when
        it joins the fight. The line is logged after the change, so hiding it
        stays the GM's and its appearance is the players' too."""
        if char.pop("hidden_from_players", False):
            text = f"{char['name']} appears"
        else:
            char["hidden_from_players"] = True
            text = f"{char['name']} is hidden from the players"
        self._log_event(text, character=char["name"])
        self._rebuild_card(char)
