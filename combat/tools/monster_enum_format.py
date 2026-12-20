"""Source text for a monster class's fields, from a scraped stat block's
raw values (monsters_raw.json), for generate_monsters.py.

Each `format_*` function takes the raw value (str/int/dict/list) and gives
source text to splice into a monster class body, written with the enums
(Ability.STRENGTH, DamageType.FIRE, ...). The `parse_*` functions read the
type and Speed lines into records. A value that can't be mapped onto an
enum is kept as text and listed (`unmapped`, `flags`), so the generator
can flag it for review instead of losing it.
"""

import dataclasses
import re
from dataclasses import dataclass

from character_content.spells.spell_class_converter import source_of
from combat.fight.monster_actions import ABILITY_SECTIONS
from combat.fight.monster_effect_text import read_ability_effects, read_ability_fields
from rules.abilities import Ability, Skill
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.creatures.combatants import Alignment, MonsterType
from engine.creatures.monster_abilities import MonsterAbility
from engine.creatures.monster_ability_text import keyword_source

# Each enum by the lower-cased text a stat block writes it as: an ability by
# its abbreviation ("str"), the rest by their name ("sleight of hand").
_ABILITIES = {ability.short_name.lower(): ability for ability in Ability}
_SKILLS = {skill.value.lower(): skill for skill in Skill}
_DAMAGE_TYPES = {kind.value.lower(): kind for kind in DamageType}
_CONDITIONS = {condition.value.lower(): condition for condition in Condition}
_SIZES = {size.value.lower(): size for size in CreatureSize}
_ALIGNMENTS = {alignment.value.lower(): alignment for alignment in Alignment}
_CREATURE_TYPES = {kind.value.lower(): kind for kind in MonsterType}


@dataclass(frozen=True)
class Formatted:
    """Source text to splice into a class body, and the raw values it
    couldn't map onto an enum (kept in the source as text) for review."""

    source: str
    unmapped: list[str]


@dataclass(frozen=True)
class MonsterTypeText:
    """A stat block's type line read: its size, the creature type text
    between size and alignment ("Dragon (Metallic)"), its alignment (None
    for one it can't read) and what it couldn't read cleanly."""

    size: CreatureSize | None
    type_text: str
    alignment: Alignment | None
    flags: list[str]


@dataclass(frozen=True)
class CreatureTypeText:
    """A creature type text read: its type (None for one it can't read,
    such as a choice of types), and the subtype or swarm size as a note."""

    type: MonsterType | None
    note: str
    flags: list[str]


@dataclass(frozen=True)
class SpeedText:
    """A Speed line read: its walking, fly and climb Speeds in feet, the
    rest (swim, burrow, hover, anything it can't read) as a note."""

    ground: int | None
    fly: int | None
    climb: int | None
    note: str
    flags: list[str]


def format_ability_scores(d: dict) -> str:
    """{"Str": 20, ...} -> '{Ability.STRENGTH: 20, ...}'."""
    if not d:
        return "{}"
    items = []
    for key, value in d.items():
        ability = _ABILITIES.get(str(key).strip().lower())
        if ability is not None:
            items.append(f"Ability.{ability.name}: {value!r}")
        else:
            items.append(f"{key!r}: {value!r}")
    return "{" + ", ".join(items) + "}"


def format_skills(d: dict) -> Formatted:
    """{"Perception": 5} -> '{Skill.PERCEPTION: 5}'; unmapped names are returned separately."""
    if not d:
        return Formatted("{}", [])
    items = []
    unmapped = []
    for key, value in d.items():
        skill = _SKILLS.get(str(key).strip().lower())
        if skill is not None:
            items.append(f"Skill.{skill.name}: {value!r}")
        else:
            items.append(f"{key!r}: {value!r}")
            unmapped.append(str(key))
    return Formatted("{" + ", ".join(items) + "}", unmapped)


def _parse_damage_phrase(phrase: str) -> tuple[list[DamageType], str]:
    """'Bludgeoning, Piercing, and Slashing from Nonmagical Attacks'
    -> ([BLUDGEONING, PIERCING, SLASHING], 'from Nonmagical Attacks').
    Returns ([], phrase) if the phrase doesn't cleanly resolve to known damage types.
    """
    phrase = phrase.strip()
    note = ""
    main = phrase
    m = re.search(r"\bfrom\b", phrase, flags=re.IGNORECASE)
    if m:
        main = phrase[: m.start()].strip().rstrip(",")
        note = phrase[m.start() :].strip()
    fragments = [f.strip() for f in re.split(r",|\band\b", main) if f.strip()]
    if not fragments:
        return [], phrase
    types = []
    for frag in fragments:
        kind = _DAMAGE_TYPES.get(frag.lower())
        if kind is None:
            return [], phrase
        types.append(kind)
    return types, note


def format_damage_entries(lst: list) -> Formatted:
    """List of raw phrases -> source text for a list[DamageTypeEntry] literal.
    Phrases that can't be parsed become DamageTypeEntry(damage_types=[], note=<original text>)
    and are also returned in the unparsed list for manual review."""
    if not lst:
        return Formatted("[]", [])
    entries = []
    unparsed = []
    for phrase in lst:
        types, note = _parse_damage_phrase(str(phrase))
        if types:
            types_src = ", ".join(f"DamageType.{kind.name}" for kind in types)
            entries.append(
                f"DamageTypeEntry(damage_types=[{types_src}], note={note!r})"
            )
        else:
            entries.append(f"DamageTypeEntry(damage_types=[], note={phrase!r})")
            unparsed.append(str(phrase))
    inner = ",\n                ".join(entries)
    return Formatted("[\n                " + inner + ",\n            ]", unparsed)


def format_condition_list(lst: list) -> Formatted:
    """['Charmed', 'Exhaustion'] -> '[Condition.CHARMED, Condition.EXHAUSTION]'."""
    if not lst:
        return Formatted("[]", [])
    items = []
    unmapped = []
    for cond in lst:
        condition = _CONDITIONS.get(str(cond).strip().lower())
        if condition is not None:
            items.append(f"Condition.{condition.name}")
        else:
            items.append(repr(cond))
            unmapped.append(str(cond))
    return Formatted("[" + ", ".join(items) + "]", unmapped)


_SIZE_RE = re.compile(r"^(" + "|".join(_SIZES) + r")\b", re.IGNORECASE)
_SIZE_OR_QUALIFIER_RE = re.compile(
    r"^\s+or\s+(" + "|".join(_SIZES) + r"|Smaller|Larger)\b", re.IGNORECASE
)


def parse_monster_type(raw: str) -> MonsterTypeText:
    """'Medium Dragon (Metallic), Chaotic Good' -> size MEDIUM, type_text
    'Dragon (Metallic)', alignment CHAOTIC_GOOD.

    flags lists anything that couldn't be cleanly resolved (compound sizes like
    "Huge or Gargantuan" are reduced to their first/primary size and flagged).
    """
    raw = raw.strip()
    if not raw:
        return MonsterTypeText(None, "", None, [])
    flags = []
    if "," in raw:
        type_and_size, _, alignment_part = raw.rpartition(",")
    else:
        type_and_size, alignment_part = raw, ""
    type_and_size = type_and_size.strip()
    alignment_part = alignment_part.strip()

    alignment = _ALIGNMENTS.get(alignment_part.lower())
    if alignment is None and alignment_part:
        flags.append(f"unmapped alignment: {alignment_part!r}")

    m = _SIZE_RE.match(type_and_size)
    if not m:
        flags.append(f"no leading size in: {type_and_size!r}")
        return MonsterTypeText(None, type_and_size, alignment, flags)
    size = _SIZES[m.group(1).lower()]
    rest = type_and_size[m.end() :]
    m2 = _SIZE_OR_QUALIFIER_RE.match(rest)
    if m2:
        flags.append(f"compound size reduced to {size.name}: {type_and_size!r}")
        rest = rest[m2.end() :]
    return MonsterTypeText(size, rest.strip(), alignment, flags)


_SWARM_RE = re.compile(r"^swarm of (?P<swsize>\w+) (?P<type>\w+)$", re.IGNORECASE)
_CREATURE_TYPE_PAREN_RE = re.compile(r"^(?P<base>.+?)\s*\((?P<note>[^)]*)\)$")


def _singularize_creature_type(word: str) -> str:
    """'Fiends' -> 'fiend', 'Monstrosities' -> 'monstrosity', 'Undead' -> 'undead'."""
    lw = word.lower()
    if lw in _CREATURE_TYPES:
        return lw
    if lw.endswith("ies"):
        candidate = lw[:-3] + "y"
        if candidate in _CREATURE_TYPES:
            return candidate
    if lw.endswith("s"):
        candidate = lw[:-1]
        if candidate in _CREATURE_TYPES:
            return candidate
    return lw


def parse_creature_type(raw: str) -> CreatureTypeText:
    """'Dragon (Metallic)' -> type DRAGON, note 'Metallic'.
    'Swarm of Tiny Beasts' -> type BEAST, note 'Swarm of Tiny'.
    'swarm of Medium Fiends (Devil)' -> type FIEND, note 'Swarm of Medium; Devil'.

    The type is None when unparseable, e.g. a "Celestial or Fey or Fiend
    (Your Choice)" multi-type entry; the note carries the parenthetical
    subtype and/or swarm-size qualifier as free text. On a failed parse the
    full raw text is preserved as the note and flagged for manual review,
    same as the other parse_* helpers in this module.
    """
    raw = raw.strip()
    if not raw:
        return CreatureTypeText(None, "", [])
    flags: list[str] = []
    note_parts: list[str] = []
    working = raw

    m_paren = _CREATURE_TYPE_PAREN_RE.match(working)
    if m_paren:
        working = m_paren.group("base").strip()
        note_parts.append(m_paren.group("note").strip())

    m_swarm = _SWARM_RE.match(working)
    if m_swarm:
        singular = _singularize_creature_type(m_swarm.group("type"))
        kind = _CREATURE_TYPES.get(singular)
        note_parts.insert(0, f"Swarm of {m_swarm.group('swsize')}")
        if kind is not None:
            return CreatureTypeText(kind, "; ".join(note_parts), flags)
        flags.append(f"unmapped swarm creature type: {raw!r}")
        return CreatureTypeText(None, raw, flags)

    kind = _CREATURE_TYPES.get(working.lower())
    if kind is not None:
        return CreatureTypeText(kind, "; ".join(note_parts), flags)
    flags.append(f"unmapped creature type: {raw!r}")
    return CreatureTypeText(None, raw, flags)


_SPEED_BARE_RE = re.compile(r"^(\d+)\s*ft\.?$", re.IGNORECASE)
_SPEED_KEYWORD_RE = re.compile(
    r"^(climb|fly|swim|burrow)\s+(\d+)\s*ft\.?\s*(\(.*\))?$", re.IGNORECASE
)


def parse_speed(raw: str) -> SpeedText:
    """'40 ft., climb 40 ft., fly 80 ft.' -> ground 40, fly 80, climb 40.
    Anything that doesn't fit (garbage scrape fragments, an unrecognized
    segment, swim/burrow speeds) is preserved verbatim in the returned note
    text rather than dropped, and flagged for review."""
    raw = raw.strip().rstrip(",").strip()
    flags = []
    if not raw:
        return SpeedText(None, None, None, "", flags)
    if not re.match(r"^\d", raw):
        flags.append(f"unparseable speed text (kept as note): {raw!r}")
        return SpeedText(None, None, None, raw, flags)

    segments = [s.strip() for s in raw.split(",") if s.strip()]
    ground = fly = climb = None
    notes = []
    for i, seg in enumerate(segments):
        m_bare = _SPEED_BARE_RE.match(seg)
        m_kw = _SPEED_KEYWORD_RE.match(seg)
        if m_bare and i == 0:
            ground = int(m_bare.group(1))
        elif m_kw:
            kind = m_kw.group(1).lower()
            value = int(m_kw.group(2))
            paren_note = m_kw.group(3)
            if kind == "climb":
                climb = value
            elif kind == "fly":
                fly = value
            else:
                notes.append(f"{kind} {value} ft.")
            if paren_note:
                notes.append(paren_note.strip("()"))
        else:
            notes.append(seg)
            flags.append(f"unrecognized speed segment {seg!r} (full: {raw!r})")
    return SpeedText(ground, fly, climb, "; ".join(notes), flags)


def _with_abilities(monster: dict) -> dict:
    """The raw monster dict with its sections' {"name", "description"}
    dicts as the MonsterAbility objects the text readers take."""
    return {
        **monster,
        **{
            section: [
                MonsterAbility(
                    name=a.get("name", ""), description=a.get("description", "")
                )
                for a in monster.get(section) or []
            ]
            for section in ABILITY_SECTIONS
            if section in monster
        },
    }


def format_ability_list(
    abilities: list, section: str = "", monster: dict | None = None
) -> str:
    """[{"name": ..., "description": ...}] -> '[MonsterAbility(name=..., description=...), ...]'.

    Given the monster (its raw dict) and which of its sections these are,
    each ability also gets the fields its name and text give (recharge=5,
    casts=(MonsterCast("Fear"),), ...: engine/creatures/monster_ability_text.py)
    and the combat effects its text gives (combat_effects=(CombatEffect(...),):
    combat/fight/monster_effect_text.py), which the combat UI reads instead
    of the text."""
    if not abilities:
        return "[]"
    lines = ["["]
    for ab in abilities:
        name = ab.get("name", "")
        desc = ab.get("description", "")
        fields = ""
        if monster is not None:
            ability = MonsterAbility(name=name, description=desc)
            read = read_ability_fields(_with_abilities(monster), ability, section)
            fields = "".join(f", {kw}" for kw in keyword_source(read))
            effects = read_ability_effects(
                dataclasses.replace(ability, **read), section
            )
            if effects:
                fields += f", combat_effects={source_of(effects)}"
        lines.append(
            f"        MonsterAbility(name={name!r}, description={desc!r}{fields}),"
        )
    lines.append("    ]")
    return "\n    ".join(lines)
