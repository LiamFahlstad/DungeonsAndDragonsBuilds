"""The interactive character sheet: one HTML page for the screen, never
printed, showing the character as it is at its current level.

Where the printable sheet (character_sheet_writers.HtmlCharacterSheetWriter)
lists every level's uses and dice so it survives a level-up, this page shows
today's numbers. It opens on an overview (vitals, abilities, attacks, skills,
and every limited resource in one panel) and lists features and spells as
one-line rows that open on a click. HP, uses, slots, conditions and death
saves are clickable, Short Rest / Long Rest buttons restore them, and the
browser's localStorage keeps that state between visits. It is rewritten on
every run instead of reprinted. run_character_creator.py --interactive
writes it.
"""

import io
import pathlib
from html import escape
from itertools import groupby
from typing import NamedTuple, Optional, TextIO

from combat_effects.rules_conditions import conditions_with
from engine.character.character import Character
from engine.character.inventory import EquipmentEntry
from engine.character.known_spells import SpellGrant
from engine.features.feature import Feature, FeatureTrigger
from engine.features.feature_labels import feature_label
from engine.features.feature_tags import UsageTag
from engine.items.armor import AbstractArmor
from engine.items.item import Item, ItemCategory
from engine.items.weapon import AbstractWeapon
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
from sheets.character_sheet_writers import HtmlCharacterSheetWriter, get_output_folder
from sheets.feature_cards import current_uses_html, render_feature_description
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

# The Features tab's groups, in order: when a feature is used (its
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
# The Items tab's groups, in order: (key, title). The key names the group's
# colour in the carrying meter (.g-<key>).
_ITEM_GROUPS = [
    ("armor", "Armor"),
    ("weapon", "Weapons"),
    ("tool", "Tools"),
    ("consumable", "Consumables"),
    ("gear", "Gear"),
]
_CONSUMABLE_CATEGORIES = (ItemCategory.SCROLL, ItemCategory.POTION)


class _OwnedItem(NamedTuple):
    """One item the character owns, as the Items tab lists it."""

    group: str
    item: Item
    quantity: int
    entry: EquipmentEntry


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
.tabs { display: flex; gap: 2px; background: #e4ded5; border-radius: 8px; padding: 3px; }
.tab-button { border: none; background: transparent; border-radius: 6px;
  padding: 5px 14px; cursor: pointer; font: inherit; color: #6b6156; }
.tab-button.active { background: #fff; color: #26221d; font-weight: 600;
  box-shadow: 0 1px 2px rgba(0,0,0,.12); }
.spacer { flex: 1; }
.rest-button { border: 1px solid #cfc6b9; background: #fff; border-radius: 6px;
  padding: 5px 12px; cursor: pointer; font: inherit; }
.rest-button:hover { background: #faf7f2; }
/* Tabs only with scripts on: a preview without JavaScript (iOS Quick Look)
   shows every section, one after the other. */
html.js .tab-section { display: none; }
html.js .tab-section.active { display: block; }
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
.hp-line { display: flex; align-items: baseline; gap: 6px; }
.hp-line input { width: 64px; font-size: 24px; font-weight: 700; border: 1px solid #ddd6cc;
  border-radius: 6px; text-align: center; padding: 0; }
.hp-max { font-size: 18px; color: #8a7f72; }
.hp-temp { margin-left: auto; font-size: 12px; color: #8a7f72; }
.hp-temp input { width: 44px; font-size: 14px; border: 1px solid #ddd6cc; border-radius: 6px;
  text-align: center; }
.hp-bar { height: 6px; background: #eee8df; border-radius: 3px; margin: 6px 0; overflow: hidden; }
.hp-bar-fill { height: 100%; background: #4f9a5b; transition: width .2s; }
.hp-actions { display: flex; gap: 6px; }
.hp-actions input { width: 70px; border: 1px solid #ddd6cc; border-radius: 6px; padding: 3px 6px; }
.hp-actions button { border: 1px solid #cfc6b9; background: #fff; border-radius: 6px;
  cursor: pointer; padding: 3px 10px; }

.abilities { display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-bottom: 14px; }
.ability { background: #fff; border-radius: 10px; padding: 8px 4px; text-align: center;
  box-shadow: 0 1px 3px rgba(0,0,0,.07); }
.ability-name { font-size: 11px; letter-spacing: .08em; color: #8a7f72; font-weight: 600; }
.ability-mod { font-size: 24px; font-weight: 700; }
.ability-foot { font-size: 11px; color: #8a7f72; }
.ability-foot b { color: #26221d; }
.save-prof b { color: #2f6fb3; }

.list { display: grid; grid-template-columns: 1fr 1fr; column-gap: 18px; }
.list-row { display: flex; justify-content: space-between; padding: 3px 0;
  border-bottom: 1px solid #f1ece5; }
.list-row .muted { color: #a59a8d; font-size: 11px; margin-left: 4px; }
.list-row.prof .name::before { content: "●"; color: #2f6fb3; font-size: 9px; margin-right: 5px; }
.list-row.expert .name::before { content: "●●"; color: #2f6fb3; font-size: 9px; margin-right: 5px; }
.list-row:not(.prof):not(.expert) .name { padding-left: 11px; }
.num { font-weight: 700; font-variant-numeric: tabular-nums; }

table.attacks { width: 100%; border-collapse: collapse; }
table.attacks th { text-align: left; font-size: 11px; color: #8a7f72; font-weight: 600;
  text-transform: uppercase; letter-spacing: .05em; padding: 0 6px 4px 0; }
table.attacks td { padding: 5px 6px 5px 0; border-top: 1px solid #f1ece5; }

.resource { display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 5px 0; border-bottom: 1px solid #f1ece5; }
.resource:last-child { border-bottom: none; }
.resource-name { font-weight: 600; }
.resource-note { font-size: 11px; color: #a59a8d; }
.use-tracker { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 4px; }
.use-box { appearance: none; width: 16px; height: 16px; margin: 0; cursor: pointer;
  border: 2px solid #8a7f72; border-radius: 4px; background: #fff; }
.use-box:checked { background: #c4553a; border-color: #c4553a; }
.use-none { font-size: 11px; color: #a59a8d; }
.use-label { display: none; }

.status-row { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; margin-bottom: 10px; }
.status-row label { display: inline-flex; align-items: center; gap: 4px; }
.status-row input[type=number] { width: 40px; border: 1px solid #ddd6cc; border-radius: 6px; text-align: center; }
.condition-chips { display: flex; flex-wrap: wrap; gap: 4px; }
.condition-chip { border: 1px solid #ddd6cc; border-radius: 12px; padding: 1px 9px;
  cursor: pointer; user-select: none; font-size: 12px; color: #6b6156; }
.condition-chip input { display: none; }
.condition-chip:has(input:checked) { background: #c4553a; color: #fff; border-color: #c4553a; }
.details { display: flex; flex-direction: column; gap: 4px; font-size: 12px; }
.details .od-label { color: #8a7f72; display: inline-block; min-width: 110px; }

.search { width: 100%; box-sizing: border-box; padding: 8px 12px; border: 1px solid #ddd6cc;
  border-radius: 8px; font: inherit; margin-bottom: 12px; background: #fff; }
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
.row-body { padding: 2px 14px 12px 32px; line-height: 1.45; }
.row-body .spell-entry { border: none; box-shadow: none; padding: 0; margin: 0; background: none; }
.row-body .spell-name { display: none; }
.sub { margin-top: 10px; padding-left: 10px; border-left: 3px solid #b9cde3; }
.sub-title { font-weight: 600; font-size: 13px; }
.dice-line { margin-top: 6px; font-size: 13px; }
.chip { font-size: 11px; border-radius: 10px; padding: 1px 7px; background: #eee8df; color: #6b6156; }
.chip-action { background: #e3eefa; color: #2f6fb3; }
.chip-bonus_action { background: #f0e6fa; color: #7a43b0; }
.chip-reaction { background: #fbeadf; color: #b0562a; }
/* Usage tags on spell rows: filled, in the spell cards' colors. */
.utag { font-weight: 600; color: #fff; }
.utag-damage { background: #c23b3b; }
.utag-heal { background: #2a9d5f; }
.utag-buff { background: #4a6fd4; }
.utag-control { background: #b8447a; }
.utag-utility { background: #6b7280; }
.utag-summon { background: #8b5cf6; }
.sort-toggle { display: flex; align-items: center; gap: 6px; margin: -4px 0 12px;
  font-size: 12px; color: #8a7f72; }
.sort-toggle input { display: none; }
.sort-toggle span { border: 1px solid #ddd6cc; border-radius: 12px; padding: 2px 10px;
  cursor: pointer; color: #6b6156; background: #fff; }
.sort-toggle input:checked + span { background: #6b6156; color: #fff; border-color: #6b6156; }
.filtered-out { display: none !important; }
.slots { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.slot-level { font-size: 12px; color: #8a7f72; margin-right: 6px; }

/* Concentration: a pulsing pill in the top bar on every tab, the spell's row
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
.carry-head { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.carry-head h2 { margin: 0; }
.carry-total { font-size: 14px; color: #6b6156; }
.carry-total b { font-size: 22px; color: #26221d; }
.carry-status { margin-left: auto; font-size: 12px; font-weight: 600; padding: 2px 10px; border-radius: 10px; }
.carry-status.ok { background: #e5f3e7; color: #2f7a3b; }
.carry-status.full { background: #fff4d6; color: #8a6a00; }
.carry-status.over { background: #fbe3dc; color: #b03a1e; }
.carry-meter { display: flex; flex-wrap: wrap; gap: 10px 16px; margin: 12px 0 8px; }
.carry-source[hidden] { display: none; }
.carry-cells { display: flex; flex-wrap: wrap; gap: 2px; }
.carry-cell { width: 22px; height: 22px; border-radius: 4px; background: #f6f2ec;
  border: 1px dashed #cfc6b9; box-sizing: border-box; }
.carry-cell[data-group] { border: none; cursor: pointer; }
.carry-cell.first:not(:first-child) { margin-left: 5px; }
.carry-source-label { font-size: 11px; color: #8a7f72; margin-top: 3px; }
.carry-over .carry-cell { box-shadow: inset 0 0 0 2px #fff, 0 0 0 2px #c4553a; }
.carry-over .carry-source-label { color: #c4553a; font-weight: 600; }
.g-armor { background: #2f6fb3; } .g-weapon { background: #c4553a; }
.g-tool { background: #b7791f; } .g-consumable { background: #7a43b0; }
.g-gear { background: #4f9a5b; }
.carry-legend { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 11px; color: #8a7f72; }
.carry-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px;
  margin-right: 4px; vertical-align: -1px; }
.attune-line { margin-top: 10px; font-size: 13px; }
.attune-line.over b { color: #c4553a; }
.gold-line { display: flex; align-items: baseline; gap: 6px; margin-bottom: 8px; }
.gold-line input { width: 120px; font-size: 22px; font-weight: 700; border: 1px solid #ddd6cc;
  border-radius: 6px; text-align: center; }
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
.item-row.not-carried .row-name { color: #a59a8d; }
.item-row.not-carried .row-name::after { content: " · stored"; font-weight: 400; font-size: 12px; }
.item-row.not-carried .pips { opacity: .3; }
.row-meta .wtag { border: none; background: none; padding: 0; margin: 0 0 0 6px;
  font-size: 11px; color: #a59a8d; }
.attune-chip { border: 1px solid #ddd6cc; border-radius: 12px; padding: 1px 8px; cursor: pointer;
  font-size: 11px; color: #6b6156; }
.attune-chip input { display: none; }
.attune-chip:has(input:checked) { background: #7a43b0; color: #fff; border-color: #7a43b0; }
.row-body .gear-header, .row-body h3 { display: none; }
.row-body .gear-entry, .row-body .weapon-entry, .row-body .armor-entry { border: none;
  box-shadow: none; padding: 0; margin: 0; background: none; }

/* Phones: tabs in a bar at the bottom within thumb reach, everything in one
   column, bigger tap targets, and 16px inputs so iOS doesn't zoom on focus. */
@media (max-width: 640px) {
  body.interactive { padding: 0 10px 84px; font-size: 15px; }
  .topbar { gap: 8px; padding: 8px 0; margin-bottom: 10px; }
  .who-name { font-size: 18px; }
  .rest-button { padding: 8px 10px; font-size: 13px; }
  .tabs { position: fixed; left: 0; right: 0; bottom: 0; z-index: 30; border-radius: 0;
    padding: 6px 6px calc(6px + env(safe-area-inset-bottom)); background: #fff;
    border-top: 1px solid #ddd6cc; box-shadow: 0 -2px 8px rgba(0,0,0,.06); }
  .tab-button { flex: 1; padding: 10px 0; font-size: 14px; }
  .tab-button.active { background: #26221d; color: #fff; box-shadow: none; }
  .vitals { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
  .vital { min-width: 0; padding: 8px 4px; }
  .vital-hp { grid-column: 1 / -1; min-width: 0; padding: 10px 12px; }
  .vital-label { font-size: 10px; letter-spacing: .03em; }
  .vital-value { font-size: 20px; }
  .abilities { grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .grid-2 { grid-template-columns: 1fr; gap: 10px; }
  .card { padding: 12px; margin-bottom: 10px; }
  .list { grid-template-columns: 1fr; }
  .list-row { padding: 6px 0; }
  input, .search { font-size: 16px !important; }
  .hp-actions input { flex: 1; }
  .hp-actions button { padding: 8px 16px; font-size: 15px; }
  .use-box { width: 24px; height: 24px; }
  .use-tracker { gap: 6px; }
  .row-head { padding: 12px; }
  .row-body { padding: 2px 12px 14px 12px; }
  .condition-chip { padding: 6px 12px; font-size: 13px; }
  .status-row { gap: 12px; }
  table.attacks th:nth-child(4), table.attacks td:nth-child(4) { display: none; }
  /* One column, in order of use at the table: what you spend first. */
  .grid-2 > div { display: contents; }
  .card-resources { order: 1; }
  .card-attacks { order: 2; }
  .card-status { order: 3; }
  .card-skills { order: 4; }
  .card-details { order: 5; }
  .topbar { flex-wrap: wrap; }
  .conc-pill { order: 10; flex-basis: 100%; justify-content: space-between;
    padding: 8px 6px 8px 12px; font-size: 14px; }
  .conc-label { display: inline; }
  .conc-check { left: 10px; right: 10px; top: auto; bottom: 76px; width: auto; }
  .toast { bottom: 84px; }
  .conc-button { padding: 6px 10px; font-size: 13px; }
  .items-top { grid-template-columns: 1fr; gap: 0; }
  .carry-cell { width: 26px; height: 26px; }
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
const setOn = (el, value) => { if (el.type === "checkbox") el.checked = value; else el.value = value; };

// A tracker can show in two places (Overview and its feature row): every
// element with the same data-key shows the same value.
function setKey(key, value) {
  state[key] = value;
  document.querySelectorAll("[data-key]").forEach(el => {
    if (el.dataset.key === key) setOn(el, value);
  });
}
function saveAll() {
  document.querySelectorAll("[data-key]").forEach(el => state[el.dataset.key] = valueOf(el));
  persist();
  updateHpBar();
}
function load() {
  document.querySelectorAll("[data-key]").forEach(el => {
    if (state[el.dataset.key] !== undefined) setOn(el, state[el.dataset.key]);
  });
  updateHpBar();
}

const hp = () => document.getElementById("hp-current");
const tempHp = () => document.getElementById("hp-temp");
function updateHpBar() {
  const fill = document.getElementById("hp-bar-fill");
  const ratio = Math.max(0, Math.min(1, (parseInt(hp().value) || 0) / parseInt(hp().max)));
  fill.style.width = (ratio * 100) + "%";
  fill.style.background = ratio > .5 ? "#4f9a5b" : ratio > .25 ? "#d9a400" : "#c4553a";
}
function changeHp(sign) {
  const amountInput = document.getElementById("hp-amount");
  let amount = parseInt(amountInput.value) || 0;
  let current = parseInt(hp().value) || 0;
  if (sign < 0) {
    const temp = parseInt(tempHp().value) || 0;
    const absorbed = Math.min(temp, amount);
    tempHp().value = temp - absorbed;
    current = Math.max(0, current - (amount - absorbed));
  } else {
    current = Math.min(parseInt(hp().max), current + amount);
  }
  hp().value = current;
  amountInput.value = "";
  saveAll();
  if (sign < 0) concentrationDamage(amount, current);
}

function rest(kind) {
  if (!confirm("Take a " + kind + " rest?")) return;
  document.querySelectorAll(".use-tracker").forEach(tracker => {
    const reset = tracker.dataset.reset;
    const boxes = [...tracker.querySelectorAll("input")];
    if (reset === "short" || (reset === "long" && kind === "long")) {
      boxes.forEach(box => box.checked = false);
    } else if (reset === "long" && kind === "short") {
      let regain = parseInt(tracker.dataset.shortRegain) || 0;
      boxes.reverse().forEach(box => {
        if (box.checked && regain > 0) { box.checked = false; regain--; }
      });
    }
  });
  if (kind === "long") {
    hp().value = hp().max;
    tempHp().value = 0;
    document.querySelectorAll(".death-save").forEach(box => box.checked = false);
    const exhaustion = document.getElementById("exhaustion");
    exhaustion.value = Math.max(0, (parseInt(exhaustion.value) || 0) - 1);
    endConcentration();
  }
  saveAll();
}

function showTab(name) {
  if (!document.getElementById("tab-" + name)) name = "overview";
  document.querySelectorAll(".tab-section").forEach(section =>
    section.classList.toggle("active", section.id === "tab-" + name));
  document.querySelectorAll(".tab-button").forEach(button =>
    button.classList.toggle("active", button.dataset.tab === name));
  state["active-tab"] = name;
  persist();
}

function filterRows(input) {
  const query = input.value.toLowerCase();
  const section = input.closest(".tab-section");
  section.querySelectorAll(".row").forEach(row =>
    row.classList.toggle("filtered-out",
      query !== "" && !row.textContent.toLowerCase().includes(query)));
  section.querySelectorAll(".group").forEach(group =>
    group.classList.toggle("filtered-out",
      group.querySelector(".row:not(.filtered-out)") === null));
}

// The rows of a list ("spell-list", "feature-list") regrouped by its default
// grouping (spells' "level", features' "trigger") or by "usage" (a row's
// first usage tag): each row carries its rank and group title for both, and
// its index in the page's order. Moving the rows keeps them open, their
// trackers filled and a spell concentrated on.
function sortRows(listId, by) {
  const list = document.getElementById(listId);
  if (!list) return;
  const rank = row => Number(row.dataset[by + "Rank"]);
  const rows = [...list.querySelectorAll(":scope > .group > .rows > .row")].sort((a, b) =>
    rank(a) - rank(b) || a.dataset.index - b.dataset.index);
  list.replaceChildren();
  let title = null, rowsBox = null;
  rows.forEach(row => {
    if (row.dataset[by + "Title"] !== title) {
      title = row.dataset[by + "Title"];
      const group = document.createElement("div");
      group.className = "group";
      const heading = document.createElement("h2");
      heading.textContent = title;
      rowsBox = document.createElement("div");
      rowsBox.className = "rows";
      group.append(heading, rowsBox);
      list.append(group);
    }
    rowsBox.append(row);
  });
  document.querySelectorAll(`input[name=${listId}-sort]`).forEach(radio =>
    radio.checked = radio.value === by);
  state["sort:" + listId] = by;
  persist();
  filterRows(list.closest(".tab-section").querySelector(".search"));
}

// ── Carrying ──
// Every carried item fills its slots in the meter, source by source, in
// list order; whatever doesn't fit spills into the red Over group.
function renderCarrying() {
  const meter = document.getElementById("carry-meter");
  if (!meter) return;
  const pieces = [];
  document.querySelectorAll(".item-row").forEach(row => {
    const carried = row.querySelector(".carry-toggle").checked;
    row.classList.toggle("not-carried", !carried);
    if (!carried) return;
    const slots = parseInt(row.dataset.slots) || 0;
    for (let i = 0; i < slots; i++) pieces.push({row, first: i === 0});
  });
  const cell = piece => {
    const element = document.createElement("span");
    element.className = "carry-cell";
    if (piece) {
      element.dataset.group = piece.row.dataset.group;
      element.classList.add("g-" + piece.row.dataset.group);
      if (piece.first) element.classList.add("first");
      element.title = piece.row.dataset.name;
      element.onclick = () => openRow(piece.row);
    }
    return element;
  };
  let next = 0;
  meter.querySelectorAll(".carry-source:not(.carry-over) .carry-cells").forEach(cells => {
    const count = parseInt(cells.dataset.count);
    cells.replaceChildren(...Array.from({length: count}, () => cell(pieces[next++])));
  });
  const over = pieces.slice(next);
  const overSource = meter.querySelector(".carry-over");
  overSource.hidden = over.length === 0;
  overSource.querySelector(".carry-cells").replaceChildren(...over.map(cell));
  const capacity = parseInt(meter.dataset.capacity);
  const used = pieces.length;
  document.getElementById("carry-used").textContent = used;
  const status = document.getElementById("carry-status");
  status.textContent = used > capacity ? "Over by " + (used - capacity)
    : used === capacity ? "Full" : (capacity - used) + " free";
  status.className = "carry-status " + (used > capacity ? "over" : used === capacity ? "full" : "ok");
}
function openRow(row) {
  row.open = true;
  row.scrollIntoView({behavior: "smooth", block: "center"});
}
function renderAttunement() {
  const counter = document.getElementById("attune-count");
  if (!counter) return;
  const attuned = document.querySelectorAll(".attune-toggle:checked").length;
  counter.textContent = attuned;
  counter.parentElement.classList.toggle("over", attuned > parseInt(counter.dataset.max));
}
function changeGold(sign) {
  const gold = document.getElementById("gold");
  const amountInput = document.getElementById("gold-amount");
  const amount = parseFloat(amountInput.value) || 0;
  const result = Math.round(((parseFloat(gold.value) || 0) + sign * amount) * 100) / 100;
  if (result < 0) { toast("Not enough gold: you have " + gold.value + " GP."); return; }
  gold.value = result;
  amountInput.value = "";
  saveAll();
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
  showTab("spells");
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
  if (el.dataset && el.dataset.key) { setKey(el.dataset.key, valueOf(el)); persist(); updateHpBar(); }
  if (el.name === "concentration") concentrationChanged(el);
  renderCarrying();
  renderAttunement();
  if (el.checked && el.dataset.incapacitating) {
    endConcentration(el.parentElement.textContent.trim() + " gives Incapacitated");
  }
});
load();
setConcentration(state["concentration"] || "");
["spell-list", "feature-list"].forEach(listId => {
  if (state["sort:" + listId] === "usage") sortRows(listId, "usage");
});
renderCarrying();
renderAttunement();
showTab(location.hash.slice(1) || state["active-tab"] || "overview");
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


def _spell_level_title(level: int) -> str:
    """The heading of a level's group of spells."""
    return "Cantrips" if level == 0 else f"Level {level}"


def _usage_chips_html(tags: list[UsageTag]) -> str:
    """A filled chip per usage tag, for a spell's or feature's row."""
    return "".join(
        f"<span class='chip utag utag-{tag}'>{USAGE_TAG_LABELS[tag]}</span>"
        for tag in tags
    )


def _sort_toggle_html(list_id: str, default: str, default_label: str) -> str:
    """The "Sort by" toggle over the rows in #list_id: their default
    grouping (the one the page is written in) or by usage (sortRows)."""

    def option(value: str, label: str, checked: str) -> str:
        return (
            f"<label><input type='radio' name='{list_id}-sort' value='{value}'"
            f"{checked} onchange=\"sortRows('{list_id}', this.value)\">"
            f"<span>{label}</span></label>"
        )

    return (
        "<div class='sort-toggle'>Sort by "
        + option(default, default_label, " checked")
        + option("usage", "Usage", "")
        + "</div>\n"
    )


def _row_sort_attributes(
    index: int, default: str, rank: int, title: str, tags: list[UsageTag]
) -> str:
    """The data attributes sortRows regroups a row by: its index in the
    page's order, its rank and group title in the default grouping, and
    in the usage one, where it sits under its first tag (untagged last)."""
    if tags:
        usage_rank = list(USAGE_TAG_LABELS).index(tags[0])
        usage_title = USAGE_TAG_LABELS[tags[0]]
    else:
        usage_rank = len(USAGE_TAG_LABELS)
        usage_title = "Untagged"
    return (
        f" data-index='{index}'"
        f" data-{default}-rank='{rank}' data-{default}-title='{escape(title)}'"
        f" data-usage-rank='{usage_rank}' data-usage-title='{usage_title}'"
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
        tabs = [("overview", "Overview"), ("features", "Features")]
        if has_spells:
            tabs.append(("spells", "Spells"))
        tabs.append(("items", "Items"))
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
            file.write(
                "<script>document.documentElement.classList.add('js')</script>\n"
            )
            file.write(self._get_css_style())
            file.write(f"<style>{INTERACTIVE_CSS}</style>\n")
            file.write(_concentration_pill_css(concentration_spells))
            file.write("</head>\n")
            file.write(
                f"<body class='interactive' "
                f"data-sheet='{escape(pathlib.Path(output_folder).name)}'>\n"
            )
            self._write_topbar(character, file, tabs, concentration_spells)
            self._write_concentration_check(character, file)

            file.write("<section class='tab-section' id='tab-overview'>\n")
            self._write_overview_tab(character, file, features, skill_config)
            file.write("</section>\n")

            file.write("<section class='tab-section' id='tab-features'>\n")
            self._write_features_tab(character, file, features)
            file.write("</section>\n")

            if has_spells:
                file.write("<section class='tab-section' id='tab-spells'>\n")
                self._write_spells_tab(character, file)
                file.write("</section>\n")

            file.write("<section class='tab-section' id='tab-items'>\n")
            self._write_items_tab(character, file, include_probability_tables)
            file.write("</section>\n")

            file.write(f"<script>{INTERACTIVE_JS}</script>\n</body></html>\n")

    # ── Top bar ───────────────────────────────────────────────────────────

    def _write_topbar(
        self,
        character: Character,
        file: TextIO,
        tabs: list[tuple[str, str]],
        concentration_spells: list[str],
    ) -> None:
        """The sticky bar: who the character is, the tabs, a pill per
        Concentration spell (shown while it's the one concentrated on) and
        the rest buttons."""
        base_class = character.base_class
        assert base_class is not None  # validate() requires it
        subtitle = (
            f"Level {character.character_level} {base_class.value} · "
            f"{character.character_subclass}"
        )
        file.write("<div class='topbar'>\n<div class='who'>")
        file.write(f"<span class='who-name'>{escape(character.character_name)}</span>")
        file.write(f"<span class='who-sub'>{escape(subtitle)}</span></div>\n")
        file.write("<div class='tabs'>")
        for name, label in tabs:
            file.write(
                f"<button class='tab-button' data-tab='{name}' "
                f"onclick=\"showTab('{name}')\">{label}</button>"
            )
        file.write("</div>\n<span class='spacer'></span>\n")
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
        file.write(
            "<button class='rest-button' onclick=\"rest('short')\">Short Rest</button>\n"
            "<button class='rest-button' onclick=\"rest('long')\">Long Rest</button>\n"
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

    # ── Overview tab ──────────────────────────────────────────────────────

    def _write_overview_tab(
        self,
        character: Character,
        file: TextIO,
        features: list[Feature],
        skill_config: SkillConfig,
    ) -> None:
        """Vitals and abilities across the top; attacks and skills on the
        left; resources, status and proficiencies on the right."""
        for warning in character.warnings:
            file.write(f"<div class='warning'>⚠ {escape(warning)}</div>\n")
        self._write_vitals(character, file)
        self._write_ability_tiles(character, file)
        file.write("<div class='grid-2'>\n<div>\n")
        self._write_attacks_card(character, file)
        file.write("<div class='card card-skills'><h2>Skills</h2>\n")
        if skill_config == SkillConfig.DEFAULT:
            self._write_skill_list(character, file)
        else:
            self._write_skills(character, file, skill_config)
        file.write("</div>\n</div>\n<div>\n")
        self._write_resources_card(character, file, features)
        self._write_status_card(character, file)
        self._write_details_card(character, file)
        file.write("</div>\n</div>\n")

    def _write_vitals(self, character: Character, file: TextIO) -> None:
        """The HP tracker, then AC, Initiative, Speed and Proficiency Bonus."""
        max_hp = character.calculate_hit_points()
        file.write("<div class='vitals'>\n")
        file.write(
            "<div class='vital vital-hp'>"
            "<span class='vital-label'>Hit Points</span>"
            "<div class='hp-line'>"
            f"<input type='number' id='hp-current' data-key='hp' min='0' "
            f"max='{max_hp}' value='{max_hp}'><span class='hp-max'>/ {max_hp}</span>"
            "<span class='hp-temp'>Temp <input type='number' id='hp-temp' "
            "data-key='hp-temp' min='0' value='0'></span></div>"
            "<div class='hp-bar'><div class='hp-bar-fill' id='hp-bar-fill'></div></div>"
            "<div class='hp-actions'>"
            "<input type='number' id='hp-amount' min='0' inputmode='numeric' placeholder='Amount'>"
            "<button onclick='changeHp(-1)'>Damage</button>"
            "<button onclick='changeHp(1)'>Heal</button></div></div>\n"
        )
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
            ("Proficiency", f"{character.get_proficiency_bonus():+}", ""),
        ]
        for label, value, sub in vitals:
            file.write(
                f"<div class='vital'><span class='vital-label'>{label}</span>"
                f"<span class='vital-value'>{value}</span>"
                f"<span class='vital-sub'>{sub}</span></div>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_ability_tiles(character: Character, file: TextIO) -> None:
        """A tile per ability: modifier large, score and saving throw small;
        a proficient save in blue."""
        file.write("<div class='abilities'>\n")
        for ability in Ability:
            save = f"{character.get_saving_throw_modifier(ability):+}"
            condition = character.get_saving_throw_roll_condition(ability)
            if condition == DiceRollCondition.ADVANTAGE:
                save += " Adv"
            elif condition == DiceRollCondition.DISADVANTAGE:
                save += " Dis"
            save_class = (
                "save-prof" if character.is_proficient_in_saving_throw(ability) else ""
            )
            file.write(
                f"<div class='ability'><div class='ability-name'>{ability.short_name}</div>"
                f"<div class='ability-mod'>{character.get_ability_modifier(ability):+}</div>"
                f"<div class='ability-foot'>{character.get_ability_score(ability)} · "
                f"<span class='{save_class}'>save <b>{save}</b></span></div></div>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_attacks_card(character: Character, file: TextIO) -> None:
        """A row per weapon: attack bonus, damage and its type, mastery."""
        if not character.weapons:
            return
        file.write(
            "<div class='card card-attacks'><h2>Attacks</h2>\n<table class='attacks'>"
        )
        file.write(
            "<tr><th>Weapon</th><th>Hit</th><th>Damage</th><th>Mastery</th></tr>"
        )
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
            mastery = weapon.mastery.value if weapon.mastery else ""
            attack_bonus = weapon.calculate_total_attack_roll_bonus_int(character)
            file.write(
                f"<tr><td class='row-name'>{escape(weapon.name)}</td>"
                f"<td class='num'>{attack_bonus:+}</td>"
                f"<td>{escape(damage)}</td><td class='row-meta'>{mastery}</td></tr>"
            )
        file.write("</table></div>\n")

    @staticmethod
    def _write_skill_list(character: Character, file: TextIO) -> None:
        """Every skill in two columns: a dot for proficiency (two for
        Expertise), its ability and its modifier."""
        file.write("<div class='list'>\n")
        for skill in Skill.list_sorted():
            if character.has_expertise_in_skill(skill):
                row_class = "list-row expert"
            elif character.is_proficient_in_skill(skill):
                row_class = "list-row prof"
            else:
                row_class = "list-row"
            modifier = f"{character.get_skill_modifier(skill):+}"
            condition = character.get_skill_roll_condition(skill)
            if condition == DiceRollCondition.ADVANTAGE:
                modifier += " Adv"
            elif condition == DiceRollCondition.DISADVANTAGE:
                modifier += " Dis"
            ability = character.get_skill_ability(skill)
            file.write(
                f"<div class='{row_class}'><span class='name'>{skill.value}"
                f"<span class='muted'>{ability.short_name}</span></span>"
                f"<span class='num'>{modifier}</span></div>\n"
            )
        file.write("</div>\n")

    def _write_resources_card(
        self, character: Character, file: TextIO, features: list[Feature]
    ) -> None:
        """Everything the character spends, in one place: Hit Dice, each
        feature (or extension) with uses, and spell slots."""
        file.write("<div class='card card-resources'><h2>Resources</h2>\n")
        file.write(self._resource_html("Hit Dice", self._hit_dice_html(character), ""))
        for feature in self._features_with_uses(character, features):
            file.write(
                self._resource_html(
                    feature.name,
                    current_uses_html(feature, character),
                    self._regain_note(feature),
                )
            )
        for title, key, slots, reset, note in self._slot_kinds(character):
            for level, count in slots.items():
                file.write(
                    self._resource_html(
                        f"{title} · Level {level}",
                        html.use_tracker_html(f"{key}:{level}", count, reset=reset),
                        note,
                    )
                )
        file.write("</div>\n")

    @staticmethod
    def _features_with_uses(
        character: Character, features: list[Feature]
    ) -> list[Feature]:
        """`features` and their extensions that have uses, in sheet order."""
        result = []
        for feature in features:
            if feature.uses is not None:
                result.append(feature)
            for _, extension in ordered_descendants(character, feature):
                if extension.uses is not None:
                    result.append(extension)
        return result

    @staticmethod
    def _regain_note(feature: Feature) -> str:
        """How the feature's uses come back, for the Resources panel."""
        uses = feature.uses
        assert uses is not None
        parts = []
        if uses.regain_x_on is not None:
            count, cadence = uses.regain_x_on
            parts.append(f"{count} per {cadence}")
        if uses.regain_all_on is not None:
            parts.append(f"all per {uses.regain_all_on}")
        return ", ".join(parts)

    @staticmethod
    def _slot_kinds(
        character: Character,
    ) -> list[tuple[str, str, dict[int, int], str, str]]:
        """(title, state key, slots by level, reset, note) for Pact Magic and
        spell slots, the kinds the character has."""
        kinds = []
        if character.pact_magic_slots:
            kinds.append(
                (
                    "Pact Slot",
                    "pact",
                    character.pact_magic_slots,
                    "short",
                    "all per short rest",
                )
            )
        if character.spell_slots:
            kinds.append(
                (
                    "Spell Slot",
                    "slot",
                    character.spell_slots,
                    "long",
                    "all per long rest",
                )
            )
        return kinds

    @staticmethod
    def _resource_html(name: str, tracker_html: str, note: str) -> str:
        note_html = f"<div class='resource-note'>{note}</div>" if note else ""
        return (
            f"<div class='resource'><div><div class='resource-name'>{escape(name)}"
            f"</div>{note_html}</div>{tracker_html}</div>\n"
        )

    @staticmethod
    def _write_status_card(character: Character, file: TextIO) -> None:
        """Inspiration, death saves, Exhaustion and a chip per condition the
        character isn't immune to."""
        file.write(
            "<div class='card card-status'><h2>Status</h2>\n<div class='status-row'>\n"
        )
        file.write(
            "<label><input type='checkbox' data-key='inspiration'> Inspiration</label>\n"
        )
        for outcome in ("Successes", "Failures"):
            boxes = "".join(
                f"<input type='checkbox' class='use-box death-save' "
                f"data-key='death-{outcome.lower()}:{index}'>"
                for index in range(DEATH_SAVES_NEEDED)
            )
            file.write(f"<label>Death {outcome} {boxes}</label>\n")
        file.write(
            "<label>Exhaustion <input type='number' id='exhaustion' "
            f"data-key='exhaustion' min='0' max='{MAX_EXHAUSTION_LEVEL}' value='0'>"
            "</label>\n"
        )
        file.write("</div>\n<div class='condition-chips'>\n")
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
        file.write("</div>\n</div>\n")

    def _write_details_card(self, character: Character, file: TextIO) -> None:
        """Proficiencies, languages, senses and the rest of the reference
        details, small."""
        file.write(
            "<div class='card card-details'><h2>Proficiencies &amp; Details</h2>\n"
        )
        file.write("<div class='details'>\n")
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
            + html.use_tracker_html(f"hit-dice:{die.name}", count, reset="long")
            for die, count in sorted(counts.items(), reverse=True)
        )

    # ── Features tab ──────────────────────────────────────────────────────

    def _write_features_tab(
        self, character: Character, file: TextIO, features: list[Feature]
    ) -> None:
        """A search box over the features as rows, grouped by when they're
        used (their trigger); then fighting styles and invocations."""
        file.write(
            "<input type='search' class='search' placeholder='Search features…' "
            "oninput='filterRows(this)'>\n"
            + _sort_toggle_html("feature-list", "trigger", "When used")
        )
        groups = [
            (title, [f for f in features if f.trigger is trigger])
            for trigger, title in _TRIGGER_GROUPS
        ]
        # Written grouped by trigger; the page's script regroups the same
        # rows by usage when the toggle asks (sortRows).
        file.write("<div id='feature-list'>\n")
        index = 0
        for rank, (title, group) in enumerate(groups):
            if not group:
                continue
            file.write(f"<div class='group'><h2>{title}</h2><div class='rows'>\n")
            for feature in group:
                sort_attributes = _row_sort_attributes(
                    index,
                    "trigger",
                    rank,
                    title,
                    usage_tags_in_order(feature.usage_tags),
                )
                self._write_feature_row(character, file, feature, sort_attributes)
                index += 1
            file.write("</div></div>\n")
        file.write("</div>\n")
        self._write_fighting_styles(character, file, character.fighting_styles)
        self._write_invocations(character, file, character.invocations)

    def _write_feature_row(
        self,
        character: Character,
        file: TextIO,
        feature: Feature,
        sort_attributes: str,
    ) -> None:
        """One line - name, usage tags, trigger chip, save DC, where it's
        from, its uses - that opens to the description, its dice now and its
        extensions. sort_attributes lets the page's script regroup it."""
        chips = [_usage_chips_html(usage_tags_in_order(feature.usage_tags))]
        trigger = feature.trigger
        if trigger is not None:
            chips.append(
                f"<span class='chip chip-{trigger.value}'>{trigger.label}</span>"
            )
        dc = feature.calculate_dc(character)
        if dc is not None:
            chips.append(f"<span class='chip'>DC {dc}</span>")
        uses_html = (
            current_uses_html(feature, character) if feature.uses is not None else ""
        )
        file.write(
            f"<details class='row'{sort_attributes}><summary class='row-head'>"
            "<span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(feature.name)}</span>{''.join(chips)}"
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

    # ── Items tab ─────────────────────────────────────────────────────────

    def _write_items_tab(
        self, character: Character, file: TextIO, include_probability_tables: bool
    ) -> None:
        """The carrying meter and gold side by side, then a row per owned
        item, grouped, and the tool proficiencies."""
        entries = self._non_empty_equipment_entries(character)
        armors, weapons, items = self._collect_gear(entries)
        tool_proficiencies = character.tool_proficiencies()
        tools_html = io.StringIO()
        tool_ids: set[int] = set()
        if tool_proficiencies:
            tool_ids = self._write_tools(
                character,
                tools_html,
                tool_proficiencies,
                items,
                character.starting_equipment_entry,
            )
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

        file.write("<div class='items-top'>\n")
        self._write_carrying_card(character, file, owned)
        if character.current_gold is not None:
            self._write_gold_card(character.current_gold, file)
        file.write("</div>\n")

        if not owned and not tool_proficiencies:
            file.write("<div class='card'>No items.</div>\n")
        keys_used: dict[str, int] = {}
        for group, title in _ITEM_GROUPS:
            group_items = [thing for thing in owned if thing.group == group]
            if not group_items:
                continue
            file.write(f"<div class='group'><h2>{title}</h2><div class='rows'>\n")
            for thing in group_items:
                # Two of the same item each get their own saved switch.
                index = keys_used.get(thing.item.name, 0)
                keys_used[thing.item.name] = index + 1
                self._write_item_row(
                    character, file, thing, index, include_probability_tables
                )
            file.write("</div></div>\n")
        if tool_proficiencies:
            file.write(
                "<div class='group'><h2>Tool Proficiencies</h2>"
                f"<div class='card'>{tools_html.getvalue()}</div></div>\n"
            )

    @staticmethod
    def _write_carrying_card(
        character: Character, file: TextIO, owned: list[_OwnedItem]
    ) -> None:
        """Slots used out of the capacity, with a meter of one cell per slot
        grouped by where the capacity comes from (the page's script fills
        it from the carried items), a legend, and the attunement count."""
        capacity = character.get_carrying_capacity()
        file.write(
            "<div class='card'><div class='carry-head'><h2>Carrying</h2>"
            f"<span class='carry-total'><b id='carry-used'>0</b> / {capacity} slots"
            "</span><span class='carry-status' id='carry-status'></span></div>\n"
            f"<div class='carry-meter' id='carry-meter' data-capacity='{capacity}'>\n"
        )
        for source in character.get_carrying_capacity_sources():
            count = max(0, source.value)
            file.write(
                f"<div class='carry-source'><div class='carry-cells' "
                f"data-count='{count}'></div><div class='carry-source-label'>"
                f"{escape(source.source)} · {source.value}</div></div>\n"
            )
        file.write(
            "<div class='carry-source carry-over' hidden><div class='carry-cells'>"
            "</div><div class='carry-source-label'>Over capacity</div></div>\n</div>\n"
        )
        groups_present = {thing.group for thing in owned}
        legend = "".join(
            f"<span><i class='g-{group}'></i>{title}</span>"
            for group, title in _ITEM_GROUPS
            if group in groups_present
        )
        file.write(f"<div class='carry-legend'>{legend}</div>\n")
        if any(thing.item.requires_attunement for thing in owned):
            file.write(
                "<div class='attune-line'>Attuned <b id='attune-count' "
                f"data-max='{MAX_ATTUNED_ITEMS}'>0</b> / {MAX_ATTUNED_ITEMS}</div>\n"
            )
        file.write("</div>\n")

    @staticmethod
    def _write_gold_card(gold: float, file: TextIO) -> None:
        """The character's gold, starting at the build's running total, with
        an amount to spend or gain."""
        file.write(
            "<div class='card'><h2>Gold</h2><div class='gold-line'>"
            f"<input type='number' id='gold' data-key='gold' step='0.01' "
            f"value='{gold:g}'><span>GP</span></div>"
            "<div class='hp-actions'><input type='number' id='gold-amount' min='0' "
            "step='0.01' inputmode='decimal' placeholder='Amount'>"
            "<button onclick='changeGold(-1)'>Spend</button>"
            "<button onclick='changeGold(1)'>Gain</button></div></div>\n"
        )

    def _write_item_row(
        self,
        character: Character,
        file: TextIO,
        thing: _OwnedItem,
        index: int,
        include_probability_tables: bool,
    ) -> None:
        """One line - the Carried switch, name, quantity, rarity, an Attuned
        toggle, where it came from and its slots as pips - that opens to the
        item's card."""
        item = thing.item
        key = f"{item.name}:{index}"
        chips = []
        if thing.quantity > 1:
            chips.append(f"<span class='chip'>×{thing.quantity}</span>")
        _, rarity, _ = html.item_type_rarity_price(item)
        if rarity != "Common":
            chips.append(f"<span class='chip'>{rarity}</span>")
        if item.requires_attunement:
            chips.append(
                "<label class='attune-chip'><input type='checkbox' "
                f"class='attune-toggle' data-key='attune:{escape(key)}'>Attuned</label>"
            )
        pips = "".join(
            f"<span class='pip g-{thing.group}'></span>" for _ in range(item.slots)
        )
        # Where it came from, for gear acquired after Starting Equipment
        # (most of it is from there, and saying so on every row is noise).
        ownership = ""
        if thing.entry is not character.starting_equipment_entry:
            ownership = self._ownership_tags(
                item, thing.entry, character.starting_equipment_entry
            )
        file.write(
            f"<details class='row item-row' data-slots='{item.slots}' "
            f"data-group='{thing.group}' data-name='{escape(item.name)}'>"
            "<summary class='row-head'><label class='switch' title='Carried'>"
            f"<input type='checkbox' class='carry-toggle' data-key='carry:{escape(key)}' "
            "checked><span></span></label>"
            f"<span class='row-name'>{escape(item.name)}</span>{''.join(chips)}"
            f"<span class='row-end'><span class='row-meta'>{ownership}</span>"
            f"<span class='pips' title='{item.slots} slot(s)'>{pips}</span></span>"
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

    # ── Spells tab ────────────────────────────────────────────────────────

    def _write_spells_tab(self, character: Character, file: TextIO) -> None:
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
            for title, key, slots, reset, _ in slot_kinds:
                for level, count in slots.items():
                    file.write(
                        f"<span><span class='slot-level'>{title} {level}</span>"
                        + html.use_tracker_html(f"{key}:{level}", count, reset=reset)
                        + "</span>\n"
                    )
            file.write("</div></div>\n")
        if not character.spells:
            return
        file.write(
            "<input type='search' class='search' placeholder='Search spells…' "
            "oninput='filterRows(this)'>\n"
            + _sort_toggle_html("spell-list", "level", "Level")
        )
        spells = sorted(
            (self._spell_of(character, grant) for grant in character.spells),
            key=lambda spell: (spell.level, spell.name),
        )
        # Written grouped by level; the page's script regroups the same rows
        # by usage when the toggle asks (sortRows).
        file.write("<div id='spell-list'>\n")
        index = 0
        for level, group in groupby(spells, key=lambda spell: spell.level):
            file.write(
                f"<div class='group'><h2>{_spell_level_title(level)}</h2>"
                "<div class='rows'>\n"
            )
            for spell in group:
                self._write_spell_row(file, spell, index)
                index += 1
            file.write("</div></div>\n")
        file.write("</div>\n")

    @staticmethod
    def _spell_of(character: Character, grant: SpellGrant) -> Spell:
        return grant.spell(
            grant.ability, grant.ruling, spell_source_label(grant, character)
        )

    def _write_spell_row(self, file: TextIO, spell: Spell, index: int) -> None:
        """One line - name, usage tags, Concentration and Ritual, casting
        time and range - that opens to the spell's card. index is the row's
        place in level order; with the level and usage groups it carries,
        it lets the page's script regroup the rows either way."""
        # A Concentration spell shows its Concentrate button instead of a chip.
        tags = usage_tags_in_order(spell.usage_tags)
        chips = [_usage_chips_html(tags)]
        if spell.is_ritual:
            chips.append("<span class='chip'>Ritual</span>")
        body = io.StringIO()
        # The row shows the usage tags, so the card under it doesn't repeat them.
        write_spell_to_file(
            spell, body, source_text=self.source_text, show_usage_tags=False
        )
        sort_attributes = _row_sort_attributes(
            index, "level", spell.level, _spell_level_title(spell.level), tags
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
            f"<details class='row'{row_attributes}{sort_attributes}>"
            "<summary class='row-head'><span class='caret'>▶</span>"
            f"<span class='row-name'>{escape(spell.name)}</span>{''.join(chips)}"
            f"<span class='row-end'><span class='row-meta'>{escape(spell.casting_time)}"
            f" · {escape(spell.range)}</span>{concentrate_button}</span></summary>"
            f"<div class='row-body'>{body.getvalue()}</div></details>\n"
        )
