"""A monster's printable sheet: one HTML page a GM prints and marks by hand
during a fight, laid out like a character sheet. It has HP to fill in, boxes
for conditions and Exhaustion (and Death Saves for a monster that makes
them), ability tiles with saves, every skill, and each trait and action as a
card with boxes for its recharge or daily uses.

For the short stat-block table that wild shapes and companions show on a
character sheet, use CreatureStatBlocks.format_creature_stat_block instead."""

import html
import io
from dataclasses import dataclass
import re
from pathlib import Path

from Core.Definitions import Ability, Condition, Skill, enum_text
from Core.Rules import (
    LEGENDARY_ACTIONS_PER_ROUND,
    ability_modifier,
    bloodied_hit_points,
    cr_to_xp,
    initiative_score,
    monster_proficiency_bonus,
)
from Model.Creatures.Combatants import ExtendedCombatantData
from Model.Creatures.MonsterAbilities import MonsterAbility
from Model.Ledger.Skills import DEFAULT_SKILL_ABILITIES
from Presentation import Html
from Presentation.CharacterSheetWriters import slugify_name
from Presentation.CreatureStatBlocks import (
    damage_entries_text,
    initiative_modifier,
    monster_type_text,
    speed_text,
)
from Presentation.FeatureCards import FEATURE_CARD_CSS, description_to_html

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
class _AbilitySection:
    """One heading of the sheet's abilities ("Actions") with its cards, and
    what the stat block says before them, as HTML."""

    title: str
    abilities: list[MonsterAbility]
    intro_html: str = ""


def write_monster_sheet(monster: ExtendedCombatantData, folder: Path) -> Path:
    """Write the monster's sheet to `folder`/<its name>.html and return the
    path."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{slugify_name(monster.combatant_type)}.html"
    path.write_text(monster_sheet_html(monster), encoding="utf-8")
    return path


def monster_sheet_html(monster: ExtendedCombatantData) -> str:
    """The monster's whole sheet as one HTML page."""
    title = html.escape(monster.combatant_type)
    style = Html.render_style_block(
        Html.BASE_CHARACTER_SHEET_CSS, FEATURE_CARD_CSS, MONSTER_SHEET_CSS
    )
    body = "".join(
        [
            _title_html(monster),
            _overview_html(monster),
            _abilities_and_skills_html(monster),
            _spell_slots_html(monster),
            *(_section_html(section) for section in _ability_sections(monster)),
        ]
    )
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset='utf-8'>\n"
        f"<title>{title}</title>\n{style}\n</head>\n<body>\n{body}</body>\n</html>\n"
    )


# ── Title and overview ───────────────────────────────────────────────────────


def _title_html(monster: ExtendedCombatantData) -> str:
    parts = [
        f"<h1>{html.escape(monster.combatant_type)}</h1>\n",
        f"<p class='monster-subtitle'>{html.escape(monster_type_text(monster))}</p>\n",
    ]
    if monster.description:
        parts.append(
            f"<p class='monster-description'>{html.escape(monster.description)}</p>\n"
        )
    return "".join(parts)


def _overview_html(monster: ExtendedCombatantData) -> str:
    """The tiles checked every round (HP, AC, Initiative, Speed, CR), the
    trackers marked during the fight, then the rest of the stat block's
    header as compact chips."""
    return (
        "<h2>Overview</h2>\n<div class='overview-section'>\n"
        + _overview_tiles_html(monster)
        + _status_section_html(monster)
        + _details_html(monster)
        + "</div>\n"
    )


def _overview_tiles_html(monster: ExtendedCombatantData) -> str:
    initiative = initiative_modifier(monster)
    speed = (
        f"{monster.speed_ground_ft} ft" if monster.speed_ground_ft is not None else "–"
    )
    tiles = [
        Html.hp_tile_html("HP", str(monster.hp)),
        Html.stat_tile_html("AC", str(monster.ac), sub=html.escape(monster.ac_note)),
        Html.stat_tile_html(
            "Initiative", f"{initiative:+}", sub=f"Score {initiative_score(initiative)}"
        ),
        Html.stat_tile_html("Speed", speed),
        Html.stat_tile_html("CR", monster.cr, sub=f"XP {cr_to_xp(monster.cr):,}"),
        Html.stat_tile_html(
            "Prof. Bonus", f"{monster_proficiency_bonus(monster.cr):+}"
        ),
    ]
    return "<div class='overview-tiles'>\n" + "".join(tiles) + "</div>\n"


def _status_section_html(monster: ExtendedCombatantData) -> str:
    """Death Saves (only for a monster that makes them), Exhaustion (unless
    it's immune), Concentration (for a spellcaster) and lines for notes,
    then a box per condition it can get."""
    immune = [
        immunity
        for immunity in monster.condition_immunities or []
        if isinstance(immunity, Condition)
    ]
    trackers = []
    if monster.death_saves:
        trackers.append(Html.death_saves_tracker_html())
    if Condition.EXHAUSTION not in immune:
        trackers.append(Html.exhaustion_tracker_html())
    if _casts_spells(monster):
        trackers.append(
            Html.status_tracker_html(
                "Concentration",
                f"<span class='status-marks'>{Html.PEN_BOX}"
                "<span class='concentration-blank'></span></span>",
            )
        )
    trackers.append(
        Html.status_tracker_html(
            "Notes",
            "<span class='note-line'></span>" * _NOTE_LINES,
            "status-tracker-notes",
        )
    )
    return (
        "<div class='status-section'>\n<div class='status-trackers'>\n"
        + "".join(trackers)
        + "</div>\n"
        + Html.conditions_grid_html(immune)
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
        f"<span class='od-label'>{label}</span>{html.escape(value)}</span>\n"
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


def _spell_slots_html(monster: ExtendedCombatantData) -> str:
    if not monster.spell_slots:
        return ""
    slots = io.StringIO()
    Html.write_slot_table(monster.spell_slots, slots, "Regained on: Long Rest")
    return "<h2>Spell Slots</h2>\n" + slots.getvalue()


# ── Traits and actions ───────────────────────────────────────────────────────


def _all_abilities(monster: ExtendedCombatantData) -> list[MonsterAbility]:
    abilities: list[MonsterAbility] = []
    for section in _ability_sections(monster):
        abilities.extend(section.abilities)
    return abilities


def _ability_sections(monster: ExtendedCombatantData) -> list[_AbilitySection]:
    """The stat block's ability headings, in stat block order; a heading
    with nothing under it is left out."""
    sections = [
        _AbilitySection("Traits", monster.traits or []),
        _AbilitySection("Actions", monster.actions or []),
        _AbilitySection("Bonus Actions", monster.bonus_actions or []),
        _AbilitySection("Reactions", monster.reactions or []),
        _AbilitySection(
            "Legendary Actions",
            monster.legendary_actions or [],
            _legendary_actions_intro_html(),
        ),
        _AbilitySection("Lair Actions", monster.lair_actions or []),
        _AbilitySection("Mythic Actions", monster.mythic_actions or []),
    ]
    return [section for section in sections if section.abilities]


def _legendary_actions_intro_html() -> str:
    boxes = Html.render_slot_boxes(
        LEGENDARY_ACTIONS_PER_ROUND,
        current_formula="Regains all expended uses at the start of each of its turns.",
    )
    return (
        "<p class='section-intro'>Immediately after another creature's turn, it "
        "can expend a use to take one of these actions.</p>\n"
        "<div class='feature-stats'><span class='feature-stat-label'>Uses</span>"
        f"<div class='feature-stat-value'>{boxes}</div></div>\n"
    )


def _section_html(section: _AbilitySection) -> str:
    entries = "".join(_ability_html(ability) for ability in section.abilities)
    return f"<h2>{section.title}</h2>\n{section.intro_html}{entries}"


def _ability_html(ability: MonsterAbility) -> str:
    """The ability as a stat block writes it, its name running into its
    text, with boxes under it to mark a recharge or a daily use spent."""
    text = description_to_html(html.escape(ability.description, quote=False))
    return (
        "<div class='monster-ability'>\n"
        f"<span class='monster-ability-name'>{html.escape(ability.name)}.</span>\n"
        + _STAT_BLOCK_LABEL.sub(r"<em>\1:</em>", text)
        + _uses_html(ability)
        + "</div>\n"
    )


def _uses_html(ability: MonsterAbility) -> str:
    """A "Uses" panel for an ability with a recharge or uses per day; empty
    for one usable at will."""
    rows = []
    if ability.recharge is not None:
        rows.append(Html.render_slot_boxes(1, current_formula=_recharge_note(ability)))
    if ability.per_day is not None:
        rows.append(Html.render_slot_boxes(ability.per_day, regain_all_on="Long Rest"))
    return "".join(
        "<div class='feature-stats'><span class='feature-stat-label'>Uses</span>"
        f"<div class='feature-stat-value'>{row}</div></div>\n"
        for row in rows
    )


def _recharge_note(ability: MonsterAbility) -> str:
    """ "Roll a d6 at the start of each of its turns: back on a 5–6." """
    if ability.recharge == 6:
        rolls = "6"
    else:
        rolls = f"{ability.recharge}–6"
    return f"Roll a d6 at the start of each of its turns: back on a {rolls}."
