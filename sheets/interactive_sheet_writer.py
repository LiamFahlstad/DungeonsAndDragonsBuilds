"""The interactive character sheet: one HTML page for the screen, never
printed, showing the character as it is at its current level.

Where the printable sheet (character_sheet_writers.HtmlCharacterSheetWriter)
lists every level's uses and dice so it survives a level-up, this page shows
today's numbers. It is one scrolling page: an overview (vitals, abilities
with their saving throws and skills, status and details), then a headed
section each for features, spells and items, listed as one-line rows that
open on a click. HP, uses, slots, conditions and death saves are clickable,
and the browser's localStorage keeps that state between visits. It is rewritten on
every run instead of reprinted. run_character_creator.py --interactive
writes it.
"""

import io
import pathlib
from html import escape
from itertools import groupby
from typing import NamedTuple, Optional, TextIO

from combat_effects.rules_conditions import conditions_with
from content.classes.warlock.invocations.invocation_factory import (
    Invocation,
    InvocationFactory,
)
from engine.character.character import Character
from engine.character.inventory import EquipmentEntry
from engine.character.known_spells import SpellGrant
from engine.features.feature import Feature, FeatureTrigger
from engine.features.fighting_style import FightingStyle
from engine.features.feature_labels import feature_label
from engine.features.feature_tags import UsageTag
from engine.items.armor import AbstractArmor
from engine.items.item import Item, ItemCategory
from engine.items.weapon import AbstractWeapon
from engine.records.tool_proficiency import ToolProficiency
from engine.spells.spell import Spell
from rules.abilities import Ability, Skill, SkillConfig
from rules.conditions import Condition
from rules.dice import Dice, DiceRollCondition, Die
from rules.numbers import (
    MAX_ATTUNED_ITEMS,
    MAX_CONCENTRATION_DC,
    MAX_EXHAUSTION_LEVEL,
    MIN_CONCENTRATION_DC,
    save_dc,
)
from sheets import html
from sheets.armor_cards import write_armors_to_file
from sheets.character_sheet_writers import (
    HtmlCharacterSheetWriter,
    get_output_folder,
    tool_check_formula,
)
from sheets.feature_cards import (
    current_uses_html,
    improved_description_to_html,
    render_feature_description,
)
from sheets.feature_order import ordered_descendants
from sheets.spell_cards import (
    USAGE_TAG_LABELS,
    spell_source_label,
    usage_tags_in_order,
    write_spell_to_file,
)
from sheets.weapon_cards import write_weapons_to_file

# The page's file under the character's output folder. A folder of its own,
# so the printable writer's stale-page cleanup leaves it alone.
INTERACTIVE_PAGE = "interactive/character.html"

DEATH_SAVES_NEEDED = 3

# The conditions that give Incapacitated, which ends Concentration: Paralyzed,
# Petrified, Stunned and Unconscious too.
_INCAPACITATING = conditions_with(Condition.INCAPACITATED)

# The Features section's groups, in order: when a feature is used (its
# trigger). Features with no trigger go in "Other", before Passive.
_TRIGGER_GROUPS = [
    (FeatureTrigger.ACTION, "Actions"),
    (FeatureTrigger.BONUS_ACTION, "Bonus Actions"),
    (FeatureTrigger.REACTION, "Reactions"),
    (FeatureTrigger.NO_ACTION, "No Action"),
    (FeatureTrigger.ON_HIT, "On Hit"),
    (FeatureTrigger.ON_CAST, "On Spell Cast"),
    (FeatureTrigger.ON_INITIATIVE, "On Initiative"),
    (FeatureTrigger.AFTER_SHORT_REST, "After a Short Rest"),
    (FeatureTrigger.AFTER_LONG_REST, "After a Long Rest"),
    (None, "Other"),
    (FeatureTrigger.PASSIVE, "Passive"),
]
# The Items section's groups, in order: (key, title). The key names the group's
# colour in the carrying meter (.g-<key>).
_ITEM_GROUPS = [
    ("armor", "Armor"),
    ("weapon", "Weapons"),
    ("tool", "Tools"),
    ("consumable", "Consumables"),
    ("gear", "Gear"),
]
_CONSUMABLE_CATEGORIES = (ItemCategory.SCROLL, ItemCategory.POTION)
# How much more gold than the build's total the Gold card can count up to.
_GOLD_HEADROOM = 500


class _OwnedItem(NamedTuple):
    """One item the character owns, as the Items section lists it."""

    group: str
    item: Item
    quantity: int
    entry: EquipmentEntry

    @property
    def slots(self) -> int:
        """The slots all of them take together."""
        return self.item.slots * self.quantity

    def carried_counter(self, number: int, saved_as: str = "") -> "_Counter":
        """How many of a stack are carried, 0 to all of them (all at first).
        number is the item's place in the Items section."""
        return _Counter(f"carry-{number}", self.quantity, self.quantity, saved_as)


class _Counter(NamedTuple):
    """A number from 0 to `maximum` changed with step buttons, which works
    without scripts (a phone's file preview runs none): a hidden radio per
    value, and the shown number and each button a label per value, of which
    CSS shows only the checked value's. A button's label checks the radio
    of the value it leads to, clamped to 0..maximum. Where scripts run, the
    radios save like every other input (data-key)."""

    # Names the radios and their ids, so it must be a plain CSS name.
    key: str
    maximum: int
    start: int
    # The key the value is saved under; empty means `key`.
    saved_as: str = ""

    def _id(self, value: int) -> str:
        return f"{self.key}-{value}"

    def _values(self) -> range:
        return range(self.maximum + 1)

    def radios(self) -> str:
        """The hidden radios, siblings in value order; put them next to the
        buttons, so the page doesn't scroll to them when a button checks one."""
        saved_as = escape(self.saved_as or self.key)
        return "".join(
            f"<input type='radio' class='counter-radio' name='{self.key}' "
            f"id='{self._id(value)}' value='{value}' data-key='{saved_as}'"
            f"{' checked' if value == self.start else ''}>"
            for value in self._values()
        )

    def below_selector(self, value: int) -> str:
        """A selector for the page while the counter is below `value`: a
        radio before that value's is the checked one (the radios are
        siblings in value order)."""
        return f"body:has([name={self.key}]:checked ~ #{self._id(value)})"

    def number(self) -> str:
        """The current value."""
        spans = "".join(
            f"<span class='at-{self._id(value)}'>{value}</span>"
            for value in self._values()
        )
        return f"<span class='counter-number'>{spans}</span>"

    def buttons(self, steps: list[int]) -> str:
        """A button per step, in order; a negative step subtracts."""
        buttons = []
        for step in steps:
            text = f"&minus;{-step}" if step < 0 else f"+{step}"
            kind = "counter-minus" if step < 0 else "counter-plus"
            buttons += [
                f"<label class='counter-button {kind} at-{self._id(value)}' "
                f"for='{self._id(min(self.maximum, max(0, value + step)))}'>"
                f"{text}</label>"
                for value in self._values()
            ]
        return "".join(buttons)

    def css(self) -> str:
        """A rule per value: its number and buttons show while it's checked."""
        rules = "".join(
            f"body:has(#{self._id(value)}:checked) .at-{self._id(value)} "
            "{ display: inline-flex; }\n"
            for value in self._values()
        )
        return f"<style>\n{rules}</style>\n"


INTERACTIVE_CSS = """
/* The printable sheet's base CSS narrows and centres every div; undone at
   zero specificity, so the classes below still set their own spacing. */
:where(body.interactive) div { max-width: none; margin: 0; padding: 0; }
body.interactive { max-width: 1180px; margin: 0 auto; padding: 0 16px 60px;
  background: #f3f1ed; color: #26221d;
  font-family: "Segoe UI", system-ui, -apple-system, sans-serif; font-size: 14px; }
body.interactive h2 { font-family: inherit; font-size: 13px; font-weight: 600;
  text-transform: uppercase; letter-spacing: .06em; color: #8a7f72;
  border: none; margin: 0 0 8px; padding: 0; }
body.interactive h3 { font-family: inherit; font-size: 13px; color: #6b6156;
  margin: 18px 0 6px; border: none; }
.topbar { position: sticky; top: 0; z-index: 20; background: #f3f1ed;
  display: flex; align-items: center; gap: 14px; padding: 10px 0 8px;
  border-bottom: 1px solid #ddd6cc; margin-bottom: 14px; }
.who { display: flex; flex-direction: column; margin-right: 8px; }
.who-name { font-size: 20px; font-weight: 700; line-height: 1.1; }
.who-sub { font-size: 12px; color: #8a7f72; }
/* Links that jump to each section of the one long page. */
.jump-nav { display: flex; gap: 2px; }
.jump-nav a { padding: 5px 12px; border-radius: 6px; color: #6b6156;
  text-decoration: none; }
.jump-nav a:hover { background: #e4ded5; color: #26221d; }
.spacer { flex: 1; }
/* Each section starts with a large header; a jump to it lands below the
   sticky top bar. */
.sheet-section { scroll-margin-top: 70px; }
body.interactive h1.section-title { font-family: inherit; font-size: 24px; font-weight: 700;
  color: #26221d; margin: 34px 0 14px; padding: 0 0 6px; border: none;
  border-bottom: 2px solid #26221d; text-align: left; }
.card { background: #fff; border-radius: 10px; padding: 14px 16px;
  box-shadow: 0 1px 3px rgba(0,0,0,.07); margin-bottom: 14px; }
.warning { background: #fff4d6; border-left: 3px solid #d9a400; padding: 8px 12px;
  border-radius: 6px; margin-bottom: 12px; }
.grid-2 { display: grid; grid-template-columns: 1.15fr 1fr; gap: 14px; align-items: start; }
@media (max-width: 860px) { .grid-2 { grid-template-columns: 1fr; } }

.vitals { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }
.vital { background: #fff; border-radius: 10px; padding: 10px 14px; min-width: 84px;
  box-shadow: 0 1px 3px rgba(0,0,0,.07); display: flex; flex-direction: column;
  align-items: center; justify-content: center; }
.vital-label { font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: #8a7f72; }
.vital-value { font-size: 24px; font-weight: 700; }
.vital-sub { font-size: 11px; color: #8a7f72; }
.vital-hp { flex: 1; min-width: 300px; align-items: stretch; }
/* HP: the number between its -1 and +1, the bar under it, then Temp HP
   on one line: its label left, its own -1, number and +1 right. */
.counter-row.hp-main { flex-wrap: nowrap; justify-content: space-between; margin-top: 6px; }
.hp-main .counter-button { min-width: 52px; height: 40px; padding: 0 10px; font-size: 17px;
  border-radius: 10px; }
.hp-line { display: flex; align-items: baseline; justify-content: center; gap: 6px; }
.hp-main .hp-line .counter-number { font-size: 30px; font-weight: 700; min-width: 0; }
.hp-max { font-size: 18px; color: #8a7f72; }
.hp-bar { height: 6px; background: #eee8df; border-radius: 3px; margin: 10px 0 4px;
  overflow: hidden; }
.counter-row.hp-temp { flex-wrap: nowrap; justify-content: space-between;
  border-top: 1px solid #eee8df; padding-top: 8px; margin-top: 8px; }
.hp-temp-controls { display: flex; align-items: center; gap: 6px; }
.hp-temp .counter-button { min-width: 38px; height: 32px; padding: 0 8px; font-size: 14px; }
.hp-bar-fill { height: 100%; width: 100%; background: #4f9a5b; transition: width .2s; }
/* Step buttons (see _Counter): hidden radios, a label per value and step. */
.counter-radio { position: absolute; opacity: 0; width: 0; height: 0; margin: 0;
  pointer-events: none; }
.counter-number > span, .counter-button { display: none; }
.counter-row { position: relative; display: flex; align-items: center; gap: 6px;
  flex-wrap: wrap; }
.counter-row + .counter-row { margin-top: 6px; }
.counter-caption { font-size: 12px; color: #8a7f72; min-width: 4.5em; }
.counter-button { align-items: center; justify-content: center; min-width: 38px;
  padding: 4px 8px; border: 1px solid #cfc6b9; border-radius: 6px; background: #fff;
  cursor: pointer; user-select: none; -webkit-user-select: none; touch-action: manipulation;
  font-variant-numeric: tabular-nums; }
.counter-minus { color: #a8402b; }
.counter-plus { color: #2f7a3c; }
.counter-row .counter-number { min-width: 2em; text-align: center; font-weight: 700; }

/* A card per ability, its saving throw and skills listed under it. */
.abilities { display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-bottom: 14px; }
.ability { background: #fff; border-radius: 10px; padding: 10px 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,.07); font-size: 13px; }
.ability-head { display: flex; justify-content: space-between; align-items: baseline; }
.ability-name { font-size: 11px; text-transform: uppercase; letter-spacing: .06em;
  color: #8a7f72; font-weight: 600; }
.ability-score { font-size: 11px; color: #a59a8d; }
.ability-mod { font-size: 26px; font-weight: 700; margin: 0 0 4px; }
@media (max-width: 860px) { .abilities { grid-template-columns: repeat(3, 1fr); } }
.list-row { display: flex; justify-content: space-between; gap: 6px; padding: 3px 0;
  border-top: 1px solid #f1ece5; }
.list-row.save { color: #6b6156; }
.list-row.prof .name::before { content: "●"; color: #2f6fb3; font-size: 9px; margin-right: 5px; }
.list-row.expert .name::before { content: "●●"; color: #2f6fb3; font-size: 9px; margin-right: 5px; }
.list-row:not(.prof):not(.expert) .name { padding-left: 11px; }
.num { font-weight: 700; font-variant-numeric: tabular-nums; }

table.attacks { width: 100%; border-collapse: collapse; }
table.attacks th { text-align: left; font-size: 11px; color: #8a7f72; font-weight: 600;
  text-transform: uppercase; letter-spacing: .05em; padding: 0 6px 4px 0; }
table.attacks td { padding: 5px 6px 5px 0; border-top: 1px solid #f1ece5; vertical-align: top; }
.mastery summary { font-size: 12px; color: #2f6fb3; cursor: pointer; }
.mastery div { font-size: 12px; color: #6b6156; margin-top: 2px; max-width: 520px; }

.use-tracker { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 4px; }
.use-box { appearance: none; width: 16px; height: 16px; margin: 0; cursor: pointer;
  border: 2px solid #8a7f72; border-radius: 4px; background: #fff; }
.use-box:checked { background: #c4553a; border-color: #c4553a; }
.use-none { font-size: 11px; color: #a59a8d; }
.use-label { display: none; }

.status-row { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; margin-bottom: 10px; }
.status-row label { display: inline-flex; align-items: center; gap: 4px; }
.status-row input[type=number] { width: 40px; border: 1px solid #ddd6cc; border-radius: 6px; text-align: center; }
.status-name { font-weight: 600; min-width: 92px; }
.status-row .box-row { display: inline-flex; gap: 4px; }
.death-saves { display: flex; flex-direction: column; gap: 6px; }
.death-saves label { justify-content: space-between; gap: 8px; }
.status-none { color: #a59a8d; }
.card-head { display: flex; justify-content: space-between; align-items: baseline; }
.status-edit { font-size: 12px; color: #2f6fb3; cursor: pointer; }
.status-edit input, .status-edit .edit-on { display: none; }
.status-edit:has(input:checked) .edit-on { display: inline; }
.status-edit:has(input:checked) .edit-off { display: none; }
/* Status shows what's going on: the conditions the character has (else
   "None"), and Exhaustion or Death Saves only while a box is ticked.
   Change shows them all to tick; CSS alone, so it works without scripts. */
.card-status:not(:has(.status-edit input:checked)) .condition-chip:not(:has(input:checked)),
.card-status:not(:has(.status-edit input:checked)) .status-more:not(:has(input:checked)),
.card-status:has(.status-edit input:checked) .status-none,
.card-status:has(.condition-chip input:checked) .status-none { display: none; }
.condition-chips { display: flex; flex-wrap: wrap; gap: 4px; }
.condition-chip { border: 1px solid #ddd6cc; border-radius: 12px; padding: 1px 9px;
  cursor: pointer; user-select: none; font-size: 12px; color: #6b6156; }
.condition-chip input { display: none; }
.condition-chip:has(input:checked) { background: #c4553a; color: #fff; border-color: #c4553a; }
.details { display: flex; flex-direction: column; gap: 4px; font-size: 12px; }
.details .od-label { color: #8a7f72; display: inline-block; min-width: 110px; }

.group { margin-bottom: 14px; }
.rows { background: #fff; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,.07); overflow: hidden; }
.row { border-bottom: 1px solid #f1ece5; }
.row:last-child { border-bottom: none; }
.row-head { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px;
  padding: 8px 14px; cursor: pointer; }
.row-head:hover { background: #faf7f2; }
.caret { color: #a59a8d; font-size: 10px; width: 10px; transition: transform .15s; }
.row[open] .caret { transform: rotate(90deg); }
summary.row-head { list-style: none; }
summary.row-head::-webkit-details-marker { display: none; }
.row-name { font-weight: 600; }
.row-meta { font-size: 12px; color: #a59a8d; }
.row-end { margin-left: auto; display: flex; align-items: center; gap: 8px; }
/* Feature and spell rows in columns - name, tags, source and uses - so the
   tags line up down the list instead of trailing each name. */
.row-head.row-aligned { display: grid; grid-template-columns: 10px minmax(0, 16em) 1fr auto;
  grid-template-areas: "caret name chips end"; gap: 4px 10px; }
.row-aligned .caret { grid-area: caret; }
.row-aligned .row-name { grid-area: name; }
.row-aligned .row-chips { grid-area: chips; display: flex; flex-wrap: wrap; gap: 4px; }
.row-aligned .row-end { grid-area: end; }
.row-body { padding: 2px 14px 12px 32px; line-height: 1.45; }
.row-body .spell-entry { border: none; box-shadow: none; padding: 0; margin: 0; background: none; }
.row-body .spell-name { display: none; }
.sub { margin-top: 10px; padding-left: 10px; border-left: 3px solid #b9cde3; }
.sub-title { font-weight: 600; font-size: 13px; }
.dice-line { margin-top: 6px; font-size: 13px; }
.chip { font-size: 11px; border-radius: 10px; padding: 1px 7px; background: #eee8df; color: #6b6156; }
/* Usage tags on spell rows: filled, in the spell cards' colors. */
.utag { font-weight: 600; color: #fff; min-width: 52px; text-align: center; }
.utag-damage { background: #c23b3b; }
.utag-heal { background: #2a9d5f; }
.utag-buff { background: #4a6fd4; }
.utag-control { background: #b8447a; }
.utag-utility { background: #6b7280; }
.utag-summon { background: #8b5cf6; }
.slots { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.slot-level { font-size: 12px; color: #8a7f72; margin-right: 6px; }

/* Concentration: a pulsing pill in the top bar, the spell's row
   marked, and a save card that pops up on damage. */
/* The Concentrate buttons are one radio group (with a hidden "none"), so the
   row, the button and the pill change with CSS alone - also in a preview that
   runs no scripts (iOS Files). The page writes one rule per spell to show
   its pill. */
.conc-pill { display: none; align-items: center; gap: 6px; background: #efe7fb;
  color: #5b2a9c; border: 1px solid #cdb6ef; border-radius: 16px;
  padding: 3px 4px 3px 10px; cursor: pointer; font-weight: 600; font-size: 13px; }
.conc-check[hidden], .toast[hidden] { display: none; }
.conc-jump { display: inline-flex; align-items: center; gap: 6px; color: inherit;
  text-decoration: none; }
.conc-radio { position: absolute; opacity: 0; width: 0; height: 0; }
.conc-dot { width: 8px; height: 8px; border-radius: 50%; background: #7a43b0;
  animation: conc-pulse 1.6s ease-in-out infinite; }
@keyframes conc-pulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(122,67,176,.55); }
  50% { box-shadow: 0 0 0 6px rgba(122,67,176,0); } }
.conc-label { display: none; font-weight: 400; }
.conc-end { color: #7a43b0; cursor: pointer; font-size: 13px; padding: 0 6px; }
.conc-button { border: 1px solid #cdb6ef; background: #fff; color: #7a43b0;
  border-radius: 6px; padding: 2px 8px; cursor: pointer; font: inherit; font-size: 12px; }
.conc-on { display: none; }
.conc-button:has(.conc-radio:checked) { background: #7a43b0; color: #fff; }
.conc-button:has(.conc-radio:checked) .conc-on { display: inline; }
.conc-button:has(.conc-radio:checked) .conc-off { display: none; }
.row:has(.conc-radio:checked) { background: #f7f2fd; box-shadow: inset 3px 0 0 #7a43b0; }
.row-body .spell-concentration-checkbox { display: none; }
.conc-check { position: fixed; right: 16px; top: 72px; z-index: 40; width: 310px;
  background: #fff; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,.22);
  border-top: 4px solid #7a43b0; padding: 14px 16px; }
.conc-check-title { font-weight: 700; margin-bottom: 4px; }
.conc-check-adv { display: block; font-size: 12px; color: #6b6156; margin-top: 6px; }
.conc-check-result { min-height: 1.4em; margin: 8px 0; font-weight: 600; }
.conc-check-buttons { display: flex; gap: 6px; }
.conc-check-buttons button { flex: 1; padding: 8px; border-radius: 8px; cursor: pointer;
  border: 1px solid #cfc6b9; background: #fff; font: inherit; }
.conc-check-buttons button:first-child { background: #7a43b0; color: #fff; border-color: #7a43b0; }
.conc-check-buttons button:disabled { opacity: .5; }
.toast { position: fixed; left: 50%; transform: translateX(-50%); bottom: 24px; z-index: 50;
  background: #26221d; color: #fff; padding: 10px 16px; border-radius: 10px; max-width: 90vw; }

/* Items: a slot meter for carrying capacity, gold, and one row per item. */
.items-top { display: grid; grid-template-columns: 2fr 1fr; gap: 14px; align-items: start; }
.carry-line { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap;
  margin-bottom: 6px; }
.item-row { scroll-margin-top: 80px; }
.carry-total { font-size: 14px; color: #6b6156; }
.carry-total b { font-size: 22px; color: #26221d; }
.carry-sources { font-size: 11px; color: #8a7f72; }
/* The meter works without scripts: the item cells and the capacity's empty
   slots are two layers in the same grid cell, laid out alike. A stored
   item's cells are hidden (a rule per item, written with the card), so the
   rest close up. Each slot's white ring covers the red ring of the item
   cell under it: only cells past the capacity keep theirs. A CSS counter
   adds up the cells shown. */
.carry-card { counter-reset: carry-used; }
.carry-meter { --cell: 22px; display: grid; margin: 12px 0 8px; }
.carry-items, .carry-slots { grid-area: 1 / 1; display: flex; flex-wrap: wrap;
  gap: 3px; align-content: flex-start; }
.carry-slots { pointer-events: none; }
.carry-cell, .carry-slot { width: var(--cell); height: var(--cell); border-radius: 4px;
  box-sizing: border-box; flex: none; }
.carry-cell { counter-increment: carry-used; box-shadow: 0 0 0 2px #c4553a; }
.carry-slot { border: 1px dashed rgba(38,34,29,.3); box-shadow: 0 0 0 3px #fff; }
.carry-used::before { content: counter(carry-used); }
.g-armor { background: #2f6fb3; } .g-weapon { background: #c4553a; }
.g-tool { background: #b7791f; } .g-consumable { background: #7a43b0; }
.g-gear { background: #4f9a5b; }
.carry-legend { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 11px; color: #8a7f72; }
.carry-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px;
  margin-right: 4px; vertical-align: -1px; }
.attune-line { margin-top: 10px; font-size: 13px; }
.attune-line.over b { color: #c4553a; }
.gold-line { display: flex; align-items: baseline; gap: 6px; margin-bottom: 8px;
  font-size: 22px; font-weight: 700; }
.switch { position: relative; width: 34px; height: 20px; flex: none; display: inline-block; }
.switch input { position: absolute; opacity: 0; width: 0; height: 0; }
.switch span { position: absolute; inset: 0; background: #d9d1c5; border-radius: 10px;
  cursor: pointer; transition: background .15s; }
.switch span::before { content: ""; position: absolute; left: 2px; top: 2px; width: 16px;
  height: 16px; border-radius: 50%; background: #fff; transition: transform .15s;
  box-shadow: 0 1px 2px rgba(0,0,0,.25); }
.switch input:checked + span { background: #4f9a5b; }
.switch input:checked + span::before { transform: translateX(14px); }
.pips { display: inline-flex; gap: 2px; }
.pip { display: inline-block; width: 9px; height: 9px; border-radius: 2px; }
/* A stack's Carried count in place of the switch: its -1, carried / owned, +1. */
.carry-count { flex: none; gap: 4px; }
.carry-count .counter-button { min-width: 26px; padding: 0 6px; font-size: 13px; }
.carry-of { font-size: 13px; color: #8a7f72; font-variant-numeric: tabular-nums; }
.carry-of .counter-number { min-width: 0; color: #26221d; }
.item-row:has(.carry-toggle:not(:checked), .carry-count [value='0']:checked) .row-name {
  color: #a59a8d; }
.item-row:has(.carry-toggle:not(:checked), .carry-count [value='0']:checked)
  .row-name::after { content: " · stored"; font-weight: 400; font-size: 12px; }
.item-row:has(.carry-toggle:not(:checked), .carry-count [value='0']:checked) .pips {
  opacity: .3; }
.row-meta .wtag { border: none; background: none; padding: 0; margin: 0 0 0 6px;
  font-size: 11px; color: #a59a8d; }
.attune-chip { border: 1px solid #ddd6cc; border-radius: 12px; padding: 1px 8px; cursor: pointer;
  font-size: 11px; color: #6b6156; }
.attune-chip input { display: none; }
.attune-chip:has(input:checked) { background: #7a43b0; color: #fff; border-color: #7a43b0; }
/* A tool proficiency's check bonus, lined up down the list. */
.tool-bonus { min-width: 2em; text-align: right; font-variant-numeric: tabular-nums; }
a.row-meta { color: #2f6fb3; text-decoration: none; }
.row-body .gear-header, .row-body h3 { display: none; }
/* The printable sheet flows its item list in two columns; a row holds one
   item, which would then be split across them. */
.row-body .gear-list { column-count: 1; }
.row-body .gear-entry, .row-body .weapon-entry, .row-body .armor-entry { border: none;
  box-shadow: none; padding: 0; margin: 0; background: none; }

/* Phones: the section links in a bar at the bottom within thumb reach,
   everything in one column, bigger tap targets, and 16px inputs so iOS
   doesn't zoom on focus. */
@media (max-width: 640px) {
  body.interactive { padding: 0 10px 84px; font-size: 15px; }
  .topbar { gap: 8px; padding: 8px 0; margin-bottom: 10px; }
  .who-name { font-size: 18px; }
  .jump-nav { position: fixed; left: 0; right: 0; bottom: 0; z-index: 30;
    padding: 6px 6px calc(6px + env(safe-area-inset-bottom)); background: #fff;
    border-top: 1px solid #ddd6cc; box-shadow: 0 -2px 8px rgba(0,0,0,.06); }
  .jump-nav a { flex: 1; padding: 10px 0; font-size: 14px; text-align: center; }
  .sheet-section { scroll-margin-top: 110px; }
  body.interactive h1.section-title { font-size: 21px; margin-top: 26px; }
  .vitals { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .vital { min-width: 0; padding: 8px 4px; }
  .vital-hp { grid-column: 1 / -1; min-width: 0; padding: 10px 12px; }
  .vital-label { font-size: 10px; letter-spacing: .03em; }
  .vital-value { font-size: 20px; }
  .abilities { grid-template-columns: repeat(2, 1fr); gap: 8px; }
  .grid-2 { grid-template-columns: 1fr; gap: 10px; }
  .card { padding: 12px; margin-bottom: 10px; }
  .list-row { padding: 5px 0; }
  input { font-size: 16px !important; }
  .counter-button { min-width: 44px; padding: 9px 6px; font-size: 15px; }
  .use-box { width: 24px; height: 24px; }
  .use-tracker { gap: 6px; }
  .row-head { padding: 12px; }
  .row-head.row-aligned { grid-template-columns: 10px 1fr auto;
    grid-template-areas: "caret name end" ". chips chips"; }
  .row-aligned .row-chips:empty { display: none; }
  .row-body { padding: 2px 12px 14px 12px; }
  .condition-chip { padding: 6px 12px; font-size: 13px; }
  .status-row { gap: 12px; }

  .topbar { flex-wrap: wrap; }
  .conc-pill { order: 10; flex-basis: 100%; justify-content: space-between;
    padding: 8px 6px 8px 12px; font-size: 14px; }
  .conc-label { display: inline; }
  .conc-check { left: 10px; right: 10px; top: auto; bottom: 76px; width: auto; }
  .toast { bottom: 84px; }
  .conc-button { padding: 6px 10px; font-size: 13px; }
  .items-top { grid-template-columns: 1fr; gap: 0; }
  .carry-meter { --cell: 26px; }
  .carry-count .counter-button { min-width: 36px; padding: 6px; }
  .switch { width: 42px; height: 26px; }
  .switch span::before { width: 22px; height: 22px; }
  .switch input:checked + span::before { transform: translateX(16px); }
}
"""

INTERACTIVE_JS = """
const STORE = "dnd-sheet:" + document.body.dataset.sheet;
const state = JSON.parse(localStorage.getItem(STORE) || "{}");
const persist = () => localStorage.setItem(STORE, JSON.stringify(state));
const valueOf = el => el.type === "checkbox" ? el.checked : el.value;
// A radio group (a step counter) saves its checked value; a saved value
// none of its radios has (an old sheet's) leaves the default checked.
function setOn(el, value) {
  if (el.type === "checkbox") el.checked = value;
  else if (el.type === "radio") { if (el.value === String(value)) el.checked = true; }
  else el.value = value;
}

// Every element with the same data-key shows the same value.
function setKey(key, value) {
  state[key] = value;
  document.querySelectorAll("[data-key]").forEach(el => {
    if (el.dataset.key === key) setOn(el, value);
  });
}
function load() {
  document.querySelectorAll("[data-key]").forEach(el => {
    if (state[el.dataset.key] !== undefined) setOn(el, state[el.dataset.key]);
  });
}

// Hit Points lost to one hit can take several button taps: the taps within
// a moment of each other count as one hit for the Concentration save.
const currentHp = () => parseInt(document.querySelector("input[name=hp]:checked").value);
let lastHp = 0;
let hitDamage = 0;
let hitTimer = null;
function hpChanged() {
  const lost = lastHp - currentHp();
  lastHp = currentHp();
  if (lost <= 0) return;
  hitDamage += lost;
  clearTimeout(hitTimer);
  hitTimer = setTimeout(() => {
    concentrationDamage(hitDamage, currentHp());
    hitDamage = 0;
  }, 1500);
}

// ── Attunement ──
function renderAttunement() {
  const counter = document.getElementById("attune-count");
  if (!counter) return;
  const attuned = document.querySelectorAll(".attune-toggle:checked").length;
  counter.textContent = attuned;
  counter.parentElement.classList.toggle("over", attuned > parseInt(counter.dataset.max));
}

// ── Concentration ──
// The checked radio of the "concentration" group is the spell concentrated
// on (the hidden "none" radio: none). The radios work without scripts; this
// saves the choice, asks before switching spells, and asks a Constitution
// save for each hit taken while concentrating, one at a time.
const pendingChecks = [];
const checkCard = () => document.getElementById("conc-check");
const concentrationName = () => {
  const checked = document.querySelector("input[name=concentration]:checked");
  return checked ? checked.value : "";
};
function setConcentration(name) {
  document.querySelectorAll("input[name=concentration]").forEach(radio =>
    radio.checked = radio.value === name);
  state["concentration"] = name;
  persist();
}
function concentrationChanged(radio) {
  const previous = state["concentration"] || "";
  if (previous && radio.value && previous !== radio.value && !confirm(
      "Stop concentrating on " + previous + " and concentrate on " + radio.value + " instead?")) {
    setConcentration(previous);
    return;
  }
  setConcentration(radio.value);
  if (!radio.value) { pendingChecks.length = 0; checkCard().hidden = true; }
}
function endConcentration(reason) {
  const name = concentrationName();
  if (!name) return;
  setConcentration("");
  pendingChecks.length = 0;
  checkCard().hidden = true;
  if (reason) toast("Concentration on " + name + " ended: " + reason + ".");
}
function jumpToConcentration() {
  const radio = document.querySelector(".row input[name=concentration]:checked");
  const row = radio && radio.closest(".row");
  if (row) { row.open = true; row.scrollIntoView({behavior: "smooth", block: "center"}); }
}
function concentrationDamage(damage, hpLeft) {
  if (!concentrationName() || damage <= 0) return;
  if (hpLeft <= 0) { endConcentration("dropped to 0 Hit Points"); return; }
  const card = checkCard();
  const dc = Math.min(parseInt(card.dataset.maxDc),
    Math.max(parseInt(card.dataset.minDc), Math.floor(damage / 2)));
  pendingChecks.push(dc);
  if (pendingChecks.length === 1) showCheck();
  else showCheckQueue();
}
function showCheck() {
  document.getElementById("cc-spell").textContent = concentrationName();
  document.getElementById("cc-dc").textContent = pendingChecks[0];
  checkCard().querySelectorAll("button").forEach(b => b.disabled = false);
  showCheckQueue();
  checkCard().hidden = false;
}
function showCheckQueue() {
  const more = pendingChecks.length - 1;
  document.getElementById("cc-result").textContent =
    more > 0 ? more + " more save" + (more > 1 ? "s" : "") + " after this one" : "";
}
function rollConcentration() {
  const card = checkCard();
  const advantage = document.getElementById("cc-adv").checked;
  const disadvantage = card.dataset.disadvantage === "1";
  const d20 = () => 1 + Math.floor(Math.random() * 20);
  const rolls = advantage !== disadvantage ? [d20(), d20()] : [d20()];
  const die = rolls.length === 1 ? rolls[0] : advantage ? Math.max(...rolls) : Math.min(...rolls);
  const bonus = parseInt(card.dataset.save);
  const total = die + bonus;
  const kept = total >= pendingChecks[0];
  document.getElementById("cc-result").textContent = "d20 " + rolls.join(" / ") +
    (bonus < 0 ? " − " : " + ") + Math.abs(bonus) + " = " + total + " → " +
    (kept ? "kept it!" : "lost it.");
  card.querySelectorAll("button").forEach(b => b.disabled = true);
  setTimeout(() => resolveConcentration(kept), 1800);
}
function resolveConcentration(kept) {
  pendingChecks.shift();
  if (!kept) { endConcentration("failed the Constitution save"); return; }
  if (pendingChecks.length) showCheck(); else checkCard().hidden = true;
}
function toast(text) {
  const element = document.getElementById("toast");
  element.textContent = text;
  element.hidden = false;
  clearTimeout(element.timer);
  element.timer = setTimeout(() => element.hidden = true, 4500);
}

document.addEventListener("change", event => {
  const el = event.target;
  if (el.dataset && el.dataset.key) { setKey(el.dataset.key, valueOf(el)); persist(); }
  if (el.name === "hp") hpChanged();
  if (el.name === "concentration") concentrationChanged(el);
  renderAttunement();
  if (el.checked && el.dataset.incapacitating) {
    endConcentration(el.parentElement.textContent.trim() + " gives Incapacitated");
  }
});
load();
lastHp = currentHp();
setConcentration(state["concentration"] || "");
renderAttunement();
"""


def _spell_row_id(name: str) -> str:
    """The id of a Concentration spell's row, which its pill links to."""
    return "spell-" + "".join(c if c.isalnum() else "-" for c in name.lower())


def _concentration_pill_css(spell_names: list[str]) -> str:
    """A rule per Concentration spell: its pill shows while its radio is the
    checked one."""
    rules = "".join(
        f"body:has(input[name=concentration][value={_css_string(name)}]:checked) "
        f".conc-pill[data-spell={_css_string(name)}] {{ display: inline-flex; }}\n"
        for name in spell_names
    )
    return f"<style>\n{rules}</style>\n"


def _hp_bar_css(max_hp: int) -> str:
    """A rule per Hit Point value: the bar's length and colour while it's
    the current one (green above half, yellow above a quarter, then red)."""
    rules = []
    for value in range(max_hp + 1):
        ratio = value / max_hp
        colour = "#4f9a5b" if ratio > 0.5 else "#d9a400" if ratio > 0.25 else "#c4553a"
        rules.append(
            f"body:has(#hp-{value}:checked) .hp-bar-fill "
            f"{{ width: {ratio:.1%}; background: {colour}; }}\n"
        )
    return f"<style>\n{''.join(rules)}</style>\n"


def _spell_level_title(level: int) -> str:
    """The heading of a level's group of spells."""
    return "Cantrips" if level == 0 else f"Level {level}"


def _usage_chips_html(tags: list[UsageTag]) -> str:
    """A filled chip per usage tag, for a spell's or feature's row."""
    return "".join(
        f"<span class='chip utag utag-{tag}'>{USAGE_TAG_LABELS[tag]}</span>"
        for tag in tags
    )


def _ability_row_html(
    row_class: str, name: str, modifier: int, condition: DiceRollCondition
) -> str:
    """A saving throw's or skill's line on its ability's card: its name and
    modifier, with Adv or Dis when it's always rolled so."""
    shown = f"{modifier:+}"
    if condition == DiceRollCondition.ADVANTAGE:
        shown += " Adv"
    elif condition == DiceRollCondition.DISADVANTAGE:
        shown += " Dis"
    return (
        f"<div class='{row_class}'><span class='name'>{name}</span>"
        f"<span class='num'>{shown}</span></div>\n"
    )


def _section_id(name: str) -> str:
    """The id of a section of the page, which its top-bar link jumps to."""
    return f"section-{name}"


def _open_section(file: TextIO, name: str, title: str) -> None:
    """Start the section `name` with its header."""
    file.write(
        f"<section class='sheet-section' id='{_section_id(name)}'>\n"
        f"<h1 class='section-title'>{title}</h1>\n"
    )


def _css_string(text: str) -> str:
    """`text` as a double-quoted CSS string."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


class InteractiveCharacterSheetWriter(HtmlCharacterSheetWriter):
    """Writes the interactive sheet (see the module docstring). Its overview,
    feature rows and spell rows are its own; the item cards and spell card
    bodies come from the printable writer."""

    def write_character_sheet(
        self,
        character: Character,
        skill_config: SkillConfig = SkillConfig.DEFAULT,
        include_probability_tables: bool = False,
        output_folder: Optional[str] = None,
    ) -> None:
        """Write `character`'s interactive page to INTERACTIVE_PAGE under
        `output_folder` (default `get_output_folder(character)`)."""
        character = character.validate()
        if output_folder is None:
            output_folder = get_output_folder(character)
        path = pathlib.Path(output_folder) / INTERACTIVE_PAGE
        path.parent.mkdir(parents=True, exist_ok=True)

        features = sorted(
            (
                feature
                for feature in character.top_level_features()
                if render_feature_description(feature, character) is not None
            ),
            key=lambda feature: self._sort_features_key(character, feature),
        )
        has_spells = bool(
            character.spells or character.spell_slots or character.pact_magic_slots
        )
        sections = [("overview", "Overview"), ("features", "Features")]
        if has_spells:
            sections.append(("spells", "Spells"))
        sections.append(("items", "Items"))
        concentration_spells = sorted(
            {
                spell.name
                for spell in (self._spell_of(character, g) for g in character.spells)
                if spell.is_concentration
            }
        )

        with self._open_page(path) as file:
            file.write("<!DOCTYPE html>\n<html><head><meta charset='utf-8'>\n")
            file.write(
                "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
            )
            file.write(f"<title>{escape(character.character_name)}</title>\n")
            file.write(self._get_css_style())
            file.write(f"<style>{INTERACTIVE_CSS}</style>\n")
            file.write(_concentration_pill_css(concentration_spells))
            file.write("</head>\n")
            file.write(
                f"<body class='interactive' "
                f"data-sheet='{escape(pathlib.Path(output_folder).name)}'>\n"
            )
            self._write_topbar(character, file, sections, concentration_spells)
            self._write_concentration_check(character, file)

            # The overview opens the page under the top bar, so it has no
            # header; every section after it starts with one.
            file.write(
                f"<section class='sheet-section' id='{_section_id('overview')}'>\n"
            )
            self._write_overview_section(character, file, skill_config)
            file.write("</section>\n")

            _open_section(file, "features", "Features")
            self._write_features_section(character, file, features)
            file.write("</section>\n")

            if has_spells:
                _open_section(file, "spells", "Spells")
                self._write_spells_section(character, file)
                file.write("</section>\n")

            _open_section(file, "items", "Items")
            self._write_items_section(character, file, include_probability_tables)
            file.write("</section>\n")

            file.write(f"<script>{INTERACTIVE_JS}</script>\n</body></html>\n")

    # ── Top bar ───────────────────────────────────────────────────────────

    def _write_topbar(
        self,
        character: Character,
        file: TextIO,
        sections: list[tuple[str, str]],
        concentration_spells: list[str],
    ) -> None:
        """The sticky bar: who the character is, a link to each section and
        a pill per Concentration spell (shown while it's the one
        concentrated on)."""
        base_class = character.base_class
        assert base_class is not None  # validate() requires it
        subtitle = (
            f"Level {character.character_level} {base_class.value} · "
            f"{character.character_subclass}"
        )
        file.write("<div class='topbar'>\n<div class='who'>")
        file.write(f"<span class='who-name'>{escape(character.character_name)}</span>")
        file.write(f"<span class='who-sub'>{escape(subtitle)}</span></div>\n")
        file.write("<nav class='jump-nav'>")
        for name, label in sections:
            file.write(f"<a href='#{_section_id(name)}'>{label}</a>")
        file.write("</nav>\n<span class='spacer'></span>\n")
        # The "none" choice of the concentration radio group: ✕ checks it.
        file.write(
            "<input type='radio' class='conc-radio' name='concentration' "
            "id='conc-none' value='' checked>\n"
        )
        for name in concentration_spells:
            file.write(
                f"<span class='conc-pill' data-spell='{escape(name)}'>"
                f"<a class='conc-jump' href='#{_spell_row_id(name)}' "
                "onclick='jumpToConcentration(); return false;'>"
                "<span class='conc-dot'></span><span><span class='conc-label'>"
                f"Concentrating on </span>{escape(name)}</span></a>"
                "<label class='conc-end' for='conc-none' title='End concentration'>"
                "✕</label></span>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_concentration_check(character: Character, file: TextIO) -> None:
        """The card that pops up when the character takes damage while
        concentrating: the Constitution save's DC, its bonus, a Roll button,
        and Kept / Lost for a roll made at the table. Then the toast that says
        why Concentration ended."""
        modifier = character.get_saving_throw_modifier(Ability.CONSTITUTION)
        condition = character.get_saving_throw_roll_condition(Ability.CONSTITUTION)
        advantage = " checked" if condition == DiceRollCondition.ADVANTAGE else ""
        disadvantage = "1" if condition == DiceRollCondition.DISADVANTAGE else ""
        file.write(
            f"<div class='conc-check' id='conc-check' hidden data-save='{modifier}' "
            f"data-disadvantage='{disadvantage}' data-min-dc='{MIN_CONCENTRATION_DC}' "
            f"data-max-dc='{MAX_CONCENTRATION_DC}'>"
            "<div class='conc-check-title'>Keep concentrating on "
            "<span id='cc-spell'></span>?</div>"
            "<div>Constitution save <b>DC <span id='cc-dc'></span></b>"
            f" · your bonus <b>{modifier:+}</b></div>"
            "<label class='conc-check-adv'><input type='checkbox' "
            f"id='cc-adv'{advantage}> Advantage (e.g. War Caster)</label>"
            "<div class='conc-check-result' id='cc-result'></div>"
            "<div class='conc-check-buttons'>"
            "<button onclick='rollConcentration()'>Roll</button>"
            "<button onclick='resolveConcentration(true)'>Kept</button>"
            "<button onclick='resolveConcentration(false)'>Lost</button>"
            "</div></div>\n<div class='toast' id='toast' hidden></div>\n"
        )

    # ── Overview section ──────────────────────────────────────────────────

    def _write_overview_section(
        self,
        character: Character,
        file: TextIO,
        skill_config: SkillConfig,
    ) -> None:
        """The vitals across the top; a card per ability with its saving
        throw and skills under it, as on the 2024 character sheet; then
        status and proficiencies side by side. Homebrew skills, which don't
        belong to one ability each, get a card of their own."""
        for warning in character.warnings:
            file.write(f"<div class='warning'>⚠ {escape(warning)}</div>\n")
        self._write_vitals(character, file)
        with_skills = skill_config == SkillConfig.DEFAULT
        self._write_ability_cards(character, file, with_skills)
        if not with_skills:
            file.write("<div class='card'><h2>Skills</h2>\n")
            self._write_skills(character, file, skill_config)
            file.write("</div>\n")
        file.write("<div class='grid-2'>\n")
        self._write_status_card(character, file)
        self._write_details_card(character, file)
        file.write("</div>\n")

    def _write_vitals(self, character: Character, file: TextIO) -> None:
        """The HP tracker, then AC, Initiative and Speed."""
        max_hp = character.calculate_hit_points()
        hp = _Counter("hp", max_hp, max_hp)
        # Temporary Hit Points don't stack, so the most a character gets at
        # once stays well under its Hit Point maximum.
        temp_hp = _Counter("hp-temp", max_hp, 0)
        file.write("<div class='vitals'>\n")
        file.write(
            "<div class='vital vital-hp'>"
            "<span class='vital-label'>Hit Points</span>"
            f"<div class='counter-row hp-main'>{hp.radios()}{hp.buttons([-1])}"
            f"<div class='hp-line'>{hp.number()}"
            f"<span class='hp-max'>/ {max_hp}</span></div>"
            f"{hp.buttons([1])}</div>"
            "<div class='hp-bar'><div class='hp-bar-fill'></div></div>"
            f"<div class='counter-row hp-temp'>{temp_hp.radios()}"
            "<span class='vital-label'>Temp HP</span>"
            f"<div class='hp-temp-controls'>{temp_hp.buttons([-1])}"
            f"{temp_hp.number()}{temp_hp.buttons([1])}</div></div></div>\n"
        )
        file.write(hp.css() + temp_hp.css() + _hp_bar_css(max_hp))
        ac_sub = (
            f"w/o shield {character.calculate_armor_class(ignore_shield=True)}"
            if self._has_shield_armor(character.armors)
            else ""
        )
        initiative_sub = ""
        if character.initiative_roll_condition in (
            DiceRollCondition.ADVANTAGE,
            DiceRollCondition.DISADVANTAGE,
        ):
            initiative_sub = character.initiative_roll_condition.value
        vitals = [
            ("AC", str(character.calculate_armor_class()), ac_sub),
            ("Initiative", f"{character.calculate_initiative():+}", initiative_sub),
            ("Speed", f"{character.calculate_speed()} ft", ""),
        ]
        for label, value, sub in vitals:
            file.write(
                f"<div class='vital'><span class='vital-label'>{label}</span>"
                f"<span class='vital-value'>{value}</span>"
                f"<span class='vital-sub'>{sub}</span></div>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_ability_cards(
        character: Character, file: TextIO, with_skills: bool
    ) -> None:
        """A card per ability: its modifier large and score small, then its
        saving throw and (with_skills) the skills that use it. A dot marks
        proficiency, two Expertise."""
        file.write("<div class='abilities'>\n")
        for ability in Ability:
            file.write(
                f"<div class='ability'><div class='ability-head'>"
                f"<span class='ability-name'>{ability.value}</span>"
                f"<span class='ability-score'>{character.get_ability_score(ability)}"
                "</span></div><div class='ability-mod'>"
                f"{character.get_ability_modifier(ability):+}</div>\n"
            )
            save_class = (
                " prof" if character.is_proficient_in_saving_throw(ability) else ""
            )
            file.write(
                _ability_row_html(
                    f"list-row save{save_class}",
                    "Saving Throw",
                    character.get_saving_throw_modifier(ability),
                    character.get_saving_throw_roll_condition(ability),
                )
            )
            skills = [
                skill
                for skill in Skill.list_sorted()
                if with_skills and character.get_skill_ability(skill) == ability
            ]
            for skill in skills:
                if character.has_expertise_in_skill(skill):
                    row_class = "list-row expert"
                elif character.is_proficient_in_skill(skill):
                    row_class = "list-row prof"
                else:
                    row_class = "list-row"
                file.write(
                    _ability_row_html(
                        row_class,
                        skill.value,
                        character.get_skill_modifier(skill),
                        character.get_skill_roll_condition(skill),
                    )
                )
            file.write("</div>\n")
        file.write("</div>\n")

    @staticmethod
    def _write_attacks_card(character: Character, file: TextIO) -> None:
        """A row per weapon: attack bonus, damage and its type. Under the
        name, the weapon's mastery property when the character has unlocked
        it (a Weapon Mastery feature), which opens to what it does."""
        if not character.weapons:
            return
        file.write(
            "<div class='card card-attacks'><h2>Weapon Attacks</h2>\n"
            "<table class='attacks'>"
        )
        file.write("<tr><th>Weapon</th><th>Hit</th><th>Damage</th></tr>")
        for weapon in character.weapons:
            damage_bonus = sum(
                part.value for part in weapon.get_damage_roll_breakdown(character)
            )
            damage = str(weapon.get_damage_roll(character).value)
            if damage_bonus:
                sign = "+" if damage_bonus > 0 else "-"
                damage += f" {sign} {abs(damage_bonus)}"
            damage += f" {weapon.damage_type.value}"
            for extra in weapon.extra_damage:
                damage += f" + {extra.format_damage()}"
            mastery = ""
            if weapon.mastery and weapon.has_mastery(character.weapon_masteries):
                mastery = (
                    "<details class='mastery'><summary>Mastery: "
                    f"{weapon.mastery.value}</summary>"
                    f"<div>{escape(weapon.mastery.description)}</div></details>"
                )
            attack_bonus = weapon.calculate_total_attack_roll_bonus_int(character)
            file.write(
                f"<tr><td><span class='row-name'>{escape(weapon.name)}</span>"
                f"{mastery}</td><td class='num'>{attack_bonus:+}</td>"
                f"<td>{escape(damage)}</td></tr>"
            )
        file.write("</table></div>\n")

    @staticmethod
    def _slot_kinds(
        character: Character,
    ) -> list[tuple[str, str, dict[int, int]]]:
        """(title, state key, slots by level) for Pact Magic and
        spell slots, the kinds the character has."""
        kinds = []
        if character.pact_magic_slots:
            kinds.append(("Pact Slot", "pact", character.pact_magic_slots))
        if character.spell_slots:
            kinds.append(("Spell Slot", "slot", character.spell_slots))
        return kinds

    def _write_status_card(self, character: Character, file: TextIO) -> None:
        """Hit Dice, Heroic Inspiration and the conditions the character
        has. Change shows a chip per condition it isn't immune to,
        Exhaustion and Death Saves, which otherwise show only while one is
        ticked. Works without scripts (see the CSS)."""
        file.write(
            "<div class='card card-status'><div class='card-head'><h2>Status</h2>"
            "<label class='status-edit'><input type='checkbox'>"
            "<span class='edit-off'>Change</span><span class='edit-on'>Done</span>"
            "</label></div>\n"
            "<div class='status-row'><span class='status-name'>Hit Dice</span>"
            f"{self._hit_dice_html(character)}</div>\n"
            "<div class='status-row'><label><input type='checkbox' "
            "data-key='inspiration'> Heroic Inspiration</label></div>\n"
            "<div class='status-row'><span class='status-name'>Conditions</span>"
            "<span class='status-none'>None</span><span class='condition-chips'>\n"
        )
        immune = character.condition_immunities()
        for condition in Condition.list_sorted():
            if condition == Condition.EXHAUSTION or condition in immune:
                continue
            # Ticking one of these ends Concentration.
            incapacitating = (
                " data-incapacitating='1'" if condition in _INCAPACITATING else ""
            )
            file.write(
                f"<label class='condition-chip'><input type='checkbox' "
                f"data-key='condition:{condition.value}'{incapacitating}>"
                f"{condition.value}</label>\n"
            )
        file.write("</span></div>\n")
        exhaustion_boxes = "".join(
            f"<input type='checkbox' class='use-box exhaustion' "
            f"data-key='exhaustion:{level}' title='Level {level}'>"
            for level in range(1, MAX_EXHAUSTION_LEVEL + 1)
        )
        file.write(
            "<div class='status-row status-more'><span class='status-name'>"
            f"Exhaustion</span><span class='box-row'>{exhaustion_boxes}</span>"
            "</div>\n<div class='status-row status-more'>"
            "<span class='status-name'>Death Saves</span><span class='death-saves'>"
        )
        for outcome in ("Successes", "Failures"):
            boxes = "".join(
                f"<input type='checkbox' class='use-box death-save' "
                f"data-key='death-{outcome.lower()}:{index}'>"
                for index in range(DEATH_SAVES_NEEDED)
            )
            file.write(
                f"<label>{outcome} <span class='box-row'>{boxes}</span></label>\n"
            )
        file.write("</span></div>\n</div>\n")

    def _write_details_card(self, character: Character, file: TextIO) -> None:
        """Proficiencies, languages, senses and the rest of the reference
        details, small."""
        file.write(
            "<div class='card card-details'><h2>Proficiencies &amp; Details</h2>\n"
        )
        file.write(
            "<div class='details'><div><span class='od-label'>Proficiency Bonus"
            f"</span>{character.get_proficiency_bonus():+}</div>\n"
        )
        for label, value in self._reference_details(character):
            if value:
                file.write(f"<div><span class='od-label'>{label}</span>{value}</div>\n")
        file.write("</div>\n</div>\n")

    @staticmethod
    def _hit_dice_html(character: Character) -> str:
        """A box per Hit Die, largest die first, ticked when spent; a long
        rest regains them all."""
        counts: dict[Die, int] = {}
        for start, end, character_class in character.get_class_level_segments():
            die = character_class.hit_die
            counts[die] = counts.get(die, 0) + end - start + 1
        return " ".join(
            f"<span class='slot-level'>{Dice(count, die)}</span>"
            + html.use_tracker_html(f"hit-dice:{die.name}", count)
            for die, count in sorted(counts.items(), reverse=True)
        )

    # ── Features section ──────────────────────────────────────────────────

    def _write_features_section(
        self, character: Character, file: TextIO, features: list[Feature]
    ) -> None:
        """The features as rows, grouped by when they're used (their
        trigger); then fighting styles and invocations."""
        for trigger, title in _TRIGGER_GROUPS:
            group = [feature for feature in features if feature.trigger is trigger]
            if not group:
                continue
            file.write(f"<div class='group'><h2>{title}</h2><div class='rows'>\n")
            for feature in group:
                self._write_feature_row(character, file, feature)
            file.write("</div></div>\n")
        if character.fighting_styles:
            file.write(
                "<div class='group'><h2>Fighting Styles</h2><div class='rows'>\n"
            )
            for style in character.fighting_styles:
                self._write_fighting_style_row(file, style)
            file.write("</div></div>\n")
        if character.invocations:
            invocations = sorted(
                (InvocationFactory.create(name) for name in character.invocations),
                key=lambda invocation: (invocation.level, invocation.name),
            )
            file.write("<div class='group'><h2>Invocations</h2><div class='rows'>\n")
            for invocation in invocations:
                self._write_invocation_row(file, invocation)
            file.write("</div></div>\n")

    @staticmethod
    def _write_plain_row(file: TextIO, name: str, meta: str, body_html: str) -> None:
        """A row with only a name and a label at its end, that opens to
        `body_html`."""
        file.write(
            "<details class='row'><summary class='row-head row-aligned'>"
            "<span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(name)}</span>"
            "<span class='row-chips'></span>"
            f"<span class='row-end'><span class='row-meta'>{escape(meta)}</span>"
            f"</span></summary><div class='row-body'>{body_html}</div></details>\n"
        )

    def _write_fighting_style_row(self, file: TextIO, style: FightingStyle) -> None:
        """One line with the style's name that opens to what it does: its
        improved description, or its text as written with --source-text."""
        improved = None if self.source_text else style.get_improved_description()
        if improved is not None:
            body_html = improved_description_to_html(improved)
        else:
            text = style.description().strip().removeprefix(f"{style.name}: ")
            body_html = f"<p>{escape(text)}</p>"
        self._write_plain_row(file, style.name, "", body_html)

    def _write_invocation_row(self, file: TextIO, invocation: Invocation) -> None:
        """One line - the invocation's name and the Warlock level it needs -
        that opens to its prerequisite and text."""
        level = f"Warlock Level {invocation.level}+" if invocation.level else ""
        paragraphs = []
        if invocation.prerequisite:
            paragraphs.append(
                f"<p class='row-meta'>Prerequisite: {escape(invocation.prerequisite)}</p>"
            )
        paragraphs += [
            f"<p>{escape(paragraph.strip())}</p>"
            for paragraph in invocation.description.split("\n")
            if paragraph.strip()
        ]
        self._write_plain_row(file, invocation.name, level, "".join(paragraphs))

    def _write_feature_row(
        self,
        character: Character,
        file: TextIO,
        feature: Feature,
    ) -> None:
        """One line - name, usage tags (none on a passive feature, which is
        never used), trigger chip, save DC, where it's from, its uses - that
        opens to the description, its dice now and its extensions."""
        # No trigger chip: the group the row is in says when it's used.
        chips = []
        if not feature.passive:
            chips.append(_usage_chips_html(usage_tags_in_order(feature.usage_tags)))
        dc = feature.calculate_dc(character)
        if dc is not None:
            chips.append(f"<span class='chip'>DC {dc}</span>")
        uses_html = (
            current_uses_html(feature, character) if feature.uses is not None else ""
        )
        file.write(
            "<details class='row'><summary class='row-head row-aligned'>"
            "<span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(feature.name)}</span>"
            f"<span class='row-chips'>{''.join(chips)}</span>"
            f"<span class='row-end'><span class='row-meta'>"
            f"{escape(feature_label(feature, character))}</span>{uses_html}</span>"
            "</summary><div class='row-body'>\n"
        )
        file.write(self._feature_body_html(character, feature))
        for _, extension in ordered_descendants(character, feature):
            extension_html = render_feature_description(
                extension, character, self.source_text
            )
            if extension_html is None:
                continue
            extension_uses = (
                current_uses_html(extension, character)
                if extension.uses is not None
                else ""
            )
            file.write(
                f"<div class='sub'><div class='sub-title'>{escape(extension.name)} "
                f"<span class='row-meta'>{escape(feature_label(extension, character))}"
                f"</span> {extension_uses}</div>{extension_html}"
                f"{self._dice_html(character, extension)}</div>\n"
            )
        file.write("</div></details>\n")

    def _feature_body_html(self, character: Character, feature: Feature) -> str:
        """The feature's duration and range, description and current dice."""
        activation = feature.activation
        facts = []
        if activation.duration_text is not None:
            facts.append(f"Duration: {activation.duration_text}")
        if activation.range is not None:
            shape = f" ({activation.range_shape})" if activation.range_shape else ""
            facts.append(f"Range: {activation.range}{shape}")
        facts_html = (
            f"<div class='row-meta'>{escape(' · '.join(facts))}</div>" if facts else ""
        )
        description = render_feature_description(feature, character, self.source_text)
        return f"{facts_html}{description or ''}{self._dice_html(character, feature)}"

    @staticmethod
    def _dice_html(character: Character, feature: Feature) -> str:
        """Each of the feature's dice as it rolls them at its level now."""
        lines = []
        for dice in feature.dice:
            note = (
                f" <span class='row-meta'>{escape(dice.note)}</span>"
                if dice.note
                else ""
            )
            lines.append(
                f"<div class='dice-line'>{escape(dice.label)}: "
                f"<b>{dice.at(character)}</b>{note}</div>"
            )
        return "".join(lines)

    # ── Items section ─────────────────────────────────────────────────────

    def _write_items_section(
        self, character: Character, file: TextIO, include_probability_tables: bool
    ) -> None:
        """The weapon attacks, the carrying meter and gold side by side,
        then a row per owned item, grouped, and the tool proficiencies."""
        entries = self._non_empty_equipment_entries(character)
        armors, weapons, items = self._collect_gear(entries)
        tool_proficiencies = character.tool_proficiencies()
        tools = self._match_owned_tools(tool_proficiencies, items)
        tool_ids = {id(match[0]) for _, match in tools if match is not None}
        owned = [_OwnedItem("armor", armor, 1, entry) for armor, entry in armors]
        owned += [_OwnedItem("weapon", weapon, 1, entry) for weapon, entry in weapons]
        for item, quantity, entry in items:
            if id(item) in tool_ids:
                group = "tool"
            elif item.category in _CONSUMABLE_CATEGORIES or item.is_consumable:
                group = "consumable"
            else:
                group = "gear"
            owned.append(_OwnedItem(group, item, quantity, entry))

        # The items in the order of their rows, which the carrying meter's
        # cells follow too. An item's place in it is its number, which ties
        # its Carried switch to its cells.
        listed = [
            thing
            for group, _ in _ITEM_GROUPS
            for thing in owned
            if thing.group == group
        ]

        self._write_attacks_card(character, file)
        file.write("<div class='items-top'>\n")
        self._write_carrying_card(character, file, listed)
        if character.current_gold is not None:
            self._write_gold_card(character.current_gold, file)
        file.write("</div>\n")

        if not owned and not tool_proficiencies:
            file.write("<div class='card'>No items.</div>\n")
        group_titles = dict(_ITEM_GROUPS)
        keys_used: dict[str, int] = {}
        for group, numbered in groupby(
            enumerate(listed), key=lambda pair: pair[1].group
        ):
            file.write(
                f"<div class='group'><h2>{group_titles[group]}</h2><div class='rows'>\n"
            )
            for number, thing in numbered:
                # Two of the same item each get their own saved switch.
                index = keys_used.get(thing.item.name, 0)
                keys_used[thing.item.name] = index + 1
                self._write_item_row(
                    character, file, thing, index, number, include_probability_tables
                )
            file.write("</div></div>\n")
        if tools:
            row_numbers = {
                id(thing.item): number for number, thing in enumerate(listed)
            }
            file.write(
                "<div class='group'><h2>Tool Proficiencies</h2><div class='rows'>\n"
            )
            for tool, match in tools:
                item_number = None if match is None else row_numbers[id(match[0])]
                self._write_tool_row(character, file, tool, item_number)
            file.write("</div></div>\n")

    @staticmethod
    def _write_tool_row(
        character: Character,
        file: TextIO,
        tool: ToolProficiency,
        item_number: Optional[int],
    ) -> None:
        """One line - name, ability, a link to the tool's item row (or "Not
        owned") and the check bonus - that opens to how the check is made
        and what the tool lets you Utilize and Craft. item_number is the
        owned tool's row in the Items section, None when it isn't owned."""
        bonus = character.get_ability_modifier(tool.ability)
        bonus += character.get_proficiency_bonus()
        chips = f"<span class='chip'>{tool.ability.short_name}</span>"
        if item_number is None:
            chips += "<span class='chip'>Not owned</span>"
            item_link = ""
        else:
            item_link = f"<a class='row-meta' href='#item-{item_number}'>In Tools</a>"
        body = io.StringIO()
        html.write_gear_line(body, ("Check", tool_check_formula(tool)))
        html.write_gear_line(body, ("Utilize", tool.utilize_text()))
        if tool.craftables:
            html.write_gear_line(body, ("Craft", tool.craft_text()))
        file.write(
            "<details class='row'><summary class='row-head row-aligned'>"
            "<span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(tool.name)}</span>"
            f"<span class='row-chips'>{chips}</span>"
            f"<span class='row-end'>{item_link}"
            f"<b class='tool-bonus'>{bonus:+}</b></span>"
            f"</summary><div class='row-body'>{body.getvalue()}</div></details>\n"
        )

    @staticmethod
    def _write_carrying_card(
        character: Character, file: TextIO, listed: list[_OwnedItem]
    ) -> None:
        """A meter with a cell per slot each carried item takes, over an
        empty slot per slot of capacity, then the slots used out of the
        capacity and where it comes from, a legend, and the attunement count.
        `listed` is the items in row order: an item's index in it is the
        number of its row and switch. Works without scripts (see the CSS)."""
        capacity = character.get_carrying_capacity()
        # A cell per slot of each one of a stack (copy), so the copies not
        # carried can hide on their own.
        cells = "".join(
            f"<a class='carry-cell g-{thing.group} carry-i{number} "
            f"carry-i{number}-c{copy}' "
            f"href='#item-{number}' title='{escape(thing.item.name)}'></a>"
            for number, thing in enumerate(listed)
            for copy in range(thing.quantity)
            for _ in range(thing.item.slots)
        )
        slots = "<span class='carry-slot'></span>" * capacity
        sources = " · ".join(
            f"{escape(source.source)} {source.value}"
            for source in character.get_carrying_capacity_sources()
        )
        file.write(
            "<div class='card carry-card'><h2>Carrying</h2>\n"
            f"<div class='carry-meter'><div class='carry-items'>{cells}</div>"
            f"<div class='carry-slots'>{slots}</div></div>\n"
            "<div class='carry-line'><span class='carry-total'>"
            f"<b class='carry-used'></b> / {capacity} slots</span>"
            f"<span class='carry-sources'>{sources}</span></div>\n"
        )
        # A stored item's cells hide, and the cells after them close up. Of
        # a stack, copy n hides while fewer than n + 1 are carried.
        rules = []
        for number, thing in enumerate(listed):
            if not thing.slots:
                continue
            if thing.quantity == 1:
                rules.append(
                    f"body:has(#carry-{number}:not(:checked)) .carry-i{number} "
                    "{ display: none; }\n"
                )
                continue
            counter = thing.carried_counter(number)
            rules += [
                f"{counter.below_selector(copy + 1)} .carry-i{number}-c{copy} "
                "{ display: none; }\n"
                for copy in range(thing.quantity)
            ]
        file.write(f"<style>\n{''.join(rules)}</style>\n")
        groups_present = {thing.group for thing in listed}
        legend = "".join(
            f"<span><i class='g-{group}'></i>{title}</span>"
            for group, title in _ITEM_GROUPS
            if group in groups_present
        )
        file.write(f"<div class='carry-legend'>{legend}</div>\n")
        if any(thing.item.requires_attunement for thing in listed):
            file.write(
                "<div class='attune-line'>Attuned <b id='attune-count' "
                f"data-max='{MAX_ATTUNED_ITEMS}'>0</b> / {MAX_ATTUNED_ITEMS}</div>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_gold_card(gold: float, file: TextIO) -> None:
        """The character's gold in whole GP, starting at the build's running
        total (rounded down, and 0 for a build that overspent), with buttons
        to spend or gain it, up to _GOLD_HEADROOM more than that."""
        start = max(0, int(gold))
        counter = _Counter("gold", start + _GOLD_HEADROOM, start)
        file.write(
            "<div class='card'><h2>Gold</h2><div class='gold-line'>"
            f"{counter.number()}<span>GP</span></div>"
            f"<div class='counter-row'>{counter.radios()}"
            "<span class='counter-caption'>Spend</span>"
            f"{counter.buttons([-100, -10, -1])}</div>"
            "<div class='counter-row'><span class='counter-caption'>Gain</span>"
            f"{counter.buttons([1, 10, 100])}</div></div>\n"
        )
        file.write(counter.css())

    def _write_item_row(
        self,
        character: Character,
        file: TextIO,
        thing: _OwnedItem,
        index: int,
        number: int,
        include_probability_tables: bool,
    ) -> None:
        """One line - the Carried switch (for a stack, how many of it are
        carried), name, rarity, an Attuned toggle, where it came from and its
        slots as pips - that opens to the item's card. index tells two of the
        same item apart in the saved state; number is its place in the Items
        section, which ties its switch to its cells in the carrying meter."""
        item = thing.item
        key = f"{item.name}:{index}"
        if thing.quantity == 1:
            carried = (
                "<label class='switch' title='Carried'>"
                f"<input type='checkbox' class='carry-toggle' id='carry-{number}' "
                f"data-key='carry:{escape(key)}' checked><span></span></label>"
            )
        else:
            counter = thing.carried_counter(number, saved_as=f"carry:{key}")
            carried = (
                "<span class='counter-row carry-count' title='Carried'>"
                f"{counter.radios()}{counter.buttons([-1])}"
                f"<span class='carry-of'>{counter.number()}/{thing.quantity}</span>"
                f"{counter.buttons([1])}</span>"
            )
            file.write(counter.css())
        chips = []
        _, rarity, _ = html.item_type_rarity_price(item)
        if rarity != "Common":
            chips.append(f"<span class='chip'>{rarity}</span>")
        if item.requires_attunement:
            chips.append(
                "<label class='attune-chip'><input type='checkbox' "
                f"class='attune-toggle' data-key='attune:{escape(key)}'>Attuned</label>"
            )
        pips = "".join(
            f"<span class='pip g-{thing.group}'></span>" for _ in range(thing.slots)
        )
        # Where it came from, for gear acquired after Starting Equipment
        # (most of it is from there, and saying so on every row is noise).
        ownership = ""
        if thing.entry is not character.starting_equipment_entry:
            ownership = self._ownership_tags(
                item, thing.entry, character.starting_equipment_entry
            )
        file.write(
            f"<details class='row item-row' id='item-{number}'>"
            f"<summary class='row-head'>{carried}"
            f"<span class='row-name'>{escape(item.name)}</span>{''.join(chips)}"
            f"<span class='row-end'><span class='row-meta'>{ownership}</span>"
            f"<span class='pips' title='{thing.slots} slot(s)'>{pips}</span></span>"
            "</summary><div class='row-body'>"
            f"{self._item_card_html(character, thing, include_probability_tables)}"
            "</div></details>\n"
        )

    def _item_card_html(
        self, character: Character, thing: _OwnedItem, include_probability_tables: bool
    ) -> str:
        """The printable sheet's card for the item (its header hidden by the
        row's CSS): an attack card for a weapon, the AC for armor, the spell
        for a scroll, the effect for a potion, else type, cost and text."""
        card = io.StringIO()
        item = thing.item
        if isinstance(item, AbstractWeapon):
            write_weapons_to_file(
                [item],
                character,
                card,
                include_probability_tables,
                weapon_masteries=character.weapon_masteries,
                name_tags=[""],
            )
        elif isinstance(item, AbstractArmor):
            write_armors_to_file([item], card, [""])
        elif item.category == ItemCategory.SCROLL:
            self._write_scroll_body(card, item)
        elif item.category == ItemCategory.POTION:
            self._write_potion_body(card, item)
        else:
            html.write_item_cards(
                card,
                None,
                [
                    (
                        escape(item.name),
                        item.description_text,
                        item.slots,
                        *html.item_type_rarity_price(item),
                    )
                ],
            )
        return card.getvalue()

    # ── Spells section ────────────────────────────────────────────────────

    def _write_spells_section(self, character: Character, file: TextIO) -> None:
        """Save DC and attack bonus per casting ability, slots, then the
        spells as rows grouped by level."""
        file.write("<div class='vitals'>\n")
        proficiency = character.get_proficiency_bonus()
        abilities = sorted(
            {grant.ability for grant in character.spells}, key=lambda a: a.value
        )
        for ability in abilities:
            modifier = character.get_ability_modifier(ability)
            dc = save_dc(modifier, proficiency) + character.spell_save_dc_bonus
            file.write(
                f"<div class='vital'><span class='vital-label'>{ability.short_name} "
                f"Save DC</span><span class='vital-value'>{dc}</span></div>"
                f"<div class='vital'><span class='vital-label'>{ability.short_name} "
                f"Attack</span><span class='vital-value'>"
                f"{modifier + proficiency:+}</span></div>\n"
            )
        file.write("</div>\n")
        slot_kinds = self._slot_kinds(character)
        if slot_kinds:
            file.write("<div class='card'><h2>Slots</h2><div class='slots'>\n")
            for title, key, slots in slot_kinds:
                for level, count in slots.items():
                    file.write(
                        f"<span><span class='slot-level'>{title} {level}</span>"
                        + html.use_tracker_html(f"{key}:{level}", count)
                        + "</span>\n"
                    )
            file.write("</div></div>\n")
        if not character.spells:
            return
        spells = sorted(
            (self._spell_of(character, grant) for grant in character.spells),
            key=lambda spell: (spell.level, spell.name),
        )
        for level, group in groupby(spells, key=lambda spell: spell.level):
            file.write(
                f"<div class='group'><h2>{_spell_level_title(level)}</h2>"
                "<div class='rows'>\n"
            )
            for spell in group:
                self._write_spell_row(file, spell)
            file.write("</div></div>\n")

    @staticmethod
    def _spell_of(character: Character, grant: SpellGrant) -> Spell:
        return grant.spell(
            grant.ability, grant.ruling, spell_source_label(grant, character)
        )

    def _write_spell_row(self, file: TextIO, spell: Spell) -> None:
        """One line - name, usage tags, Concentration and Ritual, casting
        time and range - that opens to the spell's card."""
        # A Concentration spell shows its Concentrate button instead of a chip.
        chips = [_usage_chips_html(usage_tags_in_order(spell.usage_tags))]
        if spell.is_ritual:
            chips.append("<span class='chip'>Ritual</span>")
        body = io.StringIO()
        # The row shows the usage tags, so the card under it doesn't repeat them.
        write_spell_to_file(
            spell, body, source_text=self.source_text, show_usage_tags=False
        )
        row_attributes = ""
        concentrate_button = ""
        if spell.is_concentration:
            row_attributes = f" id='{_spell_row_id(spell.name)}'"
            concentrate_button = (
                f"<label class='conc-button' title='{escape(spell.duration)}'>"
                "<input type='radio' class='conc-radio' name='concentration' "
                f"value='{escape(spell.name)}'><span class='conc-off'>Concentrate</span>"
                "<span class='conc-on'>Concentrating</span></label>"
            )
        file.write(
            f"<details class='row'{row_attributes}>"
            "<summary class='row-head row-aligned'><span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(spell.name)}</span>"
            f"<span class='row-chips'>{''.join(chips)}</span>"
            f"<span class='row-end'><span class='row-meta'>{escape(spell.casting_time)}"
            f" · {escape(spell.range)}</span>{concentrate_button}</span></summary>"
            f"<div class='row-body'>{body.getvalue()}</div></details>\n"
        )
