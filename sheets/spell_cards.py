from typing import Collection, Optional, TextIO

from sheets import html
from engine.features.feature_labels import LEVEL_LABEL
from engine.features.feature_tags import UsageTag
from sheets.feature_cards import improved_description_to_html

from engine.spells.spell import Spell
from rules.classes import CharacterClass
from engine.character.character import Character
from engine.character.character_sources import SpellSource
from engine.records.grant_stamp import GrantKind
from engine.character.known_spells import SpellGrant


def spell_source_label(grant: SpellGrant, character: Character) -> str:
    """Where the character got a spell, for its card: "Chosen at Wizard
    Level 1", "Granted by Light Domain Cleric Level 3", "Granted by Rock
    Gnome", or a grant's own label ("Circle of the Moon Spells table (Circle
    of the Moon Druid Level 3)")."""
    where = _grant_origin(grant, character)
    if grant.source == SpellSource.CHOSEN:
        preposition = "at" if grant.kind.is_class_level else "via"
        return f"Chosen {preposition} {where}"
    if grant.source:
        return f"{grant.source} ({where})"
    return f"Granted by {where}"


def _grant_origin(grant: SpellGrant, character: Character) -> str:
    if not grant.kind.is_class_level:
        return grant.granted_by
    if grant.kind is GrantKind.SUBCLASS:
        subclass = _subclass_label(character, grant.granted_by)
        if subclass:
            return f"{subclass} Level {grant.grant_level}"
    return f"{grant.granted_by} Level {grant.grant_level}"


def _subclass_label(character: Character, class_name: str) -> Optional[str]:
    """ "Light Domain Cleric": read from the character's subclass feature
    labels, so spell cards name the subclass the way its feature cards do.
    Falls back to the subclass's short name ("Light Cleric")."""
    for feature in character.features:
        stamp = character.stamp_of(feature)
        if stamp.kind is not GrantKind.SUBCLASS or stamp.granted_by != class_name:
            continue
        match = LEVEL_LABEL.match(feature.origin or "")
        if (
            match
            and match.group(1).endswith(class_name)
            and match.group(1) != class_name
        ):
            return match.group(1)
    try:
        character_class = CharacterClass(class_name)
    except ValueError:
        return None
    subclass = character.class_levels.active_subclasses.get(character_class)
    return f"{subclass} {class_name}" if subclass else None


# The usage tags' chip labels, in the order cards show them (whatever order the
# spell lists its tags in, so cards read the same across spells).
USAGE_TAG_LABELS: dict[UsageTag, str] = {
    "damage": "Damage",
    "heal": "Heal",
    "buff": "Buff",
    "control": "Control",
    "utility": "Utility",
    "summon": "Summon",
}


def usage_tags_in_order(tags: Collection[str] | None) -> list[UsageTag]:
    """A spell's or feature's usage tags (None: none), in USAGE_TAG_LABELS
    order."""
    return [tag for tag in USAGE_TAG_LABELS if tag in (tags or ())]


SPELL_CARD_CSS = """/* ── Spell entries ────────────────────────────────────────────────── */
        .spells {
            max-width: 100%;
        }

        /* Level section header */
        h3.spell-level-header {
            font-size: 0.9rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #4a5568;
            margin: 0.8rem 0 0.3rem 0;
            padding: 0;
            border-bottom: 1px solid #c8ccd8;
        }

        /* Each spell, stacked without an outer box */
        .spell-entry {
            font-size: 0.85rem;
            padding: 0.4rem 0;
            max-width: none;
            break-inside: avoid;
            -webkit-column-break-inside: avoid;
        }

        /* Separator line between consecutive spells */
        .spell-entry + .spell-entry {
            border-top: 2px solid #6888a8;
        }

        /* Spell name */
        .spell-name {
            display: block;
            color: #3a5a7a;
            font-size: 1rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            margin: 0 0 0.2rem 0;
        }

        /* Quick-stats — a single flowing line, wrapping naturally if narrow */
        .spell-quickstats {
            font-size: 0.82rem;
            margin: 0 0 0.2rem 0;
        }

        /* Inline label within quick-stats */
        .slabel {
            font-weight: 600;
            color: var(--muted-color);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-right: 2px;
        }

        /* Bullet separator between quick-stat items */
        .ssep {
            color: #aaa;
            margin: 0 5px;
        }

        /* Classes list (only rendered when show_classes=True) */
        .spell-classes {
            font-size: 0.78rem;
            margin: 0 0 0.2rem 0;
        }

        .sclass-chip {
            display: inline-block;
            border: 1px solid #a8c0d8;
            color: #3a5a7a;
            border-radius: 3px;
            padding: 1px 6px;
            margin: 1px 3px 1px 0;
            font-size: 0.78rem;
        }

        /* Description */
        .spell-desc,
        .spell-higher {
            font-size: 0.8rem;
            color: #333;
            margin: 0.2rem 0 0 0;
        }

        /* Higher-level note / ruling get a subtle accent */
        .spell-higher {
            font-style: italic;
            color: #3a5a7a;
        }

        /* Concentration chip — gold */
        .stag {
            display: inline-block;
            border-radius: 3px;
            padding: 1px 6px;
            font-size: 0.72rem;
            font-weight: 600;
            margin-left: 5px;
            vertical-align: middle;
            white-space: nowrap;
        }

        .stag-concentration {
            border: 1px solid #c8a227;
            color: #7a5c00;
        }

        /* Ritual chip — teal */
        .stag-ritual {
            border: 1px solid #2a9d8f;
            color: #1a5f58;
        }

        /* Usage-role chips — what the spell's effect does (Damage/Heal/Buff/Control).
           Colors match the equivalent Feature usage tags for a consistent visual
           language between spell cards and feature cards. */
        .stag-usage-damage {
            border: 1px solid #c23b3b;
            color: #a52a2a;
        }

        .stag-usage-heal {
            border: 1px solid #2a9d5f;
            color: #1a7a45;
        }

        .stag-usage-buff {
            border: 1px solid #4a6fd4;
            color: #34519e;
        }

        .stag-usage-control {
            border: 1px solid #b8447a;
            color: #96335f;
        }

        .stag-usage-utility {
            border: 1px solid #6b7280;
            color: #4b5563;
        }

        .stag-usage-summon {
            border: 1px solid #8b5cf6;
            color: #6d28d9;
        }

        """


def write_spell_to_file(
    spell: Spell,
    file: TextIO,
    show_classes: bool = False,
    source_text: bool = False,
    show_usage_tags: bool = True,
):  # writes HTML
    """source_text shows the spell's source text instead of its improved
    description (run_character_creator.py --source-text). show_usage_tags
    adds the Damage/Heal/Buff/... role chips; Concentration and Ritual
    always show, since they're rules rather than labels."""
    # ── Detect special tags ──────────────────────────────────────────────
    is_concentration = spell.is_concentration
    is_ritual = spell.is_ritual

    # ── Process description ──────────────────────────────────────────────
    description = spell.description.strip()
    improved = None if source_text else spell.improved_description

    # Split off the higher-level note, if present
    higher_level_marker = "Using a Higher-Level Spell Slot."
    higher_level_html = ""
    if improved is not None:
        # The improved description holds the upcasting rules as an Option
        # of its own.
        main_desc = improved_description_to_html(improved)
    elif higher_level_marker in description:
        main_desc, higher_rest = description.split(higher_level_marker, 1)
        main_desc = main_desc.strip()
        main_desc = html.bolden_text_html(main_desc).replace("\n", "<br>")
        higher_rest = higher_rest.strip()
        higher_rest = html.bolden_text_html(higher_rest).replace("\n", "<br>")
        higher_level_html = f"<strong>{higher_level_marker}</strong> {higher_rest}"
    else:
        main_desc = description
        main_desc = html.bolden_text_html(main_desc).replace("\n", "<br>")

    # ── Level label ──────────────────────────────────────────────────────
    level_label = "Cantrip" if spell.level == 0 else f"Level {spell.level}"

    # ── Build tag chips ──────────────────────────────────────────────────
    tags_html = ""
    if is_concentration:
        tags_html += "<span class='stag stag-concentration'>Concentration</span> "
        # Checkbox to tick while concentrating on this spell
        concentration_id = f"spell_{spell.name.lower().replace(' ', '_').replace('-', '_').replace(chr(39), '')}_concentration_check"
        tags_html += f"<span class='spell-concentration-checkbox'><input type='checkbox' id='{concentration_id}' name='{concentration_id}'/><label for='{concentration_id}' style='font-size: 0.75rem; margin: 0;'>Concentrating</label></span> "
    if is_ritual:
        tags_html += "<span class='stag stag-ritual'>Ritual</span> "
    for usage_tag in usage_tags_in_order(spell.usage_tags) if show_usage_tags else ():
        tags_html += f"<span class='stag stag-usage-{usage_tag}'>{USAGE_TAG_LABELS[usage_tag]}</span> "

    # ── Quick-stats ─────────────────────────────────────────────────────
    # Level, school, casting time, range, duration, and components all flow
    # on one line rather than being split into separate halves.
    school_color = spell.get_school_color(spell.school)
    duration_display = spell.duration
    if is_concentration:
        # Strip the "Concentration, " prefix for display; the tag already shows it
        duration_display = (
            spell.duration[len("Concentration, ") :]
            if spell.duration.lower().startswith("concentration, ")
            else spell.duration
        )
    quickstats_html = (
        f"<span class='slabel'>{level_label}</span>"
        f"<span class='ssep'>·</span>"
        f"<span class='slabel'>School</span> <span style='color: {school_color}; print-color-adjust: exact; -webkit-print-color-adjust: exact;'>{spell.school}</span>"
        f"<span class='ssep'>·</span>"
        f"<span class='slabel'>Cast</span> {spell.casting_time}"
        f"<span class='ssep'>·</span>"
        f"<span class='slabel'>Range</span> {spell.range}"
        f"<span class='ssep'>·</span>"
        f"<span class='slabel'>Duration</span> {duration_display}"
        f"<span class='ssep'>·</span>"
        f"<span class='slabel'>Components</span> {spell.components}"
    )

    # ── Classes row (optional) ─────────────────────────────────────────────
    classes_html = ""
    if show_classes and spell.classes:
        class_chips = " ".join(
            f"<span class='sclass-chip'>{cls}</span>" for cls in spell.classes
        )
        classes_html = f"<span class='slabel'>Classes</span> {class_chips}"

    # ── Write entry ──────────────────────────────────────────────────────
    file.write("<div class='spell-entry'>\n")

    # Name
    file.write(
        f"<span class='spell-name'>{spell.name}"
        f"{(' ' + tags_html.strip()) if tags_html else ''}"
        f"</span>\n"
    )

    # Quick-stats
    file.write(f"<div class='spell-quickstats'>{quickstats_html}</div>\n")

    # Classes (if requested)
    if classes_html:
        file.write(f"<div class='spell-classes'>{classes_html}</div>\n")

    # Description
    file.write(f"<div class='spell-desc'>{main_desc}</div>\n")

    # Higher-level note (if present)
    if higher_level_html:
        file.write(f"<div class='spell-higher'>{higher_level_html}</div>\n")

    # Additional ruling (if present) - e.g. a Channel Divinity option
    # that lets this specific character cast the spell without a slot.
    if spell.additional_ruling:
        ruling_html = html.bolden_text_html(spell.additional_ruling.strip()).replace(
            "\n", "<br>"
        )
        file.write(
            f"<div class='spell-higher'><strong>Ruling.</strong> {ruling_html}</div>\n"
        )

    # Where the character got this spell (optional, subtle).
    if spell.grant_source:
        file.write(
            f"<div class='spell-classes'><span class='slabel'>Source</span> {spell.grant_source}</div>\n"
        )

    file.write("</div>\n")
