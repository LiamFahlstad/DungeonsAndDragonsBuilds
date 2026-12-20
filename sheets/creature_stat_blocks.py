from typing import Optional

WILDSHAPE_CARD_CSS = """/* ── Wild Shape form cards ────────────────────────────────────────── */
        table.wildshape-card {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.85rem;
            border: 2px solid #8fae6e;
            border-radius: 4px;
            margin: 0.4rem 0 8px 0;
            table-layout: auto;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
        }

        table.wildshape-card td,
        table.wildshape-card th {
            border: 1px solid var(--border-color);
            padding: 3px 7px;
            vertical-align: top;
        }

        .wsf-name {
            color: #4a6b32;
            font-size: 1rem;
            font-weight: 700;
            text-align: left;
            letter-spacing: 0.02em;
            padding: 4px 7px;
            border-bottom: 2px solid #6f9a4a;
        }

        .wsf-name .wsf-subtitle {
            font-size: 0.78rem;
            font-weight: 400;
            font-style: italic;
            color: var(--muted-color);
            margin-left: 0.5em;
        }

        .wsf-label-col {
            font-weight: 600;
            white-space: nowrap;
            width: 1%;
            color: var(--muted-color);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .wsf-value-col {
            padding: 3px 7px;
        }

        /* Section divider row, e.g. "Actions", "Traits" */
        tr.wsf-section th {
            color: #4a6b32;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            text-align: left;
            padding: 2px 7px;
            border-bottom: 2px solid #6f9a4a;
        }

        .wsf-entry-name {
            font-weight: 600;
            white-space: nowrap;
            width: 1%;
            color: #444;
        }

        .wsf-entry-desc {
            color: #333;
        }

        /* Notes about stats retained from the player rather than the Beast */
        .wsf-retained {
            font-style: italic;
            color: var(--muted-color);
        }

        """
from engine.features.feature import Feature
from engine.features.feature_text import StatBlock
from engine.creatures.combatants import DamageTypeEntry, ExtendedCombatantData
from engine.character.view import CharacterView
from rules.abilities import Ability
from utils.wording import enum_text
from rules.numbers import ability_modifier, initiative_score

_MENTAL_ABILITIES = (
    Ability.INTELLIGENCE.short_name,
    Ability.WISDOM.short_name,
    Ability.CHARISMA.short_name,
)


def _fmt_mod(modifier: int) -> str:
    return f"+{modifier}" if modifier >= 0 else str(modifier)


def _bonus_text(beast_bonus: int, compare_with_yours: bool) -> str:
    """Wild Shape uses the higher of the Beast's modifier and yours."""
    if compare_with_yours:
        return f"max({_fmt_mod(beast_bonus)}, yours)"
    return _fmt_mod(beast_bonus)


def _display(value) -> str:
    """Render an enum member (Skill/DamageType/Ability/...) or a plain value
    the same way — enums are str-mixins but f-string formatting them directly
    shows 'ClassName.MEMBER' rather than the value, so unwrap explicitly."""
    return enum_text(value)


def _row(label: str, value: str, value_class: str = "wsf-value-col") -> str:
    return f'<tr><td class="wsf-label-col">{label}</td><td class="{value_class}">{value}</td></tr>'


def _section_row(label: str) -> str:
    return f'<tr class="wsf-section"><th colspan="2">{label}</th></tr>'


def _entry_row(name: str, description: str) -> str:
    return f'<tr><td class="wsf-entry-name">{name}</td><td class="wsf-entry-desc">{description}</td></tr>'


def _creature_type_text(monster: ExtendedCombatantData) -> str:
    """'Beast' + note 'Swarm of Tiny' -> 'Swarm of Tiny Beasts'; 'Dragon' + note
    'Metallic' -> 'Dragon (Metallic)'; no monster_type -> the note verbatim (a
    multi-type entry like 'Celestial or Fey or Fiend (Your Choice)')."""
    if not monster.monster_type:
        return monster.monster_type_note
    creature_text = _display(monster.monster_type)
    swarm_prefix = ""
    extra_notes = []
    for segment in (monster.monster_type_note or "").split("; "):
        segment = segment.strip()
        if not segment:
            continue
        if segment.lower().startswith("swarm of"):
            swarm_prefix = segment
        else:
            extra_notes.append(segment)
    if swarm_prefix:
        creature_text = f"{swarm_prefix} {creature_text}s"
    if extra_notes:
        creature_text = f"{creature_text} ({', '.join(extra_notes)})"
    return creature_text


def monster_type_text(monster: ExtendedCombatantData) -> str:
    """ "Large Beast (Mutated), Unaligned": size, creature type and alignment."""
    parts = []
    if monster.size:
        parts.append(_display(monster.size))
    creature_text = _creature_type_text(monster)
    if creature_text:
        parts.append(creature_text)
    text = " ".join(parts)
    if monster.alignment:
        alignment_text = _display(monster.alignment)
        text = f"{text}, {alignment_text}" if text else alignment_text
    return text


def speed_text(monster: ExtendedCombatantData) -> str:
    """ "40 ft., climb 30 ft. (hover)": every speed the stat block gives."""
    parts = []
    if monster.speed_ground_ft is not None:
        parts.append(f"{monster.speed_ground_ft} ft.")
    if monster.speed_climb_ft is not None:
        parts.append(f"climb {monster.speed_climb_ft} ft.")
    if monster.speed_fly_ft is not None:
        parts.append(f"fly {monster.speed_fly_ft} ft.")
    text = ", ".join(parts)
    if monster.speed_special_rules:
        text = (
            f"{text} ({monster.speed_special_rules})"
            if text
            else monster.speed_special_rules
        )
    return text


def initiative_modifier(monster: ExtendedCombatantData) -> int:
    """The Initiative modifier the stat block gives, or else its Dexterity
    modifier."""
    if monster.initiative_bonus is not None:
        return monster.initiative_bonus
    return ability_modifier(
        (monster.ability_scores or {}).get(Ability.DEXTERITY.short_name, 10)
    )


def damage_entries_text(entries: list[DamageTypeEntry]) -> str:
    """Resistances, immunities or vulnerabilities as a stat block lists
    them: "Fire, Poison; Bludgeoning, Piercing, Slashing from Nonmagical
    Attacks"."""
    parts = []
    for entry in entries:
        text = ", ".join(_display(damage_type) for damage_type in entry.damage_types)
        if entry.note:
            text = f"{text} {entry.note}" if text else entry.note
        parts.append(text)
    return "; ".join(parts)


def format_creature_stat_block(
    monster: ExtendedCombatantData,
    retain_mental_abilities: bool = False,
    temp_hp_text: Optional[str] = None,
) -> str:
    """Render an ExtendedCombatantData instance as an HTML stat-block table.

    retain_mental_abilities: True for Wild Shape (the player retains their own
    creature type, HP/Hit Dice, Int/Wis/Cha, class features, languages, and feats
    per the "Game Statistics" rule). Retained values are written as rules
    ("yours", "max(+4, yours)") rather than numbers so the card holds at any
    level. False for standalone creatures (e.g. a Primal Companion), which use
    their own full stat block with no player overrides.
    temp_hp_text: optional "Temporary Hit Points" row (e.g. "+ Druid level").
    """
    rows = [
        f'<tr><th class="wsf-name" colspan="2">{monster.combatant_type}'
        f'<span class="wsf-subtitle">CR {monster.cr} &middot; {monster_type_text(monster)}</span></th></tr>'
    ]

    if monster.description:
        rows.append(
            f'<tr><td colspan="2" style="font-style: italic;">{monster.description}</td></tr>'
        )

    ac_text = f"{monster.ac}" + (f" ({monster.ac_note})" if monster.ac_note else "")
    rows.append(_row("Armor Class", ac_text))

    initiative = initiative_modifier(monster)
    rows.append(
        _row("Initiative", f"{_fmt_mod(initiative)} ({initiative_score(initiative)})")
    )

    speed = speed_text(monster)
    if speed:
        rows.append(_row("Speed", speed))

    physical_parts = []
    for abbr in (
        Ability.STRENGTH.short_name,
        Ability.DEXTERITY.short_name,
        Ability.CONSTITUTION.short_name,
    ):
        score = (monster.ability_scores or {}).get(abbr, 10)
        modifier = ability_modifier(score)
        physical_parts.append(f"{abbr} {score} ({_fmt_mod(modifier)})")
    rows.append(_row("Str / Dex / Con", ", ".join(physical_parts)))

    if retain_mental_abilities:
        rows.append(
            _row(
                "Int / Wis / Cha",
                "Yours, not the Beast's",
                value_class="wsf-value-col wsf-retained",
            )
        )
        rows.append(
            _row(
                "HP, Hit Dice, Languages, Class Features, Feats",
                "Yours, not the Beast's",
                value_class="wsf-value-col wsf-retained",
            )
        )
        if temp_hp_text:
            rows.append(
                _row(
                    "Temporary Hit Points",
                    temp_hp_text,
                    value_class="wsf-value-col wsf-retained",
                )
            )
    else:
        mental_parts = []
        for abbr in _MENTAL_ABILITIES:
            score = (monster.ability_scores or {}).get(abbr, 10)
            modifier = ability_modifier(score)
            mental_parts.append(f"{abbr} {score} ({_fmt_mod(modifier)})")
        rows.append(_row("Int / Wis / Cha", ", ".join(mental_parts)))

        hp_text = f"{monster.hp}" + (
            f" ({monster.hp_formula})" if monster.hp_formula else ""
        )
        rows.append(_row("Hit Points", hp_text))

        if monster.languages:
            rows.append(_row("Languages", monster.languages))

    if monster.skills:
        skill_parts = []
        for skill_name, beast_bonus in monster.skills.items():
            skill_parts.append(
                f"{_display(skill_name)} {_bonus_text(beast_bonus, retain_mental_abilities)}"
            )
        rows.append(_row("Skills", "; ".join(skill_parts)))

    if monster.saving_throws:
        save_parts = []
        for abbr, beast_bonus in monster.saving_throws.items():
            save_parts.append(
                f"{abbr} {_bonus_text(beast_bonus, retain_mental_abilities)}"
            )
        rows.append(_row("Saving Throws", ", ".join(save_parts)))

    if monster.senses:
        # Strip periods before commas (e.g. "60 ft., Passive...") so downstream
        # sentence-based bolding heuristics elsewhere on the sheet aren't tripped up.
        senses = monster.senses.replace(".,", ",")
        rows.append(_row("Senses", senses))

    for attribute_name, label in (
        ("damage_vulnerabilities", "Vulnerabilities"),
        ("damage_resistances", "Resistances"),
        ("damage_immunities", "Damage Immunities"),
    ):
        entries = getattr(monster, attribute_name)
        if entries:
            rows.append(_row(label, damage_entries_text(entries)))

    if monster.condition_immunities:
        rows.append(
            _row(
                "Condition Immunities",
                ", ".join(_display(c) for c in monster.condition_immunities),
            )
        )

    for attribute_name, label in (
        ("traits", "Traits"),
        ("actions", "Actions"),
        ("bonus_actions", "Bonus Actions"),
        ("reactions", "Reactions"),
    ):
        entries = getattr(monster, attribute_name)
        if entries:
            rows.append(_section_row(label))
            for entry in entries:
                rows.append(_entry_row(entry.name, entry.description))

    return '<table class="wildshape-card">' + "".join(rows) + "</table>"


def render_stat_block(block: StatBlock) -> str:
    """A feature's StatBlock (engine/features/feature_text.py) as HTML."""
    return format_creature_stat_block(
        block.creature,
        retain_mental_abilities=block.retain_mental_abilities,
        temp_hp_text=block.temp_hp_text,
    )


def feature_description(feature: Feature, character: CharacterView) -> str | None:
    """A feature's source text with the stat blocks of the creatures it shows
    (Feature.stat_blocks) drawn after it, one per line; None when it has no
    description."""
    description = feature.get_description(character)
    if description is None:
        return None
    blocks = feature.stat_blocks(character)
    return description + "\n".join(render_stat_block(block) for block in blocks)
