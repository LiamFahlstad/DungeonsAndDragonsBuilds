"""A monster's printable sheet: one HTML page a GM prints and marks by hand
during a fight, laid out like a character sheet. It has HP to fill in, boxes
for conditions and Exhaustion (and Death Saves for a monster that makes
them), ability tiles with saves, every skill, and each trait and action as a
card with boxes for its recharge or daily uses.

A group of identical monsters (three Goblin Warriors) shares one sheet: the
stat block once, and a roster row per creature for its HP, Temp HP and
trackers, with a numbered box per creature for each condition and use.

For the short stat-block table that wild shapes and companions show on a
character sheet, use CreatureStatBlocks.format_creature_stat_block instead."""

from html import escape
import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from character_content.spells.spell_factory import SpellFactory
from rules.abilities import Ability, Skill
from rules.conditions import Condition
from utils.wording import enum_text
from rules.numbers import (
    LEGENDARY_ACTIONS_PER_ROUND,
    MAX_EXHAUSTION_LEVEL,
    ability_modifier,
    bloodied_hit_points,
    cr_to_xp,
    initiative_score,
    monster_proficiency_bonus,
)
from engine.creatures.combatants import ExtendedCombatantData
from engine.creatures.monster_abilities import MonsterAbility, SpeciesTrait
from engine.ledger.skills import DEFAULT_SKILL_ABILITIES
from presentation import html
from presentation.character_sheet_writers import slugify_name
from presentation.creature_stat_blocks import (
    damage_entries_text,
    initiative_modifier,
    monster_type_text,
    speed_text,
)
from presentation.feature_cards import FEATURE_CARD_CSS, description_to_html
from presentation.spell_cards import SPELL_CARD_CSS, write_spell_to_file

MONSTER_SHEET_CSS = """/* ── Monster sheets ──────────────────────────────────────────────── */
        .monster-subtitle {
            margin: -0.7rem 0 0.6rem 0;
            font-style: italic;
            color: var(--muted-color);
        }

        .monster-description {
            font-style: italic;
            color: #3a2c1c;
        }

        /* A condition the monster is immune to: no box, struck through. */
        .status-chip-immune {
            color: #a89a80;
            text-decoration: line-through;
        }

        .status-chip-immune em {
            text-decoration: none;
            font-size: 0.7rem;
        }

        .concentration-blank {
            display: inline-block;
            width: 9rem;
            border-bottom: 1px solid #555;
            margin-left: 0.4rem;
        }

        .section-intro {
            font-size: 0.85rem;
            margin: 0.2rem 0 0.4rem 0;
        }

        /* A trait or action as a stat block writes it: its name in bold,
           running into its text, one thin rule between entries. */
        .monster-ability {
            max-width: none;
            margin: 0;
            padding: 0.25rem 0.3rem;
            border-bottom: 1px solid #e3d6bd;
            font-size: 0.9rem;
            break-inside: avoid;
        }

        .monster-ability-name {
            float: left;
            margin-right: 0.35em;
            font-weight: 700;
            color: #4a3020;
        }

        .monster-ability p {
            margin: 0.1em 0;
        }

        /* "(Dwarf Trait)" after a species trait's name. */
        .monster-ability-origin {
            font-weight: 400;
            font-style: italic;
        }

        .monster-ability .feature-stats {
            clear: both;
            margin: 0.3rem 0 0.15rem 0;
            padding: 0.25rem 0.6rem;
        }

        /* Room to write beside Exhaustion, on the row it leaves empty. */
        .status-section .status-tracker-notes {
            flex: 3 1 14rem;
        }

        .note-line {
            display: block;
            height: 1.25rem;
            border-bottom: 1px solid #c9b48e;
        }

        /* A group's roster: a row per creature, tall enough to write in. */
        table.monster-roster {
            width: 100%;
            border-collapse: collapse;
            margin: 0 0 0.5rem 0;
            font-size: 0.85rem;
        }

        table.monster-roster th {
            font-size: 0.62rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #6a5636;
            text-align: left;
            padding: 2px 6px;
            border-bottom: 2px solid #b89060;
        }

        table.monster-roster td {
            padding: 6px 6px;
            border-bottom: 1px solid #d8c8a8;
            vertical-align: middle;
            white-space: nowrap;
        }

        table.monster-roster td.roster-notes {
            width: 100%;
        }

        table.monster-roster .status-marks {
            flex-wrap: nowrap;
        }

        .roster-name {
            font-weight: 700;
            color: #4a3020;
        }

        .roster-blank {
            display: inline-block;
            width: 2.4rem;
            border-bottom: 1px solid #999;
            margin-right: 0.2rem;
        }

        .roster-max {
            font-weight: 700;
        }

        .roster-mark-label {
            font-size: 0.7rem;
            color: var(--muted-color);
            margin: 0 0.2rem;
        }

        /* Wider cells: a condition's label beside a box per creature. */
        .conditions-grid.conditions-grid-group {
            grid-template-columns: repeat(auto-fill, minmax(10.5rem, 1fr));
        }

        /* A use box row per creature, each led by the creature's number. */
        .group-uses {
            display: flex;
            flex-wrap: wrap;
            gap: 0.3rem 1.1rem;
            max-width: none;
            margin: 0;
            padding: 0;
        }

        .group-uses-creature {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
        }

        .group-uses-number {
            font-size: 0.75rem;
            font-weight: 700;
            color: #6a5636;
        }

        .group-uses .slot-box-group {
            margin: 0;
            padding: 0;
        }

        @media print {
            .monster-subtitle {
                margin-top: -0.2rem;
            }
        }

"""

# Ruled lines in the Notes tracker beside Exhaustion.
_NOTE_LINES = 2

# The labels inside an ability's text that 2024 stat blocks set in italics
# ("Hit: 13 (2d8 + 4) Piercing damage").
_STAT_BLOCK_LABEL = re.compile(
    r"\b(Hit or Miss|Hit|Miss|Failure or Success|First Failure|Second Failure"
    r"|Failure|Success|Trigger|Response):"
)


@dataclass(frozen=True)
class SheetCreatures:
    """The creatures one sheet tracks: `count` of one stat block, called
    `name` (numbered 1..count when there are several), or by the stat
    block's name when `name` is None. More than one makes a group sheet."""

    monster: ExtendedCombatantData
    count: int = 1
    name: Optional[str] = None

    def __post_init__(self) -> None:
        if self.count < 1:
            raise ValueError(f"A sheet tracks at least one creature, not {self.count}")

    @property
    def base_name(self) -> str:
        return self.name or self.monster.combatant_type

    @property
    def is_group(self) -> bool:
        return self.count > 1

    @property
    def names(self) -> list[str]:
        """Each creature's name: "Goblin Warrior 1", "Goblin Warrior 2", ...
        as the combat simulator numbers an encounter's monsters."""
        if not self.is_group:
            return [self.base_name]
        return [f"{self.base_name} {number}" for number in range(1, self.count + 1)]

    @property
    def title(self) -> str:
        """ "Goblin Warrior ×3", or one monster's name."""
        if not self.is_group:
            return self.base_name
        return f"{self.base_name} ×{self.count}"

    @property
    def file_name(self) -> str:
        """ "goblin_warrior_x3.html", or "goblin_warrior.html" for one."""
        stem = slugify_name(self.base_name)
        if self.is_group:
            stem = f"{stem}_x{self.count}"
        return f"{stem}.html"


@dataclass(frozen=True)
class _AbilitySection:
    """One heading of the sheet's abilities ("Actions") with its cards, and
    what the stat block says before them, as HTML."""

    title: str
    abilities: list[MonsterAbility]
    intro_html: str = ""


def write_monster_sheet(creatures: SheetCreatures, folder: Path) -> Path:
    """Write the creatures' sheet to `folder`/creatures.file_name and return
    the path."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / creatures.file_name
    path.write_text(monster_sheet_html(creatures), encoding="utf-8")
    return path


def monster_sheet_html(creatures: SheetCreatures) -> str:
    """The creatures' whole sheet as one HTML page."""
    monster = creatures.monster
    style = html.render_style_block(
        html.BASE_CHARACTER_SHEET_CSS,
        FEATURE_CARD_CSS,
        SPELL_CARD_CSS,
        MONSTER_SHEET_CSS,
    )
    body = "".join(
        [
            _title_html(creatures),
            _overview_html(creatures),
            _abilities_and_skills_html(monster),
            _spell_slots_html(creatures),
            *(
                _section_html(section, creatures.count)
                for section in _ability_sections(monster, creatures.count)
            ),
            _spells_html(monster),
        ]
    )
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset='utf-8'>\n"
        f"<title>{escape(creatures.title)}</title>\n{style}\n</head>\n"
        f"<body>\n{body}</body>\n</html>\n"
    )


# ── Title and overview ───────────────────────────────────────────────────────


def _title_html(creatures: SheetCreatures) -> str:
    monster = creatures.monster
    subtitle = monster_type_text(monster)
    if creatures.base_name != monster.combatant_type:
        subtitle = f"{monster.combatant_type}: {subtitle}"
    parts = [
        f"<h1>{escape(creatures.title)}</h1>\n",
        f"<p class='monster-subtitle'>{escape(subtitle)}</p>\n",
    ]
    if monster.description:
        parts.append(
            f"<p class='monster-description'>{escape(monster.description)}</p>\n"
        )
    return "".join(parts)


def _overview_html(creatures: SheetCreatures) -> str:
    """The tiles checked every round (HP, AC, Initiative, Speed, CR), the
    trackers marked during the fight (a roster row per creature for a
    group), then the rest of the stat block's header as compact chips."""
    if creatures.is_group:
        trackers = _roster_html(creatures) + _group_status_html(creatures)
    else:
        trackers = _status_section_html(creatures.monster)
    return (
        "<h2>Overview</h2>\n<div class='overview-section'>\n"
        + _overview_tiles_html(creatures)
        + trackers
        + _details_html(creatures.monster)
        + "</div>\n"
    )


def _overview_tiles_html(creatures: SheetCreatures) -> str:
    """HP (on a group's roster instead), AC, Initiative, Speed, CR with its
    XP (each, for a group) and Proficiency Bonus."""
    monster = creatures.monster
    initiative = initiative_modifier(monster)
    speed = (
        f"{monster.speed_ground_ft} ft" if monster.speed_ground_ft is not None else "–"
    )
    xp = f"XP {cr_to_xp(monster.cr):,}"
    tiles = []
    if creatures.is_group:
        xp = f"{xp} each"
    else:
        tiles.append(html.hp_tile_html("HP", str(monster.hp)))
    tiles += [
        html.stat_tile_html("AC", str(monster.ac), sub=escape(monster.ac_note)),
        html.stat_tile_html(
            "Initiative", f"{initiative:+}", sub=f"Score {initiative_score(initiative)}"
        ),
        html.stat_tile_html("Speed", speed),
        html.stat_tile_html("CR", monster.cr, sub=xp),
        html.stat_tile_html(
            "Prof. Bonus", f"{monster_proficiency_bonus(monster.cr):+}"
        ),
    ]
    return "<div class='overview-tiles'>\n" + "".join(tiles) + "</div>\n"


def _condition_immunities(monster: ExtendedCombatantData) -> list[Condition]:
    """The conditions it's immune to, leaving out a qualified immunity the
    enum can't express ("Charmed (with Mind Blank)"), which is only shown."""
    return [
        immunity
        for immunity in monster.condition_immunities or []
        if isinstance(immunity, Condition)
    ]


def _concentration_html() -> str:
    return (
        f"<span class='status-marks'>{html.PEN_BOX}"
        "<span class='concentration-blank'></span></span>"
    )


def _status_section_html(monster: ExtendedCombatantData) -> str:
    """Death Saves (only for a monster that makes them), Exhaustion (unless
    it's immune), Concentration (for a spellcaster) and lines for notes,
    then a box per condition it can get."""
    immune = _condition_immunities(monster)
    trackers = []
    if monster.death_saves:
        trackers.append(html.death_saves_tracker_html())
    if Condition.EXHAUSTION not in immune:
        trackers.append(html.exhaustion_tracker_html())
    if _casts_spells(monster):
        trackers.append(
            html.status_tracker_html("Concentration", _concentration_html())
        )
    trackers.append(
        html.status_tracker_html(
            "Notes",
            "<span class='note-line'></span>" * _NOTE_LINES,
            "status-tracker-notes",
        )
    )
    return (
        "<div class='status-section'>\n<div class='status-trackers'>\n"
        + "".join(trackers)
        + "</div>\n"
        + html.conditions_grid_html(immune)
        + "</div>\n"
    )


def _roster_html(creatures: SheetCreatures) -> str:
    """A row per creature of a group: its name, HP and Temp HP to fill in,
    the trackers its stat block calls for, and room for notes."""
    monster = creatures.monster
    columns: list[tuple[str, str]] = [
        (
            "HP",
            f"<span class='roster-blank'></span>/ <span class='roster-max'>{monster.hp}</span>",
        ),
        ("Temp", "<span class='roster-blank'></span>"),
    ]
    if Condition.EXHAUSTION not in _condition_immunities(monster):
        columns.append(
            (
                "Exhaustion",
                "<span class='status-marks'>"
                f"{html.numbered_pen_boxes_html(MAX_EXHAUSTION_LEVEL)}</span>",
            )
        )
    if monster.death_saves:
        circles = html.PEN_CIRCLE * 3
        columns.append(
            (
                "Death Saves",
                f"<span class='roster-mark-label'>S</span>{circles}"
                f"<span class='roster-mark-label'>F</span>{circles}",
            )
        )
    if _casts_spells(monster):
        columns.append(("Concentration", _concentration_html()))
    header = "".join(f"<th>{label}</th>" for label, _ in columns)
    cells = "".join(f"<td>{cell}</td>" for _, cell in columns)
    rows = "".join(
        f"<tr><td class='roster-name'>{escape(name)}</td>{cells}"
        "<td class='roster-notes'></td></tr>\n"
        for name in creatures.names
    )
    return (
        "<table class='monster-roster'>\n"
        f"<tr><th>Creature</th>{header}<th>Notes</th></tr>\n{rows}</table>\n"
    )


def _group_status_html(creatures: SheetCreatures) -> str:
    """A numbered box per creature for each condition it can get."""
    immune = _condition_immunities(creatures.monster)
    return (
        "<div class='status-section'>\n"
        + html.conditions_grid_html(immune, creatures=creatures.count)
        + "</div>\n"
    )


def _casts_spells(monster: ExtendedCombatantData) -> bool:
    """Whether the stat block gives a spell save DC or attack bonus, or any
    of its abilities casts a spell."""
    if monster.spell_save_dc is not None or monster.spell_attack_bonus is not None:
        return True
    return any(ability.casts for ability in _all_abilities(monster))


def _details_html(monster: ExtendedCombatantData) -> str:
    chips = "".join(
        "<span class='overview-detail'>"
        f"<span class='od-label'>{label}</span>{escape(value)}</span>\n"
        for label, value in _details(monster)
        if value
    )
    return f"<div class='overview-details'>\n{chips}</div>\n"


def _details(monster: ExtendedCombatantData) -> list[tuple[str, str]]:
    """(label, text) for each chip under the tiles; an empty text is left out."""
    hit_points = f"{monster.hp} ({monster.hp_formula})" if monster.hp_formula else ""
    has_other_speeds = bool(
        monster.speed_climb_ft or monster.speed_fly_ft or monster.speed_special_rules
    )
    condition_immunities = ", ".join(
        enum_text(immunity) for immunity in monster.condition_immunities or []
    )
    spell_attack = (
        f"{monster.spell_attack_bonus:+}"
        if monster.spell_attack_bonus is not None
        else ""
    )
    spell_save_dc = (
        str(monster.spell_save_dc) if monster.spell_save_dc is not None else ""
    )
    return [
        ("Hit Points", hit_points),
        ("Bloodied", f"{bloodied_hit_points(monster.hp)} HP or fewer"),
        ("Speed", speed_text(monster) if has_other_speeds else ""),
        ("Senses", monster.senses),
        ("Languages", monster.languages),
        ("Vulnerabilities", damage_entries_text(monster.damage_vulnerabilities or [])),
        ("Resistances", damage_entries_text(monster.damage_resistances or [])),
        ("Immunities", damage_entries_text(monster.damage_immunities or [])),
        ("Condition Immunities", condition_immunities),
        ("Spell Save DC", spell_save_dc),
        ("Spell Attack", spell_attack),
    ]


# ── Abilities and skills ─────────────────────────────────────────────────────


def _abilities_and_skills_html(monster: ExtendedCombatantData) -> str:
    return (
        "<h2>Abilities and Skills</h2>\n<div class='section-row'>\n"
        "<div class='section-col section-col-abilities'>\n"
        + _ability_tiles_html(monster)
        + "</div>\n<div class='section-col section-col-skills'>\n"
        + _skills_html(monster)
        + "</div>\n</div>\n"
    )


def _ability_modifier(monster: ExtendedCombatantData, ability: Ability) -> int:
    scores = monster.ability_scores or {}
    return ability_modifier(scores[ability.short_name])


def _ability_tiles_html(monster: ExtendedCombatantData) -> str:
    """A tile per ability: the modifier large, the score under it and the
    save at the foot, highlighted where the stat block lists the save."""
    scores = monster.ability_scores or {}
    saves = monster.saving_throws or {}
    tiles = []
    for ability in Ability:
        modifier = _ability_modifier(monster, ability)
        proficient = ability.short_name in saves
        save = saves[ability.short_name] if proficient else modifier
        tile_class = "ability-tile st-proficient" if proficient else "ability-tile"
        tiles.append(
            f"<div class='{tile_class}'>\n"
            f"<span class='ability-tile-name'>{ability.short_name}</span>\n"
            f"<span class='ability-tile-mod'>{modifier:+}</span>\n"
            f"<span class='ability-tile-score'>{scores[ability.short_name]}</span>\n"
            f"<span class='ability-tile-extra'>Save {save:+}</span>\n"
            "</div>\n"
        )
    return "<div class='ability-tiles'>\n" + "".join(tiles) + "</div>\n"


def _skills_html(monster: ExtendedCombatantData) -> str:
    """Every skill, so any check can be rolled: the stat block's bonus for
    the skills it lists (highlighted), the ability modifier for the rest."""
    listed = monster.skills or {}
    entries = []
    for skill in Skill.list_sorted():
        ability = DEFAULT_SKILL_ABILITIES[skill]
        if skill in listed:
            bonus = listed[skill]
            entry_class = "skill-entry st-proficient"
        else:
            bonus = _ability_modifier(monster, ability)
            entry_class = "skill-entry"
        entries.append(
            f"<div class='{entry_class}'>\n<div class='skill-entry-top'>\n"
            f"<span class='skill-name'>{skill.value}"
            f"<span class='skill-ability-tag'>{ability.short_name}</span></span>\n"
            f"<span class='skill-mod'>{bonus:+}</span>\n"
            "</div>\n</div>\n"
        )
    return "<div class='skills-columns'>\n" + "".join(entries) + "</div>\n"


def _spell_slots_html(creatures: SheetCreatures) -> str:
    """The slot boxes, a set per creature for a group."""
    slots = creatures.monster.spell_slots
    if not slots:
        return ""
    parts = ["<h2>Spell Slots</h2>\n"]
    for name in creatures.names:
        if creatures.is_group:
            parts.append(f"<p class='roster-name'>{escape(name)}</p>\n")
        table = io.StringIO()
        html.write_slot_table(slots, table, "Regained on: Long Rest")
        parts.append(table.getvalue())
    return "".join(parts)


# ── Traits and actions ───────────────────────────────────────────────────────


def _all_abilities(monster: ExtendedCombatantData) -> list[MonsterAbility]:
    abilities: list[MonsterAbility] = []
    for section in _ability_sections(monster, count=1):
        abilities.extend(section.abilities)
    return abilities


def _ability_sections(
    monster: ExtendedCombatantData, count: int
) -> list[_AbilitySection]:
    """The stat block's ability headings, in stat block order; a heading
    with nothing under it is left out. `count` is how many creatures the
    sheet tracks, for the legendary action boxes."""
    sections = [
        _AbilitySection("Traits", monster.traits or []),
        _AbilitySection("Actions", monster.actions or []),
        _AbilitySection("Bonus Actions", monster.bonus_actions or []),
        _AbilitySection("Reactions", monster.reactions or []),
        _AbilitySection(
            "Legendary Actions",
            monster.legendary_actions or [],
            _legendary_actions_intro_html(count),
        ),
        _AbilitySection("Lair Actions", monster.lair_actions or []),
        _AbilitySection("Mythic Actions", monster.mythic_actions or []),
    ]
    return [section for section in sections if section.abilities]


def _legendary_actions_intro_html(count: int) -> str:
    return (
        "<p class='section-intro'>Immediately after another creature's turn, it "
        "can expend a use to take one of these actions.</p>\n"
        + _uses_panel_html(
            LEGENDARY_ACTIONS_PER_ROUND,
            count,
            "Regains all expended uses at the start of each of its turns.",
        )
    )


def _spells_html(monster: ExtendedCombatantData) -> str:
    """A "Spells" heading with a card for each spell the stat block's
    abilities cast, so the GM has the spells' rules at hand; empty for a
    monster that casts none."""
    names = _cast_spell_names(monster)
    if not names:
        return ""
    cards = io.StringIO()
    for name in names:
        write_spell_to_file(SpellFactory.create(name), cards)
    return f"<h2>Spells</h2>\n{cards.getvalue()}"


def _cast_spell_names(monster: ExtendedCombatantData) -> list[str]:
    """The names of the spells the stat block's abilities cast, each once,
    in stat block order."""
    names: list[str] = []
    for ability in _all_abilities(monster):
        for cast in ability.casts:
            if cast.spell not in names:
                names.append(cast.spell)
    return names


def _section_html(section: _AbilitySection, count: int) -> str:
    entries = "".join(_ability_html(ability, count) for ability in section.abilities)
    return f"<h2>{section.title}</h2>\n{section.intro_html}{entries}"


def _ability_html(ability: MonsterAbility, count: int) -> str:
    """The ability as a stat block writes it, its name running into its
    text, with boxes under it to mark a recharge or a daily use spent (a
    set per creature when the sheet tracks `count` of them)."""
    text = description_to_html(escape(ability.description, quote=False))
    return (
        "<div class='monster-ability'>\n"
        f"<span class='monster-ability-name'>{_ability_name_html(ability)}.</span>\n"
        + _STAT_BLOCK_LABEL.sub(r"<em>\1:</em>", text)
        + _uses_html(ability, count)
        + "</div>\n"
    )


def _ability_name_html(ability: MonsterAbility) -> str:
    """Its name, and for a species trait its label: "Darkvision (Dwarf
    Trait)"."""
    name = escape(ability.name)
    if not isinstance(ability, SpeciesTrait):
        return name
    label = escape(ability.label)
    return f"{name} <span class='monster-ability-origin'>({label})</span>"


def _uses_html(ability: MonsterAbility, count: int) -> str:
    """A "Uses" panel for an ability with a recharge or uses per day; empty
    for one usable at will."""
    panels = []
    if ability.recharge is not None:
        panels.append(_uses_panel_html(1, count, _recharge_note(ability)))
    if ability.per_day is not None:
        panels.append(
            _uses_panel_html(ability.per_day, count, "Regain all on a Long Rest.")
        )
    return "".join(panels)


def _uses_panel_html(boxes: int, count: int, note: str) -> str:
    """A "Uses" panel: `boxes` boxes for each of `count` creatures, each set
    led by the creature's number when there are several, then `note`."""
    if count == 1:
        marks = html.render_slot_boxes(boxes, current_formula=note)
    else:
        sets = "".join(
            "<span class='group-uses-creature'>"
            f"<span class='group-uses-number'>{number}</span>"
            f"{html.render_slot_boxes(boxes)}</span>"
            for number in range(1, count + 1)
        )
        marks = (
            f"<div class='group-uses'>{sets}</div>\n"
            f"<span class='slot-reset-label'>{note}</span>"
        )
    return (
        "<div class='feature-stats'><span class='feature-stat-label'>Uses</span>"
        f"<div class='feature-stat-value'>{marks}</div></div>\n"
    )


def _recharge_note(ability: MonsterAbility) -> str:
    """ "Roll a d6 at the start of each of its turns: back on a 5–6." """
    if ability.recharge == 6:
        rolls = "6"
    else:
        rolls = f"{ability.recharge}–6"
    return f"Roll a d6 at the start of each of its turns: back on a {rolls}."
