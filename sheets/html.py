"""Generic HTML generation primitives and character sheet CSS fragments."""

import re
from html import escape
from collections.abc import Iterable
from typing import Optional, TextIO

from rules.conditions import Condition
from rules.damage import DAMAGE_TYPE_COLORS
from rules.dice import DiceRollCondition
from rules.numbers import MAX_EXHAUSTION_LEVEL

_DAMAGE_TYPE_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(name) for name in DAMAGE_TYPE_COLORS) + r")\b",
    re.IGNORECASE,
)


# A lead-in is bolded when it's a short phrase ending in "." (a name, as in
# "Rage. You can ...") or a longer one ending in ":".
_PERIOD_LEAD_IN_MAX_WORDS = 5
_COLON_LEAD_IN_MAX_WORDS = 10


def bold_lead_in(line: str) -> str | None:
    """`line` with its lead-in phrase bolded ("<strong>Rage.</strong> You
    can ..."), or None when it has no short lead-in."""
    bolded = _bold_prefix(line, ".", _PERIOD_LEAD_IN_MAX_WORDS)
    if bolded is not None:
        return bolded
    return _bold_prefix(line, ":", _COLON_LEAD_IN_MAX_WORDS)


def _bold_prefix(line: str, separator: str, max_words: int) -> str | None:
    if separator not in line:
        return None

    first, rest = line.split(separator, 1)
    if len(first.split()) < max_words and rest.strip():
        return f"<strong>{first.strip()}{separator}</strong> {rest.strip()}"

    return None


def render_slot_boxes(
    max_uses: int,
    regain_all_on: str | None = None,
    regain_x_on: tuple | None = None,
    current_formula: str | None = None,
    gained_at: list[int] | None = None,
) -> str:
    """Render limited-use checkbox slots plus an optional reset/current-count note.

    The one renderer of limited uses, from the box count and reset rules as
    data (e.g. Feature.uses). With `gained_at` (one level per box), each box
    gets the level it's gained at under it, like spell slots.
    """
    if gained_at is not None:
        boxes_html = "".join(_slot_box_with_level(level) for level in gained_at)
    else:
        boxes_html = '<span class="slot-box"></span>' * max_uses

    reset_label = None
    if regain_x_on is not None:
        if not isinstance(regain_x_on, tuple) or len(regain_x_on) != 2:
            raise ValueError(
                "regain_x_on must be a tuple of (count: int, cadence: str)"
            )
        count, cadence = regain_x_on
        if not isinstance(count, int) or count < 0:
            raise ValueError("regain_x_on count must be a non-negative integer")
        if count >= max_uses:
            raise ValueError(
                f"regain_x_on count ({count}) must be less than max_uses ({max_uses})"
            )
        box_word = "box" if count == 1 else "boxes"
        if regain_all_on is not None:
            reset_label = (
                f"regain {count} {box_word} on a {cadence}, all on a {regain_all_on}"
            )
        else:
            reset_label = f"regain {count} {box_word} on a {cadence}"
    elif regain_all_on is not None:
        reset_label = f"regain all on a {regain_all_on}"

    extra_html_parts = []
    if reset_label is not None:
        capitalized_label = reset_label[0].upper() + reset_label[1:]
        extra_html_parts.append(
            f'<span class="slot-reset-label">{capitalized_label}.</span>'
        )
    if current_formula is not None:
        extra_html_parts.append(
            f'<span class="slot-reset-label">{current_formula}</span>'
        )

    boxes_div = '<div class="slot-box-group">' + boxes_html + "</div>"
    if extra_html_parts:
        return boxes_div + "\n" + "\n".join(extra_html_parts)
    return boxes_div


# ── Overview tiles and pen-and-paper trackers ──────────────────────────────
# Shared by character and monster sheets. The sheets are printed and marked
# by hand, so trackers are plain empty boxes, not <input> elements.

PEN_BOX = "<span class='pen-box'></span>"
PEN_CIRCLE = "<span class='pen-box pen-circle'></span>"


def stat_tile_html(label: str, value: str, sub: str = "") -> str:
    """An overview tile: a small label over a large value, with an optional
    small line under it ("w/o Shield 13")."""
    sub_html = f"<span class='stat-tile-sub'>{sub}</span>" if sub else ""
    return (
        "<div class='stat-tile'>"
        f"<span class='stat-tile-label'>{label}</span>"
        f"<span class='stat-tile-value'>{value}</span>"
        f"{sub_html}"
        "</div>\n"
    )


def hp_tile_html(label: str, maximum: str) -> str:
    """The large HP tile: a blank to write current HP in, "/" and the
    maximum, with a Temp HP blank underneath."""
    return (
        "<div class='stat-tile stat-tile-hero'>"
        f"<span class='stat-tile-label'>{label}</span>"
        "<span class='stat-tile-value'>"
        "<span class='hp-blank'></span>"
        f"<span class='hp-slash'>/</span>{maximum}"
        "</span>"
        "<span class='stat-tile-sub hp-temp'>Temp <span class='hp-temp-blank'></span></span>"
        "</div>\n"
    )


def status_tracker_html(label: str, body: str, extra_class: str = "") -> str:
    """A bordered tracker box (Death Saves, Exhaustion, ...) holding `body`."""
    classes = f"status-tracker {extra_class}".strip()
    return (
        f"<div class='{classes}'>"
        f"<span class='status-tracker-label'>{label}</span>"
        f"{body}</div>\n"
    )


def status_tracker_row_html(label: str, marks: str) -> str:
    """One labelled row of marks in a tracker ("Successes ○○○")."""
    return (
        "<span class='status-tracker-row'>"
        f"<span class='status-row-label'>{label}</span>"
        f"<span class='status-marks'>{marks}</span></span>"
    )


def death_saves_tracker_html() -> str:
    """Three circles each for successes and failures, as on the official
    sheet, so they read apart from the boxes."""
    return status_tracker_html(
        "Death Saves",
        status_tracker_row_html("Successes", PEN_CIRCLE * 3)
        + status_tracker_row_html("Failures", PEN_CIRCLE * 3),
    )


def numbered_pen_boxes_html(count: int) -> str:
    """`count` boxes with 1, 2, 3, ... under them: Exhaustion's levels, or a
    box per creature on a group's sheet. (The CSS classes are named for
    Exhaustion, their first use.)"""
    return "".join(
        f"<span class='exhaustion-level'>{PEN_BOX}"
        f"<span class='exhaustion-num'>{number}</span></span>"
        for number in range(1, count + 1)
    )


def exhaustion_tracker_html() -> str:
    """Six numbered boxes, one per Exhaustion level."""
    boxes = numbered_pen_boxes_html(MAX_EXHAUSTION_LEVEL)
    return status_tracker_html(
        "Exhaustion", f"<span class='status-marks'>{boxes}</span>"
    )


def conditions_grid_html(immune: Iterable[Condition] = (), creatures: int = 1) -> str:
    """A box per condition (Exhaustion has its own tracker), or with several
    `creatures`, a numbered box per creature. A condition the creature is
    immune to is struck through and marked, with no box."""
    immune_to = set(immune)
    if creatures == 1:
        boxes = PEN_BOX
        grid_class = "conditions-grid"
    else:
        boxes = (
            f"<span class='status-marks'>{numbered_pen_boxes_html(creatures)}</span>"
        )
        grid_class = "conditions-grid conditions-grid-group"
    parts = [
        f"<div class='{grid_class}'>\n",
        "<span class='status-tracker-label conditions-label'>Conditions</span>\n",
    ]
    for condition in Condition.list_sorted():
        if condition == Condition.EXHAUSTION:
            continue
        if condition in immune_to:
            parts.append(
                "<span class='status-chip status-chip-immune'>"
                f"{condition.value} <em>immune</em></span>\n"
            )
        else:
            parts.append(f"<span class='status-chip'>{boxes}{condition.value}</span>\n")
    parts.append("</div>\n")
    return "".join(parts)


def tables_to_html(description: str) -> str:
    """Convert blocks of consecutive tab-separated lines into HTML tables.

    A block is a run of lines that each contain at least one tab. If every
    row in the block has the same cell count, the first row is rendered as
    a header (<th>); otherwise (ragged column counts, e.g. a printed
    multi-column item list) all rows render as plain <td> rows with no
    header styling.
    """
    lines = description.split("\n")
    new_lines = []
    index = 0

    while index < len(lines):
        if "\t" not in lines[index]:
            new_lines.append(lines[index])
            index += 1
            continue

        block_rows = []
        while index < len(lines) and "\t" in lines[index]:
            cells = [cell.strip() for cell in lines[index].strip().split("\t")]
            block_rows.append(cells)
            index += 1

        cell_counts = {len(row) for row in block_rows}
        has_header = len(cell_counts) == 1 and len(block_rows[0]) > 1

        new_lines.append("<table class='feature-table'>")
        for i, cells in enumerate(block_rows):
            tag = "th" if (has_header and i == 0) else "td"
            cells_html = "".join(f"<{tag}>{cell}</{tag}>" for cell in cells)
            new_lines.append(f"<tr>{cells_html}</tr>")
        new_lines.append("</table>")

    return "\n".join(new_lines)


def bolden_text_html(text: str) -> str:
    new_lines = []

    for line in text.split("\n"):
        stripped = line.strip()

        if not stripped:
            # Preserve empty lines to maintain paragraph breaks
            new_lines.append(line)
            continue

        if stripped == "<br>":
            new_lines.append(line)
            continue

        bolded_line = bold_lead_in(stripped)
        if bolded_line is not None:
            new_lines.append(bolded_line)
        else:
            new_lines.append(line)

    return "\n".join(new_lines)


def highlight_damage_types(html: str) -> str:
    """Wrap every mention of a damage type word in a color-coded span."""

    def _replace(match: re.Match) -> str:
        word = match.group(0)
        color = DAMAGE_TYPE_COLORS.get(word.capitalize(), "#999999")
        return f"<span style='color: {color}; print-color-adjust: exact;'>{word}</span>"

    return _DAMAGE_TYPE_PATTERN.sub(_replace, html)


def write_table_row(file: TextIO, cells: list, tr_class: str = ""):
    cls = f" class='{tr_class}'" if tr_class else ""
    file.write(f"<tr{cls}>")
    for cell in cells:
        file.write(f"<td>{cell}</td>")
    file.write("</tr>\n")


def write_item_table(file: TextIO, title: str, rows: list[tuple[str, str]]):
    file.write("<table class='item-table'>\n")
    file.write("<tr>\n")
    file.write(f"<th class='item-title' colspan='2'>{title}</th>\n")
    file.write("</tr>\n")

    for label, value in rows:
        file.write("<tr>")
        file.write(f"<td class='item-label'>{label}</td>")
        file.write(f"<td class='item-value'>{value}</td>")
        file.write("</tr>\n")

    file.write("</table>\n")


def attunement_tag(item) -> str:
    """Chip marking an item as requiring attunement, in the same wtag
    language as the existing worn/mastery/acquisition chips - shared
    across every item category (weapon, armor, wondrous, ...) since the
    3-item attunement limit is a mechanical fact regardless of category."""
    if not item.requires_attunement:
        return ""
    return " <span class='wtag wtag-attunement'>Requires Attunement</span>"


def item_type_rarity_price(item) -> tuple[str, str, str]:
    """(type label, rarity label, cost display) for an Item - shared
    between the generic gear cards and the weapon/armor cards. The cost is
    the buy price of a single item, even for a stack."""
    value = item.get_value_display()
    price = value if value else "-"
    return (
        item.category.value.title(),
        item.rarity.value.title(),
        price,
    )


def carrying_checkbox_id(label: str) -> str:
    """Slug an item's (possibly HTML-tagged) label into the id used to pair
    a 'Carrying' checkbox with its <label>. Shared so weapon/armor
    reference cards generate ids the same way the generic gear cards do."""
    plain_label = re.sub(r"<span[^>]*>.*?</span>", "", label)
    plain_label = re.sub(r"<[^>]*>", "", plain_label).strip()
    return plain_label.replace(" ", "_").replace("(", "").replace(")", "") + "_carrying"


def write_gear_header(file: TextIO, name_html: str, carrying_id: str, slots: int):
    """Title row shared by every item card (generic gear, weapon, armor):
    the item's name alongside "<slots> × [box]" and a "Number Carried" label
    (the player hand-writes how many they carry), always on one line."""
    file.write("<div class='gear-header'>\n")
    file.write(f"{name_html}\n")
    file.write(
        f"<label class='gear-carrying' for='{carrying_id}_check'>Number Carried "
        f"<span class='gear-slots'>{slots}</span><span class='gear-times'>×</span>"
        f"<input type='checkbox' id='{carrying_id}_check' name='{carrying_id}_check'/></label>\n"
    )
    file.write("</div>\n")


def write_gear_meta_line(file: TextIO, item_type: str, rarity: str, price: str):
    """Type/rarity/cost line shared by every item card
    (generic gear, weapon, armor) - the acquisition/carrying bookkeeping
    that applies regardless of category."""
    rarity_class = f"rarity-{rarity.lower().replace(' ', '-')}"
    file.write(
        f"<div class='gear-meta'><span class='glabel'>Type:</span> {item_type}"
        f"<span class='gsep'>·</span><span class='glabel'>Rarity:</span> "
        f"<span class='{rarity_class}'>{rarity}</span>"
        f"<span class='gsep'>·</span>"
        f"<span class='glabel'>Cost:</span> {price}</div>\n"
    )


def write_gear_line(file: TextIO, *pairs: tuple[str, str]):
    """One labelled line under an item card's meta line - "CHECK 1d20 +
    ...", or several label/value pairs on one line ("CAST Action · RANGE
    60 feet") - shared by tool, scroll and potion cards."""
    parts = [f"<span class='glabel'>{label}</span> {value}" for label, value in pairs]
    separator = "<span class='gsep'>·</span>"
    file.write(f"<div class='gear-line'>{separator.join(parts)}</div>\n")


def write_item_cards(
    file: TextIO, title: Optional[str], rows: list[tuple[str, str, int, str, str, str]]
):
    """Inventory items rendered as stacked cards (matching the weapon-entry
    visual language) with type, rarity, buy/sell price, slot cost, and
    carrying tracking. Each row is (label, description, slots, item_type,
    rarity, price_display)."""
    if title:
        file.write(f"<h3>{title}</h3>\n")
    file.write("<div class='gear-list'>\n")

    for label, description, slots, item_type, rarity, price in rows:
        file.write("<div class='gear-entry'>\n")

        # ── Title row: item name + carrying checkbox always stay
        # together on one line. Quick-stats flow as their own wrapping
        # line below, as a single unit instead of being split apart. ───
        write_gear_header(
            file,
            f"<span class='gear-name'>{label}</span>",
            carrying_checkbox_id(label),
            slots,
        )
        write_gear_meta_line(file, item_type, rarity, price)

        # ── Description ──────────────────────────────────────────────────
        if description and description != "-":
            file.write(f"<div class='gear-desc'>{description}</div>\n")

        file.write("</div>\n")

    file.write("</div>\n")


def write_slot_table(slots: dict[int, int], file: TextIO, reset_label: str):
    file.write("<div class='slot-grid'>\n")
    for level, count in slots.items():
        file.write("  <div class='slot-level'>\n")
        file.write(f"    <div class='slot-level-label'>Level {level}</div>\n")
        boxes_html = (
            '<div class="slot-box-group">'
            + '<span class="slot-box"></span>' * count
            + "</div>"
        )
        file.write(f"    {boxes_html}\n")
        file.write("  </div>\n")
    file.write("</div>\n")
    file.write(f"<span class='slot-reset-label'>{reset_label}</span>\n")


def use_tracker_html(
    key: str,
    count: int,
    reset: str = "",
    short_rest_regain: int = 0,
    label: str = "",
) -> str:
    """`count` clickable boxes for the interactive sheet, a ticked box being
    a spent use. `key` names the tracker in the page's saved state. `reset`
    is the rest that clears every box: "short" (a short or a long rest),
    "long" (a long rest only) or "" (neither; cleared by hand), and
    `short_rest_regain` the boxes a short rest clears when `reset` is
    "long". `label` is the note shown after the boxes."""
    boxes = "".join(
        f"<input type='checkbox' class='use-box' data-key='{escape(key)}:{index}'>"
        for index in range(count)
    )
    if count == 0:
        boxes = "<span class='use-none'>none at this level</span>"
    label_html = f"<span class='use-label'>{escape(label)}</span>" if label else ""
    return (
        f"<span class='use-tracker' data-reset='{reset}' "
        f"data-short-regain='{short_rest_regain}'>{boxes}{label_html}</span>"
    )


SLOT_GAINED_NOTE = "Number under each slot: the character level it's gained at"


def _slot_box_with_level(level: int) -> str:
    """One slot box with the level it's gained at under it."""
    return (
        f"<span class='slot-gained'>"
        f"<span class='slot-box'></span>"
        f"<span class='slot-gained-level'>{level}</span></span>"
    )


def _slot_boxes_with_levels(gained_at: list[int]) -> str:
    """One slot box per entry of `gained_at`, each with the character level
    it's gained at under it."""
    boxes = "".join(_slot_box_with_level(level) for level in gained_at)
    return f"<div class='slot-box-group'>{boxes}</div>"


def write_slot_progression_table(
    gained_at_by_spell_level: dict[int, list[int]],
    file: TextIO,
    reset_label: str,
):
    """Like write_slot_table, but with every slot the character gains up to
    level 20, so one printed sheet serves them as they level up."""
    file.write("<div class='slot-grid'>\n")
    for spell_level, gained_at in gained_at_by_spell_level.items():
        file.write("  <div class='slot-level'>\n")
        file.write(f"    <div class='slot-level-label'>Level {spell_level}</div>\n")
        file.write(f"    {_slot_boxes_with_levels(gained_at)}\n")
        file.write("  </div>\n")
    file.write("</div>\n")
    file.write(
        f"<span class='slot-reset-label'>{reset_label} · {SLOT_GAINED_NOTE}</span>\n"
    )


def write_pact_slot_progression(
    gained_at: list[int],
    slot_levels: list[tuple[int, int]],
    current_level: int,
    file: TextIO,
    reset_label: str,
):
    """Pact Magic counterpart of write_slot_progression_table. Every Pact
    Magic slot shares one slot level, which rises with character level, so
    the boxes come as one row and the slot level as a line under them, e.g.
    "Slot Level 1 (character levels 1-2) · 2 (3-4) · ...", the current one
    in bold. `slot_levels` is (character level, slot level) at each rise."""
    file.write("<div class='slot-grid'>\n")
    file.write("  <div class='slot-level'>\n")
    file.write("    <div class='slot-level-label'>Pact Slots</div>\n")
    file.write(f"    {_slot_boxes_with_levels(gained_at)}\n")
    file.write("  </div>\n")
    file.write("</div>\n")

    ranges = []
    for i, (from_level, slot_level) in enumerate(slot_levels):
        to_level = slot_levels[i + 1][0] - 1 if i + 1 < len(slot_levels) else 20
        span = f"{from_level}" if from_level == to_level else f"{from_level}–{to_level}"
        text = (
            f"{slot_level} (character levels {span})"
            if i == 0
            else f"{slot_level} ({span})"
        )
        if from_level <= current_level <= to_level:
            text = f"<strong>{text}</strong>"
        ranges.append(text)
    separator = "<span class='gsep'>·</span>"
    file.write(
        f"<div class='pact-slot-levels'><span class='glabel'>Slot Level</span> "
        f"{separator.join(ranges)}</div>\n"
    )
    file.write(
        f"<span class='slot-reset-label'>{reset_label} · {SLOT_GAINED_NOTE}</span>\n"
    )


def render_style_block(*css_fragments: str) -> str:
    """Compose CSS fragments into a <style> block with proper formatting."""
    # Simply concatenate all fragments - they should already have proper internal formatting
    combined = "".join(css_fragments)
    return "<style>\n" + combined + "</style>"


# ── Probability-table cells ────────────────────────────────────────────────
# A cell's colour comes from its data-pct bucket, which the
# td.whit-pct[data-pct="..."] selectors in BASE_CHARACTER_SHEET_CSS below
# list one by one: every multiple of PCT_BUCKET_SIZE from 0 to 100.

PCT_BUCKET_SIZE = 5

ROLL_MODE_LABELS: dict[DiceRollCondition, str] = {
    DiceRollCondition.NEUTRAL: "Normal",
    DiceRollCondition.ADVANTAGE: "Adv.",
    DiceRollCondition.DISADVANTAGE: "Disadv.",
}
"""Row labels of the hit-chance tables, one per roll mode."""


def pct_cell(probability: float) -> str:
    """A probability-table cell: the chance as a whole percent, coloured by
    its PCT_BUCKET_SIZE bucket."""
    pct = round(probability * 100)
    bucket = round(pct / PCT_BUCKET_SIZE) * PCT_BUCKET_SIZE
    return f"<td class='whit-pct' data-pct='{bucket}'>{pct}%</td>"


# ── BASE_CHARACTER_SHEET_CSS ───────────────────────────────────────────────
# Generic HTML structure, typography, print rules, stat tables, item tables,
# capacity tables, and probability-table CSS shared by weapons and spells.

BASE_CHARACTER_SHEET_CSS = """
        @import url('https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap');

        :root {
            --text-color: #222;
            --muted-color: #555;
            --border-color: #ddd;
        }

        html {
            font-size: 14px;
        }

        body {
            font-family: "EB Garamond", Garamond, "Times New Roman", serif;
            line-height: 1.5;
            color: var(--text-color);
            margin: 0;
            padding: 1.5rem;
        }

        div {
            max-width: 700px;
            margin: 0 auto;
            padding: 0 0.5rem;
        }

        p {
            margin: 0.5em 0;
        }

        h1 {
            color: #3a2c1c;
            border-bottom: 3px solid #9a7040;
            padding-bottom: 0.2em;
            margin: 0 0 1rem 0;
            font-size: 1.6rem;
            letter-spacing: 0.02em;
        }

        h2 {
            color: #3a2c1c;
            border-bottom: 2px solid #9a7040;
            padding-bottom: 0.12em;
            margin: 1.1rem 0 0.4rem 0;
            font-size: 1.2rem;
            letter-spacing: 0.02em;
        }

        .build-group-owner {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted-color);
            margin: 0.8rem 0 0.3rem 0;
        }

        ul, ol {
            margin: 0.5em 0 0.5em 1.2em;
        }

        @media print {
            body {
                padding: 0;
                font-size: 10pt;
            }

            div {
                max-width: 100%;
            }

            h1, h2, h3 {
                page-break-after: avoid;
            }

            p, pre, ul, ol {
                page-break-inside: auto;
            }

            .page-break {
                display: none;
            }

            /* Collapse inter-section <br> gaps (but not content line breaks) */
            br.section-gap {
                display: none;
            }

            h1 {
                margin: 0 0 0.3rem 0;
            }

            h2 {
                margin: 0.3em 0 0.1em;
            }

            table.stat-table {
                margin-bottom: 0.4rem;
            }

            table.stat-table th,
            table.stat-table td {
                padding: 3px 6px;
            }
        }

        /* Forces a page break before the element in print/PDF */
        .print-page-break {
            break-before: page;
        }

        /* Cross-links between the per-character-folder pages (character,
           per-level features, weapons, spells, items). Hidden when printing
           since it's pure navigation, not sheet content. */
        .page-nav {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem 0.9rem;
            margin: 0 0 1rem 0;
            padding: 0.4rem 0.6rem;
            border: 1px solid var(--border-color);
            border-radius: 4px;
            background-color: #fafafa;
            font-size: 0.8rem;
        }

        .page-nav a {
            color: #3a6e4a;
            text-decoration: none;
            font-weight: 600;
        }

        .page-nav a:hover {
            text-decoration: underline;
        }

        .page-nav .page-nav-current {
            color: var(--muted-color);
            font-weight: 600;
        }

        @media print {
            .page-nav {
                display: none;
            }
        }

        /* Side-by-side section layout — overrides the global div rule */
        .section-row {
            display: flex;
            gap: 1.5rem;
            align-items: flex-start;
            max-width: none;
            margin: 0;
            padding: 0;
        }

        .section-col {
            flex: 1;
            min-width: 0;
            max-width: none;
            margin: 0;
            padding: 0;
        }

        /* Abilities tiles are naturally narrower than the two-column skill
           list, which wants the extra room for its longer skill names. */
        .section-col-abilities {
            flex: 0.85;
        }

        .section-col-skills {
            flex: 1.15;
        }

        /* Stat table: spell slots */
        .slot-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.5rem 1.25rem;
            margin: 0 0 0.5rem 0;
        }

        .slot-level {
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .slot-level-label {
            color: #3a2c1c;
            font-weight: 700;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.2rem;
        }

        .slot-level .slot-box-group {
            margin: 0;
        }

        table.stat-table {
            border-collapse: collapse;
            font-size: 0.85rem;
            margin: 0 0 0.75rem 0;
        }

        table.stat-table th,
        table.stat-table td {
            border: 1px solid #c4b49a;
            padding: 5px 10px;
            vertical-align: middle;
            text-align: left;
        }

        table.stat-table th {
            color: #3a2c1c;
            font-weight: 700;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            white-space: nowrap;
            border-bottom: 2px solid #3a2c1c;
        }

        table.stat-table tr.st-proficient td {
            color: #2e6e3e;
        }

        table.stat-table tr.st-proficient td:first-child {
            font-weight: 700;
        }

        /* Expertise badge styling */
        .skill-expertise {
            display: inline-block;
            border: 1px solid #d4a747;
            color: #8a6200;
            padding: 0 5px;
            border-radius: 3px;
            font-weight: 700;
            font-size: 0.85em;
        }

        /* ── Ability tiles ────────────────────────────────────────────────
           The modifier is what gets added to rolls constantly, so it's the
           large number; score/save/DC/ATK are secondary reference info. */
        .ability-tiles {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.4rem;
        }

        /* Fixed-size squares, centered in their grid cell */
        .ability-tile {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
            width: 6.2rem;
            aspect-ratio: 1;
            margin: 0 auto;
            gap: 0.05rem;
            padding: 0.3rem 0.4rem;
            border: 1px solid #c4b49a;
            border-radius: 6px;
        }

        .ability-tile.st-proficient {
            border-color: #6a9a7a;
        }

        .ability-tile-name {
            font-size: 0.68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
        }

        .ability-tile-mod {
            font-size: 1.4rem;
            font-weight: 700;
            color: #3a2c1c;
            line-height: 1.1;
        }

        .ability-tile.st-proficient .ability-tile-mod {
            color: #2e6e3e;
        }

        .ability-tile-score {
            font-size: 0.68rem;
            color: #7a6a50;
        }

        .ability-tile-extra {
            font-size: 0.62rem;
            color: #7a6a50;
            white-space: nowrap;
            margin-top: 0.15rem;
        }

        /* ── Skill list ───────────────────────────────────────────────────
           Flows into two CSS columns instead of one long table so eighteen
           skills don't dominate the page height. */
        .skills-columns {
            column-count: 2;
            column-gap: 0.9rem;
        }

        .skill-entry {
            break-inside: avoid;
            -webkit-column-break-inside: avoid;
            padding: 0.15rem 0;
            border-bottom: 1px solid #eee;
            font-size: 0.8rem;
        }

        .skill-entry-top {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.4rem;
        }

        .skill-name {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .skill-ability-tag {
            font-size: 0.65rem;
            font-weight: 600;
            color: var(--muted-color);
            margin-left: 0.3rem;
        }

        .skill-mod {
            font-weight: 700;
            flex-shrink: 0;
        }

        .skill-entry.st-proficient .skill-mod,
        .skill-entry.st-proficient .skill-name {
            color: #2e6e3e;
        }

        .skill-entry.st-expertise .skill-mod,
        .skill-entry.st-expertise .skill-name {
            color: #8a6200;
        }

        .skill-entry .skill-expertise {
            margin-left: 0.3rem;
            font-size: 0.6rem;
            padding: 0 3px;
        }

        .skill-breakdown {
            font-size: 0.68rem;
            font-style: italic;
            color: var(--muted-color);
        }

        /* Labelled lines under an item card's type/rarity/cost line (tool
           Check/Utilize/Craft, scroll Cast/Range/Duration, potion Effect),
           sized to match it. */
        .gear-line {
            font-size: 0.82rem;
            color: var(--muted-color);
            margin-top: 0.1rem;
        }

        /* Spell slot checkboxes */
        .slot-box {
            display: inline-block;
            width: 1.6em;
            height: 1.6em;
            border: 1px solid currentColor;
            box-sizing: border-box;
            border-radius: 0.2em;
            vertical-align: middle;
        }

        .slot-box-group {
            display: inline-flex;
            gap: 0.5em;
            align-items: center;
            margin: 0.35em 0;
        }

        .slot-reset-label {
            display: block;
            font-size: 0.75em;
            font-style: italic;
            color: #666;
            margin-top: 0.1em;
            margin-bottom: 0.4em;
        }

        /* A slot box with the character level it's gained at under it */
        .slot-gained {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            gap: 0.12em;
        }

        .slot-gained-level {
            font-size: 0.62rem;
            line-height: 1;
            color: var(--muted-color);
        }

        /* Pact Magic slot level by character level, under the slot boxes */
        .pact-slot-levels {
            font-size: 0.82rem;
            color: var(--muted-color);
            margin: 0.1rem 0 0.2rem 0;
        }

        /* Item and tool proficiency tables */
        .item-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
            margin: 0.25rem 0;
        }

        .item-table td, .item-table th {
            border: 1px solid var(--border-color);
            padding: 3px 5px;
            vertical-align: top;
        }

        .item-title {
            color: #3a6e4a;
            font-size: 0.78rem;
            font-weight: 700;
            text-align: left;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            border-bottom: 1px solid #6a9a7a !important;
        }

        .item-label {
            font-weight: 600;
            white-space: nowrap;
            width: 1%;
        }

        .item-value {
            width: auto;
        }

        /* ── Inventory item cards ─────────────────────────────────────── */
        /* Two-column flow so short entries (most armor/weapons/gear) pack
           tightly instead of each spanning the full page width - mirrors
           .skills-columns. */
        .gear-list {
            column-count: 2;
            column-gap: 1.2rem;
        }

        .gear-entry {
            font-size: 0.85rem;
            padding: 0.35rem 0;
            max-width: none;
            break-inside: avoid;
            -webkit-column-break-inside: avoid;
            border-bottom: 1px solid #cde0d2;
        }

        /* Title row: item name and carrying checkbox always stay on
           the same line, pinned to opposite ends. */
        .gear-header {
            display: flex;
            flex-wrap: nowrap;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.5rem;
        }

        .gear-name {
            color: #3a6e4a;
            font-size: 1rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }

        /* Quick-stats flow as one wrapping unit below the title, instead
           of being split into separate left/right halves. */
        .gear-meta {
            color: var(--muted-color);
            font-size: 0.82rem;
            margin: 0.1rem 0 0 0;
        }

        .gear-carrying {
            font-size: 0.78rem;
            color: var(--muted-color);
            white-space: nowrap;
        }

        /* Hand-written count box: ~1.5x the default checkbox so a 1-2 digit
           number fits. Drawn as an empty bordered box so it prints the same
           everywhere. */
        .gear-carrying input[type='checkbox'] {
            -webkit-appearance: none;
            appearance: none;
            width: 1.5rem;
            height: 1.5rem;
            margin: 0 0 0 2px;
            border: 1px solid #555;
            border-radius: 2px;
            background: #fff;
            vertical-align: middle;
        }

        .gear-slots {
            font-weight: 700;
            color: #3a6e4a;
            font-size: 0.9rem;
            margin-left: 4px;
        }

        .gear-times {
            margin: 0 3px;
        }

        /* Inline label within quick-stats */
        .glabel {
            font-weight: 600;
            color: var(--muted-color);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-right: 2px;
        }

        /* Rarity tag colors within .gear-meta - standard tabletop/RPG
           rarity ramp (grey -> green -> blue -> purple -> orange -> red). */
        .rarity-common {
            color: var(--muted-color);
        }

        .rarity-uncommon {
            color: #2f8f4e;
            font-weight: 600;
        }

        .rarity-rare {
            color: #2a6fb0;
            font-weight: 600;
        }

        .rarity-very-rare {
            color: #7c4fb5;
            font-weight: 600;
        }

        .rarity-legendary {
            color: #c9791f;
            font-weight: 600;
        }

        .rarity-artifact {
            color: #b5342f;
            font-weight: 600;
        }

        /* Bullet separator between quick-stat items */
        .gsep {
            color: #aaa;
            margin: 0 5px;
        }

        /* Description line */
        .gear-desc {
            font-size: 0.82rem;
            color: #444;
            margin: 0.15rem 0 0 0;
        }


/* Inner table that holds the AC columns */
        table.whit-inner {
            border-collapse: collapse;
            font-size: 0.75rem;
            width: 100%;
        }

        td.whit-cond-label, th.whit-cond-label {
            font-size: 0.7rem;
            font-weight: 600;
            color: #555;
            white-space: nowrap;
            padding: 2px 5px;
            text-align: right;
            border: none;
        }

        th.whit-ac {
            color: #3a2c1c;
            font-weight: 700;
            text-align: center;
            padding: 2px 5px;
            border: 1px solid #5a4030;
            white-space: nowrap;
            min-width: 2.4em;
            font-size: 0.72rem;
            letter-spacing: 0.03em;
        }

        td.whit-pct {
            text-align: center;
            padding: 2px 5px;
            border: 1px solid #ddd;
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }

        /* Colour-code the probability cells: green → yellow → red */
        td.whit-pct[data-pct="100"],
        td.whit-pct[data-pct="95"],
        td.whit-pct[data-pct="90"],
        td.whit-pct[data-pct="85"],
        td.whit-pct[data-pct="80"] {
            color: #155724;
            font-weight: 600;
        }

        td.whit-pct[data-pct="75"],
        td.whit-pct[data-pct="70"],
        td.whit-pct[data-pct="65"],
        td.whit-pct[data-pct="60"] {
            color: #856404;
            font-weight: 600;
        }

        td.whit-pct[data-pct="55"],
        td.whit-pct[data-pct="50"],
        td.whit-pct[data-pct="45"],
        td.whit-pct[data-pct="40"] {
            color: #b35900;
            font-weight: 600;
        }

        td.whit-pct[data-pct="35"],
        td.whit-pct[data-pct="30"],
        td.whit-pct[data-pct="25"],
        td.whit-pct[data-pct="20"],
        td.whit-pct[data-pct="15"],
        td.whit-pct[data-pct="10"],
        td.whit-pct[data-pct="5"],
        td.whit-pct[data-pct="0"] {
            color: #b02a37;
            font-weight: 600;
        }

        /* ── Spell save DC fail-probability table ────────────────────────── */
        table.dc-fail-table {
            border-collapse: collapse;
            font-size: 0.75rem;
            margin: 0 0 0.75rem 0;
        }

        table.dc-fail-table th.dc-fail-dc-col {
            color: #3a2c1c;
            font-weight: 700;
            font-size: 0.72rem;
            text-align: left;
            vertical-align: middle;
            padding: 2px 8px;
            border: 1px solid #5a4030;
            white-space: nowrap;
            letter-spacing: 0.03em;
        }

        /* Condition sub-label (Normal/Adv./Disadv.) under a merged bonus cell */
        table.dc-fail-table th.dc-fail-cond-col {
            color: var(--muted-color);
            font-weight: 600;
            font-style: italic;
            font-size: 0.68rem;
            text-align: left;
            padding: 2px 8px;
            border: 1px solid #ddd;
            white-space: nowrap;
        }

        /* Spell school colors — preserved in print */
        span[style*="color:"] {
            print-color-adjust: exact;
            -webkit-print-color-adjust: exact;
        }

        /* ── Spellcasting headline: Ability / DC / Attack stat tiles ────── */
        .spell-headline {
            max-width: 100%;
            margin: 0.4rem 0 0.9rem 0;
        }

        .spell-headline-group {
            display: flex;
            gap: 0.6rem;
            flex-wrap: wrap;
            max-width: none;
            margin: 0 0 0.5rem 0;
            padding: 0;
        }

        .spell-stat-tile {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 0.1rem;
            min-width: 5em;
            max-width: none;
            margin: 0;
            padding: 0.25rem 0.6rem;
            border: 1px solid #b89060;
            border-radius: 4px;
        }

        .spell-stat-label {
            font-size: 0.6rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
            white-space: nowrap;
        }

        .spell-stat-value {
            font-size: 1.15rem;
            font-weight: 700;
            color: #3a2c1c;
            line-height: 1.15;
        }

        .spell-stat-value.spell-stat-ability {
            font-size: 1rem;
        }

        /* DC / attack written as a formula - longer than a number, so smaller */
        .spell-stat-value.spell-stat-formula {
            font-size: 0.85rem;
            font-weight: 600;
        }

        /* Probability tables are reference material, not the headline stat */
        .spell-tables-secondary {
            max-width: 100%;
            margin: 0 0 0.75rem 0;
        }

        .spell-tables-secondary .spell-tables-caption {
            max-width: none;
            margin: 0 0 0.25rem 0;
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted-color);
        }

        .spell-tables-secondary table.dc-fail-table {
            opacity: 0.85;
        }

        /* ── Overview: HP/AC/Initiative/Speed/Prof. tiles + detail chips ────
           Table-free by design. Stats glanced at constantly in play (HP
           above all) get large tiles; everything else the player already
           knows (class, proficiencies, languages...) is a compact chip. */
        .overview-section {
            margin: 0.5rem 0 0.75rem 0;
        }

        /* Legal but bad build choices (e.g. armor worn without training). */
        .sheet-warning {
            margin: 0.4rem 0;
            padding: 0.45rem 0.7rem;
            border-left: 4px solid #d97706;
            background: #fff4e5;
            color: var(--text-color);
        }

        .overview-tiles {
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            gap: 0.6rem;
            margin: 0 0 0.5rem 0;
        }

        .stat-tile {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 0.1rem;
            min-width: 4.2em;
            padding: 0.3rem 0.7rem;
            border: 1px solid #b89060;
            border-radius: 6px;
        }

        .stat-tile-label {
            font-size: 0.62rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
            white-space: nowrap;
        }

        .stat-tile-value {
            font-size: 1.3rem;
            font-weight: 700;
            color: #3a2c1c;
            line-height: 1.2;
            white-space: nowrap;
        }

        .stat-tile-sub {
            font-size: 0.62rem;
            color: #7a6a50;
            white-space: nowrap;
        }

        /* HP is checked constantly during play — give it outsized emphasis */
        .stat-tile-hero {
            min-width: 5.5em;
            padding: 0.4rem 1rem;
            border-width: 2px;
            border-color: #9a3a3a;
        }

        .stat-tile-hero .stat-tile-value {
            font-size: 2.1rem;
            color: #7a2020;
        }

        /* Class-resource tiles (e.g. Martial Arts die, Focus Points) - a
           class's signature numbers, called out like HP but in their own
           accent color so they don't compete with HP for urgency. Smaller
           than the overview tiles since these sit inside a feature card
           rather than at the top of the sheet. */
        .stat-tile-resource {
            min-width: 3em;
            padding: 0.2rem 0.5rem;
            border-width: 2px;
            border-color: #4a7a4a;
        }

        .stat-tile-resource .stat-tile-label {
            font-size: 0.56rem;
        }

        .stat-tile-resource .stat-tile-value {
            font-size: 1rem;
            color: #2a5a2a;
        }

        .overview-details {
            display: flex;
            flex-wrap: wrap;
            gap: 0.3rem 1.2rem;
            font-size: 0.8rem;
            padding: 0.4rem 0.6rem;
            border: 1px solid var(--border-color);
            border-radius: 4px;
        }

        .od-label {
            font-weight: 600;
            color: #3a2c1c;
            margin-right: 0.25rem;
        }

        /* The base div rule boxes every div to a centered 700px column;
           inside the items section everything instead runs full width,
           flush left. :where() keeps the nested rule at element
           specificity, so card classes' own margins/padding still win. */
        .items-section,
        :where(.items-section) div {
            max-width: none;
            margin-left: 0;
            margin-right: 0;
            padding-left: 0;
            padding-right: 0;
        }

        /* Items subsection headings (Wealth & Carrying Capacity, Armor,
           Weapons, Tools, Other items): one style, a step below the h2,
           with a thin rule under each so it separates the sections. */
        .items-section h3 {
            color: #3a2c1c;
            font-size: 1.05rem;
            font-weight: 600;
            letter-spacing: 0.02em;
            border-bottom: 1px solid #d8c8a8;
            padding-bottom: 0.1em;
            margin: 1.4rem 0 0.3rem 0;
        }

        .items-section > h3:first-child {
            margin-top: 0.4rem;
        }

        /* Wallet (left) / carrying capacity (right) header row above the
           item cards - a two-sided layout instead of one flat chip list. */
        .wallet-carry-row {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 0.4rem 1.2rem;
            font-size: 0.88rem;
            margin: 0 0 0.4rem 0;
        }

        /* Starting Gold (computed) above Current Gold (blank line for the
           player to pen in as it changes during play). */
        .wallet-block {
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            gap: 0.2rem;
        }

        .carrying-block {
            display: flex;
            flex-direction: column;
            align-items: flex-end;
            gap: 0.2rem;
        }

        /* Per-source slot pips - smaller and right-aligned so several
           carrying-capacity sources stack compactly instead of sprawling
           into wide chips. */
        .carrying-source {
            display: flex;
            align-items: center;
            gap: 0.3rem;
            font-size: 0.82rem;
            color: var(--muted-color);
        }

        .cs-label {
            white-space: nowrap;
        }

        .carrying-source .slot-box {
            width: 0.85em;
            height: 0.85em;
        }

        .carrying-source .slot-box-group {
            gap: 0.22em;
            flex-wrap: wrap;
            justify-content: flex-end;
            max-width: 10em;
        }

        .xp-blank {
            display: inline-block;
            min-width: 4rem;
            height: 1.2em;
            border-bottom: 1px solid #999;
        }

        /* ── Blank fill-in lines (blank character template) ─────────────────
           Same idea as .xp-blank - an underline instead of a value, for a
           printable sheet meant to be filled out by hand. Sized variants
           for the different field widths a blank template needs. An empty
           element with only a border-bottom has no content to give it
           height, so it collapses to a hairline with nothing to write in -
           an explicit height keeps room above the line. */
        .blank-fill {
            display: inline-block;
            min-width: 4rem;
            height: 1.2em;
            border-bottom: 1px solid #999;
        }

        .blank-fill-sm {
            min-width: 2rem;
        }

        .blank-fill-lg {
            min-width: 8rem;
        }

        .blank-fill-xl {
            min-width: 14rem;
        }

        /* ── Status Section (Inspiration, Death Saves, Hit Dice, Exhaustion,
           Conditions) ─────────────────────────────────────────────────────
           Sits inside the Overview right under the HP tile, so everything
           tracked mid-fight is in one place. Pen-fillable, not interactive -
           the sheet is meant to be printed and marked by hand, so these reuse
           the .pen-box square (same idea as .slot-box for spell slots)
           instead of real form controls. Each tracker is a small labelled
           box in the same style as the stat tiles above it. */
        .status-section,
        :where(.status-section) div {
            max-width: none;
            margin: 0;
            padding: 0;
        }

        .status-section {
            margin: 0 0 0.5rem 0;
        }

        .status-trackers {
            display: flex;
            flex-wrap: wrap;
            align-items: stretch;
            gap: 0.6rem;
            margin-bottom: 0.5rem;
        }

        .status-section .status-tracker {
            flex: 1 1 auto;
            display: flex;
            flex-direction: column;
            gap: 0.2rem;
            padding: 0.3rem 0.7rem 0.4rem 0.7rem;
            border: 1px solid #b89060;
            border-radius: 6px;
        }

        .status-tracker-label {
            font-size: 0.62rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
            white-space: nowrap;
        }

        .status-tracker-row {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.8rem;
        }

        .status-row-label {
            min-width: 4.2em;
            font-weight: 600;
            color: #3a2c1c;
        }

        .status-marks {
            display: inline-flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.25rem;
        }

        /* Inspiration: one big box, centered in its tile */
        .status-section .status-tracker-inspiration {
            align-items: center;
        }

        .status-tracker-inspiration .status-marks {
            flex: 1;
        }

        .pen-box.pen-box-lg {
            width: 1.4em;
            height: 1.4em;
        }

        .pen-box.pen-circle {
            border-radius: 50%;
        }

        /* Hit-dice spent boxes inside the overview detail chip */
        .hit-dice-marks {
            gap: 0.15rem;
            margin-right: 0.3rem;
            vertical-align: middle;
        }

        .exhaustion-level {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            gap: 0.05rem;
            margin-right: 0.1rem;
        }

        .exhaustion-num {
            font-size: 0.6rem;
            line-height: 1;
            color: #7a6a50;
        }

        .conditions-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(7.2rem, 1fr));
            gap: 0.25rem 0.6rem;
            padding: 0.4rem 0.6rem;
            border: 1px solid var(--border-color);
            border-radius: 4px;
        }

        .status-section .conditions-grid {
            padding: 0.4rem 0.6rem;
        }

        .conditions-label {
            grid-column: 1 / -1;
        }

        .status-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            font-size: 0.8rem;
            white-space: nowrap;
        }

        .hp-temp {
            display: inline-flex;
            align-items: flex-end;
            gap: 0.25rem;
        }

        .hp-temp-blank {
            display: inline-block;
            width: 2.2em;
            height: 1.1em;
            border-bottom: 1px solid #999;
        }

        .pen-box {
            display: inline-block;
            width: 0.85em;
            height: 0.85em;
            border: 1px solid currentColor;
            box-sizing: border-box;
            border-radius: 0.15em;
            vertical-align: middle;
            flex-shrink: 0;
        }

        /* Current-HP blank on the HP tile: an underline (same treatment as
           .blank-fill) rather than a pen-box square, since HP values can
           run to two or three digits. */
        .hp-blank {
            display: inline-block;
            width: 1.4em;
            height: 1.2em;
            border-bottom: 1px solid #999;
        }

        .hp-slash {
            font-weight: 400;
        }

        /* ── Spell Concentration Checkbox ────────────────────────────────── */
        .spell-concentration-checkbox {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            margin-left: 0.4rem;
            vertical-align: middle;
        }

        .spell-concentration-checkbox input[type='checkbox'] {
            width: 1em;
            height: 1em;
            cursor: pointer;
            vertical-align: middle;
        }
        """
