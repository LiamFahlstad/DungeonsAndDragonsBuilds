"""Summons mixin for CombatAppQt: a player's summons (the dict side is
combat/fight/summoning.py, the questions a fight asks of them and the carry-over
combat/fight/summons.py) being summoned, dismissed, dying with their owner, coming
back in the next encounter as they were, and joining a fight already summoned.

A summon is made when its owner summons it: from Enable Feature (Drake
Companion, Reanimated Companion) or from the owner's or the summon's card
menu, which also offers the choices made when it's summoned (a drake's
Draconic Essence). It's paid for with the first of its SummonSpec's costs the
owner can pay (cost_options: the feature's use, else their lowest spell slot);
the card menu's "using..." entry pays another way. It spends the feature's
Action too, and the summon comes out at full Hit Points right after its owner
in the turn order, or, rolling its own initiative (SummonTurn.OWN_INITIATIVE),
where its roll puts it (a row of its own on the initiative screen, rolled with
the monsters). With as many out as its feature allows, summoning another
replaces the oldest (a drake) or isn't possible (a Reanimated Companion:
greyed out). The summon's card menu also dismisses it. Its menu entries
are labelled by its SummonSpec ("Summon Dancing Item"), one for each spec of a
source that has several. One that vanishes at 0 Hit Points (a drake) leaves
the fight then (combat/fight/summons.py's vanish_at_zero_hp); one that dies
(a Reanimated Companion) stays, dead.

The feature's use and the slot are logged with their own actions, so the
player log's replay spends them for the rest of the day too; the summon
itself is logged as Action.SUMMON, and dismissing or replacing one as
Action.DISMISS (with "reason": "0 hp" for one that vanished), which the next
encounter's carry-over reads: one dismissed or vanished isn't brought back. A summon carried over keeps the card it was built with
(only summoning it again rebuilds it from the owner's sheet).

Add Combatant's "Already summoned..." adds one made before the fight (any of
the party's, with its choice) at full Hit Points, spending nothing.
"""

from pathlib import Path

from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QMenu

from combat.arena.placement import place_summons
from combat.logged_actions import Action
from combat.turns import Phase
from combat.fight.summoning import (
    FeatureSummoner,
    SummonOption,
    SummonPayment,
    Summoner,
    choice_of,
    cost_options,
    create,
    feature_summons,
    follows_owner,
    is_out,
    owner_name,
    place_after_owners,
    summon_event,
    summoning_cast,
)
from engine.character.character import Character
from engine.features.feature import Feature
from engine.spells.summons import OnZeroHp, SummonContext, SummonSpec

from combat.fight.picker.costs import PactSlot, feature_action_cost
from combat.fight.summons import (
    already_summoned_options,
    carry_summons_over,
    owner_summons,
    remove_from_fight,
    room_for,
    same_summons,
    summon_owner,
    summon_source,
    summons_die_with,
)
from .state import CombatWindowState
from .steps import run_step
from combat.fight.rebuild import Definitions
from combat.fight.stats import _default_stats
from .styles import QSS
from .undo import undoable


class SummonsMixin(CombatWindowState):
    """Mixin for players' summons."""

    def _summon_owner(self, char: dict) -> dict | None:
        return summon_owner(self.fight, char)

    def _owner_summons(self, owner: dict) -> list[dict]:
        return owner_summons(self.fight, owner)

    def _summon_source(
        self, summon: dict
    ) -> tuple[dict, Character, Summoner, SummonSpec] | None:
        return summon_source(self.fight, summon)

    @staticmethod
    def _payments(
        owner: dict, feature: Feature, spec: SummonSpec
    ) -> list[SummonPayment]:
        """How owner can pay for spec now, cheapest (the default) first."""
        return cost_options(owner, owner["_stat_block"], feature, spec)

    def _pay_for_summon(self, owner: dict, payment: SummonPayment):
        """Spend `payment` (logged with its own action, so the replay spends
        it too). A slot isn't a use of the feature: the replay would count it
        as one."""
        if payment.feature_use is not None:
            self._count_feature_use(owner, payment.feature_use, counts_uses=True)
        elif payment.slot_level is not None:
            level = payment.slot_level
            self._spend_slot(owner, PactSlot(level) if payment.pact else level)

    def _add_summon_actions(self, menu: QMenu, char: dict):
        """On a summon's card, or its owner's: summon it (again), with a
        choice (Draconic Essence) when the feature has them, the current one
        checked; and on a summon's card, dismiss it. A spell's summon is
        summoned again by casting the spell, so its card only dismisses it."""
        if owner_name(char) is not None:
            found = self._summon_source(char)
            entries = []
            if found is not None:
                owner, sheet, summoner, spec = found
                if isinstance(summoner, FeatureSummoner):
                    feature = summoner.feature
                    entries = [(owner, sheet, feature, spec, choice_of(char))]
        elif char.get("_is_player") and isinstance(char.get("_stat_block"), Character):
            sheet = char["_stat_block"]
            entries = []
            for source in feature_summons(sheet):
                feature, spec = source.feature, source.spec
                out = [
                    c
                    for c in same_summons(
                        self.fight, char, source.origin.summoner, spec
                    )
                    if is_out(c)
                ]
                current = choice_of(out[-1]) if out else None
                entries.append((char, sheet, feature, spec, current))
        else:
            return
        for owner, sheet, feature, spec, current in entries:
            menu.addSeparator()
            self._add_spec_summon_actions(menu, owner, sheet, feature, spec, current)
        if owner_name(char) is not None:
            if not entries:
                menu.addSeparator()
            menu.addAction("Dismiss", lambda _=False, c=char: self._dismiss_summon(c))

    def _add_spec_summon_actions(
        self,
        menu: QMenu,
        owner: dict,
        sheet: Character,
        feature: Feature,
        spec: SummonSpec,
        current: str | None,
    ):
        """menu's entry that summons spec, paid the cheapest way (a submenu
        of its choices, `current` checked), and, when owner can pay another
        way too, a "using..." submenu of those; greyed out while one is out
        that it can't make another beside. When owner can't pay for it, the
        entry says so, and _summon asks whether to summon it anyway."""
        payments = self._payments(owner, feature, spec)
        summoner = FeatureSummoner(feature)
        if room_for(self.fight, owner, summoner, spec, SummonContext()) is None:
            action = menu.addAction(f"{_summon_label(spec)} (one is already out)")
            assert action is not None  # addAction with a text always makes one
            action.setEnabled(False)
            return
        if not payments:
            label = f"{_summon_label(spec)} ({_unpaid_text(feature, spec)})"
            self._add_summon_entry(
                menu, label, owner, sheet, feature, spec, current, None
            )
            return
        label = f"{_summon_label(spec)} ({payments[0].text})"
        self._add_summon_entry(menu, label, owner, sheet, feature, spec, current, None)
        if len(payments) > 1:
            other = menu.addMenu(f"{_summon_label(spec)} using…")
            assert other is not None  # addMenu with a title always makes one
            other.setStyleSheet(QSS)
            for payment in payments[1:]:
                self._add_summon_entry(
                    other, payment.text, owner, sheet, feature, spec, current, payment
                )

    def _add_summon_entry(
        self,
        menu: QMenu,
        label: str,
        owner: dict,
        sheet: Character,
        feature: Feature,
        spec: SummonSpec,
        current: str | None,
        payment: SummonPayment | None,
    ):
        """menu's entry `label` that summons spec paid with `payment` (None:
        the cheapest way): a submenu of its choices, `current` checked, when
        it has any."""
        choices = spec.choices(sheet)
        if not choices:
            menu.addAction(
                label,
                lambda _=False, o=owner, f=feature, s=spec, p=payment: self._summon(
                    o, f, s, None, p
                ),
            )
            return
        submenu = menu.addMenu(label)
        assert submenu is not None  # addMenu with a title always makes one
        submenu.setStyleSheet(QSS)
        for choice in choices:
            action = submenu.addAction(choice)
            assert action is not None  # addAction with a text always makes one
            action.setCheckable(True)
            action.setChecked(current == choice)
            action.triggered.connect(
                lambda _=False, o=owner, f=feature, s=spec, ch=choice, p=payment: (
                    self._summon(o, f, s, ch, p)
                )
            )

    def _pick_summon(self, owner: dict, feature: Feature):
        """Enable Feature's summon: ask the choice at the mouse when there is
        one, else summon right away."""
        sheet = owner["_stat_block"]
        specs = feature.summons(sheet)
        if len(specs) == 1 and not specs[0].choices(sheet):
            self._summon(owner, feature, specs[0], None)
            return
        menu = QMenu(self._window)
        menu.setStyleSheet(QSS)
        summoner = FeatureSummoner(feature)
        for spec in specs:
            out = [
                c for c in same_summons(self.fight, owner, summoner, spec) if is_out(c)
            ]
            current = choice_of(out[-1]) if out else None
            self._add_spec_summon_actions(menu, owner, sheet, feature, spec, current)
        menu.exec(QCursor.pos())

    @undoable
    def _summon(
        self,
        owner: dict,
        feature: Feature,
        spec: SummonSpec,
        choice: str | None,
        payment: SummonPayment | None = None,
    ):
        """owner summons spec of feature (with `choice`), paid with `payment`
        (None: the cheapest way they can, cost_options) and the feature's
        Action; the summon comes out at full Hit Points in the turn order
        (right after owner, or where its own initiative roll puts it),
        replacing the oldest one when there's no room for it."""
        if self._nothing_logged_here():
            self._show_status("No summon: open an encounter first.")
            return
        if self._char_death_state(owner) != "alive":
            self._show_status(f"No summon: {owner['name']} is down.")
            return
        payments = self._payments(owner, feature, spec)
        if payment is None and payments:
            payment = payments[0]
        # A slot that pays for it is the slot it's made with.
        slot = payment.slot_level if payment is not None else None
        ctx = SummonContext(choice=choice, slot_level=slot)
        summoner = FeatureSummoner(feature)
        gone = room_for(self.fight, owner, summoner, spec, ctx)
        if gone is None:
            out = [
                c for c in same_summons(self.fight, owner, summoner, spec) if is_out(c)
            ]
            self._show_status(
                f"No summon: {out[-1]['name']} is still out, and"
                f" {feature.name} can't make another while it is."
            )
            return
        # Out of what it costs, the GM can summon it anyway, unpaid.
        unpaid = None
        if payment is None:
            unpaid = f"{feature.name}: {_unpaid_text(feature, spec)}"
        elif payment not in payments:
            unpaid = f"{feature.name}: can't pay with {payment.text} now"
        action_cost = feature_action_cost(feature)
        lacks = [unpaid, self._action_lack(owner, action_cost)]
        if not self._go_ahead_anyway(owner, f"Summon {spec.name}", lacks):
            return
        if payment is not None and unpaid is None:
            self._pay_for_summon(owner, payment)
        if action_cost is not None:
            self._add_action_use(action_cost, owner, ask=False)
        new, rolls = self._bring_in(owner, summoner, spec, ctx, gone)
        chosen = f" ({choice})" if choice else ""
        self._log_event(
            f"{owner['name']} summons {_names(new)}{chosen}{_rolled(rolls)}",
            character=owner["name"],
            action=Action.SUMMON,
            value=summon_event(new, initiative=rolls),
        )
        self._rebuild_cards()
        if self.phase == Phase.COMBAT:
            self._refresh_turn()
        self._refresh_views()

    def _summon_from_spell(self, caster: dict, spell_name: str, slot_level: int):
        """caster has cast the spell `spell_name` with a slot of `slot_level`
        (its own level when it isn't upcast): what the spell summons
        (Spell.summons) comes out at full Hit Points in the turn order, as
        _summon's do, made at that level, replacing the oldest when there's
        no room for it. With several specs or choices, the GM picks one at
        the mouse. The cast has paid for it: nothing else is spent. A spell
        that summons nothing, or a caster who isn't a player, does nothing."""
        summoner = summoning_cast(caster, spell_name, slot_level)
        if summoner is None:
            return
        sheet = caster["_stat_block"]
        picked = self._pick_spell_summon(sheet, summoner.specs(sheet, slot_level))
        if picked is None:
            self._show_status(f"No summon: nothing picked for {spell_name}.")
            return
        spec, choice = picked
        ctx = SummonContext(choice=choice, slot_level=slot_level)
        gone = room_for(self.fight, caster, summoner, spec, ctx)
        if gone is None:
            self._show_status(
                f"No summon: {spell_name} can't make another {spec.name} while"
                f" {caster['name']}'s is out."
            )
            return
        new, rolls = self._bring_in(caster, summoner, spec, ctx, gone)
        chosen = f" ({choice})" if choice else ""
        self._log_event(
            f"{caster['name']} summons {_names(new)}{chosen}{_rolled(rolls)}",
            character=caster["name"],
            action=Action.SUMMON,
            value=summon_event(new, initiative=rolls),
        )
        self._rebuild_cards()
        if self.phase == Phase.COMBAT:
            self._refresh_turn()
        self._refresh_views()

    def _pick_spell_summon(
        self, sheet: Character, specs: list[SummonSpec]
    ) -> tuple[SummonSpec, str | None] | None:
        """Which of a spell's `specs` to summon, with which of its choices
        (a Bestial Spirit's Environment): the only one there is, or the GM's
        pick from a menu at the mouse. None when they pick nothing."""
        picks: list[tuple[SummonSpec, str | None]] = [
            (spec, choice) for spec in specs for choice in spec.choices(sheet) or [None]
        ]
        if len(picks) == 1:
            return picks[0]
        # Styled by the application's style sheet (CombatAppQt.run).
        menu = QMenu(self._window)
        actions = []
        for spec, choice in picks:
            label = _summon_label(spec) + (f" ({choice})" if choice else "")
            actions.append(menu.addAction(label))
        picked = menu.exec(QCursor.pos())
        for action, pick in zip(actions, picks):
            if action is picked:
                return pick
        return None

    def _bring_in(
        self,
        owner: dict,
        summoner: Summoner,
        spec: SummonSpec,
        ctx: SummonContext,
        gone: list[dict],
    ) -> tuple[list[dict], dict[str, int]]:
        """Make spec's creatures and put them in the fight (_join_fight), once
        `gone` (the ones they replace, logged) and the ones of spec that
        aren't out and won't be back (an older log's hidden one, a drake at
        0 Hit Points) are out of it. Returns the new ones, and the initiative
        each one that rolls its own rolled."""
        for char in gone:
            self._log_event(
                f"{char['name']} vanishes: {owner['name']} summons another",
                character=owner["name"],
                action=Action.DISMISS,
                value=summon_event([char], replaced=True),
            )
            self._remove_from_fight(char)
        for char in same_summons(self.fight, owner, summoner, spec):
            if not is_out(char) and (
                char.get("hidden_from_players") or spec.on_zero_hp is OnZeroHp.VANISHES
            ):
                self._remove_from_fight(char)
        taken = {c["name"] for c in self.characters}
        new = create(owner["_stat_block"], summoner, spec, ctx, taken)
        return new, self._join_fight(new)

    def _join_fight(self, new: list[dict]) -> dict[str, int]:
        """Put the summons `new` in the window and, when the fight is on, in
        the turn order, keeping whoever's turn it is: right after their
        owners, or, one that rolls its own initiative, where its roll puts it
        (before the fight, a row of its own on the initiative screen; between
        encounters, right after their owners, with no turns to take).
        Returns each roll, by name."""
        for char in new:
            char["stats"] = _default_stats()
        # On the battle map, beside their owners (when they're on it).
        place_summons(new, self.characters, self._map_settings())
        own = [c for c in new if not follows_owner(c)]
        follow = [c for c in new if follows_owner(c)]
        rolls: dict[str, int] = {}
        if self.phase == Phase.COMBAT and self.initiative_order:
            # Whoever's turn it is keeps it.
            self.fight.follow_owners_in_turn_order(follow)
            for char in own:
                rolls[char["name"]] = self._roll_into_turn_order(char)
                self.fight.place_as_in_turn_order(char)
            self.characters[:] = place_after_owners(self.characters, follow)
            return rolls
        self.characters[:] = place_after_owners(self.characters, new)
        if self.phase == Phase.INITIATIVE:
            for char in own:
                self._add_initiative_row([char])
            if own:
                self._check_start_button()
        return rolls

    def _remove_from_fight(self, char: dict):
        """Take char out of the fight: combat/fight/summons.py's
        remove_from_fight, then off the window's screens (_forget_removed)."""
        run_step(self, remove_from_fight, char)

    def _forget_removed(self, char: dict):
        """char left the fight (remove_from_fight): take it off the
        initiative screen, the selection and the targets."""
        if self.phase == Phase.INITIATIVE:
            self._remove_initiative_row(char)
        if self.selected_character is char:
            self.selected_character = None
            self.selected_label.setText("Source: None")
        if any(t is char for t in self.target_characters):
            self.target_characters = [
                t for t in self.target_characters if t is not char
            ]
            self._update_target_label()

    @undoable
    def _dismiss_summon(self, summon: dict):
        """Its owner dismisses summon: it leaves the fight."""
        owner = owner_name(summon)
        # Logged while it's still there, so players read it if they saw it.
        self._log_event(
            f"{owner or 'Its owner'} dismisses {summon['name']}",
            character=owner or summon["name"],
            action=Action.DISMISS,
            value=summon_event([summon]),
        )
        self._remove_from_fight(summon)
        self._save_fight_state()
        self._rebuild_cards()
        if self.phase == Phase.COMBAT:
            self._refresh_turn()
        self._refresh_views()

    def _summons_die_with(self, owner: dict):
        """owner died: their summons that drop with them drop to 0 Hit
        Points: combat/fight/summons.py's summons_die_with."""
        run_step(self, summons_die_with, owner)

    def _carry_summons_over(self, log_path: Path, definitions: Definitions):
        """Start the encounter log at `log_path` (one not started yet) with
        the party's summons the last encounter left out (carry_summons_over),
        reading the earlier logs with their summons built from
        `definitions`."""
        if not self.player_log_file:
            return
        carry_summons_over(
            self.fight,
            self.player_log_file,
            self.player_log_data,
            log_path,
            read_log=definitions.read_log,
        )

    def _already_summoned_options(self) -> list[SummonOption]:
        return already_summoned_options(self.fight)

    @undoable
    def _add_already_summoned(self, option: SummonOption):
        """Add a summon made before the fight (Add Combatant): out at full
        Hit Points after its owner, spending nothing."""
        if self._nothing_logged_here():
            return
        owner, spec = option.owner, option.spec
        summoner = FeatureSummoner(option.feature)
        ctx = SummonContext(choice=option.choice)
        gone = room_for(self.fight, owner, summoner, spec, ctx)
        if gone is None:
            self._show_status(
                f"Not added: {summoner.name} can't make another while"
                f" {owner['name']}'s is out."
            )
            return
        new, rolls = self._bring_in(owner, summoner, spec, ctx, gone)
        self._log_event(
            f"{_names(new)} joins the fight, already summoned{_rolled(rolls)}",
            note_turn=False,
            character=owner["name"],
            action=Action.SUMMON,
            value=summon_event(new, before_combat=True, initiative=rolls),
        )
        self._rebuild_cards()
        if self.phase == Phase.COMBAT:
            self._refresh_turn()
        self._refresh_views()


def _names(chars: list[dict]) -> str:
    return " and ".join(c["name"] for c in chars)


def _rolled(rolls: dict[str, int]) -> str:
    """What a summon line says of the initiative its summons rolled."""
    if not rolls:
        return ""
    if len(rolls) == 1:
        return f" (initiative {next(iter(rolls.values()))})"
    return " (initiative " + ", ".join(f"{n} {v}" for n, v in rolls.items()) + ")"


def _summon_label(spec: SummonSpec) -> str:
    """The menu's verb and name for summoning spec, by what it summons, not
    the feature: "Summon Drake Companion", "Summon Wildfire Spirit" (from
    Summon Wildfire Spirit), "Summon Dancing Item" (from Animating
    Performance). A source with several specs gets one entry for each."""
    return f"Summon {spec.name}"


def _unpaid_text(feature: Feature, spec: SummonSpec) -> str:
    """What owner lacks when they can't pay for spec: "no use of Drake
    Companion and no spell slot left"."""
    lacks = []
    for cost in spec.costs:
        if cost.spell_slot is None:
            lacks.append(f"no use of {cost.feature_use or feature.name}")
        elif cost.spell_slot == 1:
            lacks.append("no spell slot")
        else:
            lacks.append(f"no spell slot of level {cost.spell_slot} or higher")
    return " and ".join(lacks) + " left"
