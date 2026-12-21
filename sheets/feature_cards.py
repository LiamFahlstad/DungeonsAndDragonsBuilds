"""Feature cards: how a Feature is rendered on the sheet. A Feature itself only
supplies content (name, description hooks, uses, activation, usage tags);
everything here turns that into HTML."""

from typing import Sequence, TextIO

from engine.features.feature import Feature, FeatureTrigger, FeatureUses, RegainedOn
from engine.features.feature_text import (
    Block,
    Facts,
    LevelTrack,
    Option,
    Paragraph,
    StatBlock,
    Table,
)
from engine.character.character import Character
from engine.features.feature_labels import feature_label
from sheets import html
from sheets.creature_stat_blocks import feature_description, render_stat_block
from sheets.feature_order import ordered_extensions

# The improved-description boxes and tables (engine/features/feature_text.py),
# shared with spell cards, whose descriptions use the same blocks.
IMPROVED_DESCRIPTION_CSS = """        /* Improved descriptions (Feature.get_improved_description): the
           same rules as the source text, laid out for reading at a glance.
           Facts and each option are a contained, bordered table - a label
           column and a value column - so the card reads as a few tidy
           boxes rather than loose lines. Kept whole across page breaks. */
        .feature-box {
            width: 100%;
            border-collapse: collapse;
            border: 1px solid #c9b48e;
            margin: 0.45rem 0;
            font-size: 0.84rem;
            break-inside: avoid;
        }

        .feature-box th,
        .feature-box td {
            padding: 4px 8px;
            border-top: 1px solid #ebe0cb;
            vertical-align: top;
            text-align: left;
        }

        /* One label width for every box, so values line up down the card. */
        .feature-box .feature-box-label {
            width: 6.5rem;
            font-weight: 700;
            color: #6a5636;
        }

        /* An option's name, as the box's header row. */
        .feature-box .feature-box-header {
            border-top: none;
            border-bottom: 1.5px solid #b89060;
            padding: 5px 8px;
        }

        .feature-option-name {
            font-size: 0.95rem;
            font-weight: 700;
            color: #3a2c1c;
            margin-right: 0.45rem;
        }

        .feature-box td p {
            margin: 0;
        }

        .feature-box .feature-table {
            margin: 0;
        }

        /* Tables embedded inside feature descriptions (e.g. item/plan lists) */
        .feature-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.82rem;
            margin: 0.4rem 0;
        }

        .feature-table td,
        .feature-table th {
            border: 1px solid var(--border-color);
            padding: 3px 7px;
            vertical-align: top;
            text-align: left;
        }

        .feature-table th {
            color: #3a2c1c;
            font-weight: 700;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border-bottom: 2px solid #9a7040;
        }

        /* Level tracks: a narrow column per level, merged runs centred */
        .level-track {
            table-layout: fixed;
        }

        .level-track td,
        .level-track th {
            padding: 2px 0;
            text-align: center;
        }

        .level-track th.lt-label {
            width: 8.5rem;
            padding: 2px 6px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }

        .level-track tr:first-child th {
            border-bottom: 2px solid #9a7040;
        }

"""

FEATURE_CARD_CSS = (
    """/* ── Feature cards ───────────────────────────────────────────────── */
        .features {
            max-width: 100%;
        }

        .feature-card {
            margin: 0 0 0.4rem 0;
            max-width: none;
            padding: 0 0 0.4rem 0;
            break-inside: avoid;
            -webkit-column-break-inside: avoid;
        }

        .feature-card + .feature-card {
            border-top: 2px solid #9a7040;
            padding-top: 0.4rem;
        }

        .feature-header {
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 0.8rem;
            padding: 5px 10px;
            border-bottom: 1px solid #d8c8a8;
            max-width: none;
            margin: 0;
        }

        .feature-name-group {
            display: flex;
            align-items: baseline;
            gap: 0.5rem;
        }

        .feature-name {
            font-size: 1rem;
            font-weight: 700;
            color: #4a3020;
            letter-spacing: 0.02em;
        }

        /* Flags when a feature is used (FeatureTrigger): Passive, Action,
           Bonus Action, Reaction, No Action, On Hit, On Spell Cast, On
           Initiative, After Short Rest, After Long Rest. A Passive one has
           nothing here to actively track. The action colors mirror the spell
           tag chips (.stag-*) so the two systems read consistently. */
        .feature-trigger-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border-radius: 3px;
            padding: 1px 6px;
        }

        .feature-trigger-tag.tag-passive {
            border: 1px solid #bbb;
            color: var(--muted-color);
        }

        .feature-trigger-tag.tag-action {
            border: 1px solid #3a6090;
            color: #3a6090;
        }

        .feature-trigger-tag.tag-bonus_action {
            border: 1px solid #2a9d5f;
            color: #1a7a45;
        }

        .feature-trigger-tag.tag-reaction {
            border: 1px solid #c8672a;
            color: #a8501a;
        }

        .feature-trigger-tag.tag-no_action {
            border: 1px solid #7a7f87;
            color: #555a62;
        }

        .feature-trigger-tag.tag-on_hit {
            border: 1px solid #b23a3a;
            color: #962828;
        }

        .feature-trigger-tag.tag-on_cast {
            border: 1px solid #2a8a9d;
            color: #1a6a7a;
        }

        .feature-trigger-tag.tag-on_initiative {
            border: 1px solid #b08a1a;
            color: #8a6a0a;
        }

        .feature-trigger-tag.tag-after_short_rest,
        .feature-trigger-tag.tag-after_long_rest {
            border: 1px solid #6a4c93;
            color: #5a3c83;
        }

        /* Dims passive feature cards so the eye is drawn to features that
           need active tracking, without hiding the passive ones entirely. */
        .feature-card.is-passive {
            opacity: 0.62;
        }

        /* Flags a feature's effect duration (e.g. "10 Minutes", "1 Minute or
           Until Incapacitated") the same way .feature-trigger-tag flags when
           it's used. Free-text rather than a fixed set of values, so it gets
           its own neutral color rather than one of the action-type colors. */
        .feature-duration-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border: 1px solid #7a4f9e;
            color: #7a4f9e;
            border-radius: 3px;
            padding: 1px 6px;
        }

        /* Flags the saving throw DC a feature imposes (Feature.calculate_dc),
           so the number is on the card even when the text only gives the
           formula. Own neutral color, like the range chip. */
        .feature-dc-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border: 1px solid #a0522d;
            color: #8b4513;
            border-radius: 3px;
            padding: 1px 6px;
        }

        /* Flags a feature's range/area (e.g. "30 Feet", "20-Foot Cone", "Self")
           the same way .feature-duration-tag flags duration. Free-text, own
           neutral color distinct from the other chips. */
        .feature-range-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border: 1px solid #2a8f96;
            color: #227277;
            border-radius: 3px;
            padding: 1px 6px;
        }

        /* Flags what a feature's effect *does* - Heal, Buff, Control, Damage -
           so the card can be scanned for role at a glance. A feature can carry
           more than one (e.g. an attack that also imposes a condition is both
           Damage and Control), so each tag renders as its own chip. */
        .feature-usage-tag {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border-radius: 3px;
            padding: 1px 6px;
        }

        .feature-usage-tag.tag-heal {
            border: 1px solid #2a9d5f;
            color: #1a7a45;
        }

        .feature-usage-tag.tag-buff {
            border: 1px solid #4a6fd4;
            color: #34519e;
        }

        .feature-usage-tag.tag-control {
            border: 1px solid #b8447a;
            color: #96335f;
        }

        .feature-usage-tag.tag-damage {
            border: 1px solid #c23b3b;
            color: #a52a2a;
        }

        .feature-usage-tag.tag-utility {
            border: 1px solid #6b7280;
            color: #4b5563;
        }

        .feature-usage-tag.tag-summon {
            border: 1px solid #8b5cf6;
            color: #6d28d9;
        }

        .feature-card.is-passive .feature-name {
            color: var(--muted-color);
        }

        .feature-card.is-passive .feature-origin {
            color: #a89a80;
        }

        .feature-origin {
            font-size: 0.75rem;
            color: #9a7040;
            font-style: italic;
            white-space: nowrap;
            flex-shrink: 0;
        }

        .feature-body {
            padding: 0.4rem 0.7rem;
            font-size: 0.88rem;
            max-width: none;
            margin: 0;
        }

        .feature-body p {
            margin: 0.3em 0;
        }

        .feature-body ul,
        .feature-body ol {
            margin: 0.3em 0 0.3em 1.2em;
        }

        /* The stats panel at the bottom of a card body: one labelled row per
           tracked number - "Uses" (the use boxes), "Dice" (a FeatureDice
           progression) and "Scaling" (get_resource_tiles values such as
           Rage Damage). Label column on the left, content on the right.

           Progressions are drawn as a track of every step - value on top,
           the levels it covers underneath - joined by chevrons. No step is
           highlighted as "current": the page isn't reprinted on level-up.

           Every div here resets the base div rule (a centered 700px
           column), whose auto margins would otherwise spread the steps
           across the card. Boxes are never filled: they stay white so
           they can be ticked or written in. */
        .feature-stats {
            display: grid;
            grid-template-columns: max-content 1fr;
            column-gap: 0.8rem;
            row-gap: 0.45rem;
            align-items: center;
            max-width: none;
            margin: 0.5rem 0 0.2rem 0;
            padding: 0.4rem 0.6rem;
            border: 1px solid #d8c8a8;
            border-radius: 5px;
            background: #fff;
            break-inside: avoid;
        }

        .feature-stat-label {
            font-size: 0.66rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
            white-space: nowrap;
        }

        .feature-stat-value {
            max-width: none;
            margin: 0;
            padding: 0;
            min-width: 0;
        }

        .feature-stats .slot-box-group {
            margin: 0;
            padding: 0;
            flex-wrap: wrap;
        }

        .feature-stats .slot-reset-label {
            margin: 0.15em 0 0 0;
        }

        .slot-box {
            background: #fff;
        }

        .feature-track-header {
            display: flex;
            align-items: baseline;
            gap: 0.4rem;
            max-width: none;
            margin: 0 0 0.2rem 0;
            padding: 0;
        }

        .feature-track-title {
            font-size: 0.78rem;
            font-weight: 700;
            color: #3a2c1c;
        }

        .feature-track-basis {
            font-size: 0.66rem;
            font-style: italic;
            color: #7a6a50;
        }

        .feature-track {
            display: flex;
            flex-wrap: wrap;
            align-items: stretch;
            row-gap: 0.3rem;
            max-width: none;
            margin: 0;
            padding: 0;
        }

        .feature-track-step {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            min-width: 2.8em;
            max-width: none;
            margin: 0;
            padding: 0.15rem 0.45rem;
            border: 1.5px solid #9a7040;
            border-radius: 6px;
            background: #fff;
        }

        /* The chevron between two steps. */
        .feature-track-step + .feature-track-step {
            margin-left: 1rem;
            position: relative;
        }

        .feature-track-step + .feature-track-step::before {
            content: "\\203A";
            position: absolute;
            left: -0.8rem;
            top: 50%;
            transform: translateY(-55%);
            font-size: 1rem;
            font-weight: 700;
            color: #9a7040;
        }

        .feature-track-value {
            font-size: 0.95rem;
            font-weight: 700;
            color: #3a2c1c;
            line-height: 1.15;
            white-space: nowrap;
        }

        .feature-track-levels {
            font-size: 0.56rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #7a6a50;
            white-space: nowrap;
        }

        .feature-track-note {
            display: block;
            margin-top: 0.15rem;
            font-size: 0.68rem;
            color: #6a5636;
        }

"""
    + IMPROVED_DESCRIPTION_CSS
    + """        /* Feature upgrade blocks (nested inside .feature-body) */
        .feature-upgrade {
            margin-top: 0.5rem;
            border-left: 3px solid #9abbe0;
            border-radius: 0 3px 3px 0;
            padding: 0.3rem 0.6rem;
            max-width: none;
        }

        .feature-upgrade-label {
            display: block;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #3a6090;
            margin-bottom: 0.15rem;
        }

        .feature-upgrade-body {
            font-size: 0.85rem;
            color: #333;
            max-width: none;
            margin: 0;
            padding: 0;
        }

        .inv-source {
            font-size: 0.75em;
            color: #999;
            font-style: italic;
            margin-top: 0.35em;
        }

        """
)


# ── Descriptions ─────────────────────────────────────────────────────────────


def render_feature_description(
    feature: Feature,
    character: Character,
    source_text: bool = False,
) -> str | None:
    """The card body's HTML, or None when the feature has no description.

    The improved description is shown in place of the source text when the
    feature has one (source_text=True - run_character_creator.py --source-text
    - shows the source instead)."""
    if not source_text:
        improved = feature.get_improved_description(character)
        if improved is not None:
            return improved_description_to_html(improved)
    description = feature_description(feature, character)
    if description is None:
        return None
    return description_to_html(description)


def improved_description_to_html(blocks: "list[Block]") -> str:
    """An improved description (engine/features/feature_text.py) as HTML."""
    return html.highlight_damage_types("".join(_block_html(b) for b in blocks))


def _block_html(block: Block) -> str:
    """A top-level block: paragraphs as text, everything else as a
    contained .feature-box table."""
    if isinstance(block, Paragraph):
        return _paragraphs_html(block)
    if isinstance(block, Facts):
        return f"<table class='feature-box'>{_box_rows(block)}</table>\n"
    if isinstance(block, Table):
        return _table_html(block)
    if isinstance(block, LevelTrack):
        return _level_track_html(block)
    if isinstance(block, StatBlock):
        return render_stat_block(block) + "\n"
    if isinstance(block, Option):
        header = (
            "<tr><th class='feature-box-header' colspan='2'>"
            f"<span class='feature-option-name'>{block.name}</span>"
            "</th></tr>"
        )
        rows = "".join(_box_rows(inner) for inner in block.blocks)
        return f"<table class='feature-box'>{header}{rows}</table>\n"
    raise TypeError(f"Unknown improved-description block: {block!r}")


def _box_rows(block: Block) -> str:
    """A block as rows of a .feature-box: facts as label/value rows, any
    other block as one full-width row."""
    if isinstance(block, Facts):
        return "".join(
            f"<tr><th class='feature-box-label'>{label}</th><td>{value}</td></tr>"
            for label, value in block.rows
        )
    if isinstance(block, Paragraph):
        return f"<tr><td colspan='2'>{_paragraphs_html(block)}</td></tr>"
    if isinstance(block, Table):
        return f"<tr><td colspan='2'>{_table_html(block)}</td></tr>"
    if isinstance(block, LevelTrack):
        return f"<tr><td colspan='2'>{_level_track_html(block)}</td></tr>"
    if isinstance(block, StatBlock):
        return f"<tr><td colspan='2'>{render_stat_block(block)}</td></tr>"
    raise TypeError(f"Can't nest {type(block).__name__} inside an Option")


def _paragraphs_html(block: Paragraph) -> str:
    return "".join(
        f"<p>{_bolden_line(line.strip())}</p>\n"
        for line in block.text.split("\n")
        if line.strip()
    )


def _table_html(block: Table) -> str:
    header = "".join(f"<th>{column}</th>" for column in block.columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in block.rows
    )
    return f"<table class='feature-table'><tr>{header}</tr>{body}</table>\n"


def _level_track_html(block: LevelTrack) -> str:
    """Levels across the top, one row per series; consecutive levels with
    the same value share one cell (colspan)."""
    header = f"<th class='lt-label'>{block.level_label}</th>" + "".join(
        f"<th>{level}</th>" for level in block.levels
    )
    body = ""
    for label, values in block.series:
        cells = ""
        start = 0
        for end in range(1, len(values) + 1):
            if end == len(values) or values[end] != values[start]:
                span = end - start
                colspan = f" colspan='{span}'" if span > 1 else ""
                cells += f"<td{colspan}>{values[start]}</td>"
                start = end
        body += f"<tr><th class='lt-label'>{label}</th>{cells}</tr>"
    return f"<table class='feature-table level-track'><tr>{header}</tr>{body}</table>\n"


def description_to_html(description: str) -> str:
    """A feature's description text as HTML: boxes, tables, indented bullet
    lists ("    * ", "        - ", "            > "), bolded lead-ins and
    colored damage types."""
    processed = description
    processed = html.tables_to_html(processed)

    bullet_prefixes = [
        ("            > ", 3),
        ("        - ", 2),
        ("    * ", 1),
    ]

    lines = processed.split("\n")
    html_parts: list[str] = []
    open_levels: list[int] = []

    def close_levels_down_to(target_level: int):
        while open_levels and open_levels[-1] > target_level:
            html_parts.append("</ul>")
            open_levels.pop()

    def close_all_levels():
        while open_levels:
            html_parts.append("</ul>")
            open_levels.pop()

    for line in lines:
        bullet_level = 0
        bullet_text = None
        for prefix, level in bullet_prefixes:
            if line.startswith(prefix):
                bullet_level = level
                bullet_text = line[len(prefix) :]
                break

        if bullet_level > 0:
            assert bullet_text is not None
            close_levels_down_to(bullet_level)
            if not open_levels or open_levels[-1] < bullet_level:
                html_parts.append("<ul>")
                open_levels.append(bullet_level)
            html_parts.append(f"<li>{_bolden_line(bullet_text)}</li>")
        else:
            close_all_levels()
            stripped = line.strip()
            if stripped:
                if stripped.startswith("<"):
                    html_parts.append(stripped)
                else:
                    html_parts.append(f"<p>{_bolden_line(stripped)}</p>")

    close_all_levels()

    result = "\n".join(html_parts)
    if result and not result.endswith("\n"):
        result += "\n"
    return html.highlight_damage_types(result)


def _bolden_line(text: str) -> str:
    bolded = html.bold_lead_in(text)
    if bolded is not None:
        return bolded
    return text


# ── Cards ────────────────────────────────────────────────────────────────────


def write_feature_card(
    feature: Feature,
    character: Character,
    file: TextIO,
    max_level: int | None = None,
    show_tags: bool = False,
    source_text: bool = False,
) -> None:
    """The feature's card, with its extensions nested as upgrade blocks. On a
    per-level page (max_level set), extensions granted above the page's level,
    or above the parent's level (they get a card of their own there), are
    left out. show_tags adds the header tag chips (action, duration, range,
    save DC, usage roles); the Passive tag is shown either way. source_text
    shows each feature's source text instead of its improved description."""
    html_description = render_feature_description(feature, character, source_text)
    if html_description is None:
        return

    _write_card_open(
        feature, character, file, feature_label(feature, character), show_tags
    )

    file.write(f"{html_description}\n")
    file.write(_stats_panel_html(feature, character))
    _write_extension_blocks(feature, character, file, max_level, show_tags, source_text)
    _write_card_close(file)


def _write_extension_blocks(
    feature: Feature,
    character: Character,
    file: TextIO,
    max_level: int | None,
    show_tags: bool,
    source_text: bool,
) -> None:
    """`feature`'s extensions as upgrade blocks, each followed by its own
    (an extension of an extension: Physician's Touch under Hand of Harm).
    On a per-level page (max_level set), one granted above the page's level
    or above its parent's (it gets a card of its own there) is left out,
    and its own extensions with it."""
    parent_level = character.stamp_of(feature).level
    for extension in ordered_extensions(character, feature):
        extension_level = character.stamp_of(extension).level
        if max_level is not None:
            if extension_level > max_level:
                continue
            if extension_level > parent_level:
                continue

        extension_html = render_feature_description(extension, character, source_text)
        if extension_html is None:
            continue
        extension_tags = "".join(
            f" {tag}" for tag in _header_tags_html(extension, character, show_tags)
        )
        label = feature_label(extension, character)
        file.write(
            _upgrade_block_html(
                f"{label}: {extension.name}{extension_tags}",
                extension_html,
                _stats_panel_html(extension, character),
            )
        )
        _write_extension_blocks(
            extension, character, file, max_level, show_tags, source_text
        )


def write_extension_card(
    feature: Feature,
    character: Character,
    file: TextIO,
    parent_name: str,
    show_tags: bool = False,
    source_text: bool = False,
) -> None:
    """An extension as a card of its own on its level page, flagged as
    extending `parent_name` (with the same blue-label styling as a nested
    upgrade block)."""
    html_description = render_feature_description(feature, character, source_text)
    if html_description is None:
        return

    # The card header already carries this feature's tags (Passive included),
    # so the label only names the parent.
    _write_card_open(
        feature, character, file, feature_label(feature, character), show_tags
    )
    file.write(
        _upgrade_block_html(
            f"Extends {parent_name}",
            html_description,
            _stats_panel_html(feature, character),
        )
    )
    # Its own extensions granted at its level or below (an extension of an
    # extension); those above get their own card.
    _write_extension_blocks(
        feature,
        character,
        file,
        character.stamp_of(feature).level,
        show_tags,
        source_text,
    )
    _write_card_close(file)


def _write_card_open(
    feature: Feature,
    character: Character,
    file: TextIO,
    label: str,
    show_tags: bool = False,
) -> None:
    """Write a card's header (name, tag chips, origin) and open its body.
    Close with _write_card_close."""
    if feature.passive:
        card_class = "feature-card is-passive"
    else:
        card_class = "feature-card"
    file.write(f"<div class='{card_class}'>\n")
    file.write("<div class='feature-header'>\n")
    file.write("<span class='feature-name-group'>\n")
    file.write(f"<span class='feature-name'>{feature.name}</span>\n")
    for tag in _header_tags_html(feature, character, show_tags):
        file.write(f"{tag}\n")
    file.write("</span>\n")
    file.write(f"<span class='feature-origin'>{label}</span>\n")
    file.write("</div>\n")
    file.write("<div class='feature-body'>\n")


def _write_card_close(file: TextIO) -> None:
    file.write("</div>\n")
    file.write("</div>\n")


def _upgrade_block_html(label: str, body_html: str, stats_html: str = "") -> str:
    """An extension rendered as a blue-labelled .feature-upgrade block, its
    own stats panel (if any) below its text."""
    return (
        f"<div class='feature-upgrade'>\n"
        f"<span class='feature-upgrade-label'>{label}</span>\n"
        f"<div class='feature-upgrade-body'>{body_html}{stats_html}</div>\n"
        f"</div>\n"
    )


def _stats_panel_html(feature: Feature, character: Character) -> str:
    """The card's .feature-stats panel: a "Uses" row for its use boxes, a
    "Dice" row per FeatureDice and a "Scaling" row per resource-tile group.
    Empty when the feature has none of them."""
    rows: list[tuple[str, str]] = []
    if feature.uses is not None:
        rows.append(("Uses", _uses_html(feature.uses)))
    for dice in feature.dice:
        rows.append(
            (
                "Dice",
                _track_html(
                    dice.label,
                    f"by {dice.level_basis}",
                    [(f"Lv {levels}", str(value)) for levels, value in dice.steps()],
                    dice.note,
                ),
            )
        )
    for group_label, steps in feature.get_resource_tiles(character) or []:
        rows.append(("Scaling", _track_html(group_label, None, steps, None)))
    if not rows:
        return ""
    cells = "".join(
        f"<span class='feature-stat-label'>{label}</span>"
        f"<div class='feature-stat-value'>{content}</div>"
        for label, content in rows
    )
    return f"<div class='feature-stats'>{cells}</div>\n"


def _track_html(
    title: str,
    basis: str | None,
    steps: list[tuple[str, str]],
    note: str | None,
) -> str:
    """A level progression as a .feature-track: one step per (levels, value),
    joined by chevrons, under a title."""
    basis_html = (
        f"<span class='feature-track-basis'>{basis}</span>" if basis is not None else ""
    )
    steps_html = "".join(
        "<div class='feature-track-step'>"
        f"<span class='feature-track-value'>{value}</span>"
        f"<span class='feature-track-levels'>{levels}</span>"
        "</div>"
        for levels, value in steps
    )
    note_html = (
        f"<span class='feature-track-note'>{note}</span>" if note is not None else ""
    )
    return (
        "<div class='feature-track-header'>"
        f"<span class='feature-track-title'>{title}</span>{basis_html}"
        "</div>"
        f"<div class='feature-track'>{steps_html}</div>"
        f"{note_html}"
    )


# ── Tag chips ────────────────────────────────────────────────────────────────


def _header_tags_html(
    feature: Feature,
    character: Character,
    show_tags: bool = False,
) -> list[str]:
    """The tag chips shown beside a feature's name, in display order: the
    Trigger tag always, and - only with show_tags (run_character_creator.py
    --feature-tags) - duration, range, save DC and usage roles."""
    activation = feature.activation
    trigger_tag = _trigger_tag_html(feature.trigger)
    if not show_tags:
        return [trigger_tag] if trigger_tag else []
    tags = [
        trigger_tag,
        _duration_tag_html(activation.duration_text),
        _range_tag_html(activation.range, activation.range_shape),
        _dc_tag_html(feature.calculate_dc(character)),
        _usage_tags_html(feature.usage_tags),
    ]
    return [tag for tag in tags if tag]


def _trigger_tag_html(trigger: FeatureTrigger | None) -> str:
    if trigger is None:
        return ""
    return (
        f"<span class='feature-trigger-tag tag-{trigger.value}'>{trigger.label}</span>"
    )


def _duration_tag_html(duration: str | None) -> str:
    if duration is None:
        return ""
    return f"<span class='feature-duration-tag'>Duration: {duration}</span>"


def _range_tag_html(range_text: str | None, range_shape: str | None = None) -> str:
    if range_text is None:
        return ""
    label = f"{range_text} ({range_shape})" if range_shape else range_text
    return f"<span class='feature-range-tag'>Range: {label}</span>"


# In display order, regardless of the order a feature lists them in.
_USAGE_LABELS = {
    "damage": "Damage",
    "heal": "Heal",
    "buff": "Buff",
    "control": "Control",
    "utility": "Utility",
    "summon": "Summon",
}


def _dc_tag_html(dc: int | None) -> str:
    if dc is None:
        return ""
    return f"<span class='feature-dc-tag'>Save DC {dc}</span>"


def _usage_tags_html(usage_tags: Sequence[str] | None) -> str:
    if not usage_tags:
        return ""
    ordered = [tag for tag in _USAGE_LABELS if tag in usage_tags]
    return " ".join(
        f"<span class='feature-usage-tag tag-{tag}'>{_USAGE_LABELS[tag]}</span>"
        for tag in ordered
    )


def _uses_html(uses: FeatureUses) -> str:
    return html.render_slot_boxes(
        uses.max_uses,
        regain_all_on=uses.regain_all_on,
        regain_x_on=uses.regain_x_on,
        current_formula=uses.current_formula,
        gained_at=uses.gained_at,
    )


# What each regain cadence clears on the interactive sheet's rest buttons:
# "short" (a short or a long rest), "long" (a long rest only) or "" (cleared
# by hand). A long rest restores what a short rest does.
_REST_RESETS = {
    RegainedOn.SHORT_REST: "short",
    RegainedOn.SHORT_OR_LONG_REST: "short",
    RegainedOn.LONG_REST: "long",
    RegainedOn.INITIATIVE_ROLL: "",
    RegainedOn.OTHER: "",
}


def current_uses_html(feature: Feature, character: Character) -> str:
    """For the interactive sheet: the uses the character has at its level,
    as clickable boxes that the rest buttons clear by the feature's regain
    cadence."""
    uses = feature.uses
    assert uses is not None
    reset = _REST_RESETS[uses.regain_all] if uses.regain_all is not None else ""
    short_rest_regain = 0
    if uses.regain_some is not None:
        count, cadence = uses.regain_some
        if _REST_RESETS[cadence] == "short":
            short_rest_regain = count
    regain_parts = []
    if uses.regain_x_on is not None:
        count, cadence_label = uses.regain_x_on
        regain_parts.append(f"{count} on a {cadence_label}")
    if uses.regain_all_on is not None:
        everything = "all" if regain_parts else ""
        regain_parts.append(f"{everything} on a {uses.regain_all_on}".strip())
    regain_label = ", ".join(regain_parts)
    return html.use_tracker_html(
        f"use:{feature.name}",
        feature.number_of_uses(character),
        reset=reset,
        short_rest_regain=short_rest_regain,
        label=f"regain {regain_label}" if regain_label else "",
    )
