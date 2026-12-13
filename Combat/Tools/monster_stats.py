"""The monster statistics model that monster_score.py, monster_cr_compare.py,
both monster reports and the balance-monster skill share.

It reads every CR_*/monsters.py (official) and monsters_homebrew.py
(homebrew) stat block into the numbers it compares (HP, AC, the six ability
scores, attack roll bonus, damage per hit and per round, saving throw
modifiers, save DC, action economy, defensive tags, Speed), fits each CR
tier's mean and standard deviation from the official monsters only, and
scores a monster by how far its numbers sit from its tier's (0.5 is
average for its CR). Implied CR is the CR, interpolated between the
official tiers, at which a monster's numbers would be exactly average.
"""

import importlib
import inspect
import math
import re
import statistics
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from Model.Creatures.Combatants import ExtendedCombatantData
from Model.Creatures.MonsterAbilities import MeleeAttack, Multiattack, SavingThrowEffect

MONSTERS_DIR = Path(__file__).resolve().parent.parent / "Monsters"


# `MeleeAttack` abilities carry structured attack_bonus and damage (its first
# CombatDamage's dice) fields, so their to-hit and damage-per-hit are read straight
# off those (precise, possibly fractional, e.g. a 1d6's average of 3.5) --
# see _ability_attack_value/_ability_damage_value below. Plain `MonsterAbility`
# entries (hand-written text, no structured fields) still fall back to
# regexing "Attack Roll: +N" / "Hit: N (...)" out of the free-text description.
_ATTACK_ROLL_RE = re.compile(r"Attack Roll:\s*([+-]\d+)")


_DAMAGE_HIT_RE = re.compile(r"Hit:\s*(\d+)")


_SAVE_DC_RE = re.compile(r"DC\s*(\d+)")


_ACTION_LIKE_FIELDS = (
    "actions",
    "bonus_actions",
    "reactions",
    "legendary_actions",
    "mythic_actions",
    "lair_actions",
)


# Leading count word/digit in a Multiattack's `attacks_text` (e.g. "two Rend
# attacks" -> 2, "three attacks, using ..." -> 3) -- see _multiattack_count.
# This is a heuristic over free text and only reads the first count it finds,
# so mixed phrasing like "one Bite attack and uses Antennae twice" under-counts
# (reads 1, not "however many attacks that implies"); good enough for a rough
# damage-per-round estimate, not exact.
_MULTIATTACK_COUNT_WORDS = {
    "once": 1,
    "one": 1,
    "twice": 2,
    "two": 2,
    "thrice": 3,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
}


_MULTIATTACK_COUNT_RE = re.compile(
    r"\b(" + "|".join(_MULTIATTACK_COUNT_WORDS) + r"|\d+)\b", re.IGNORECASE
)


def cr_key(cr: str) -> float:
    if "/" in cr:
        n, d = cr.split("/")
        return float(n) / float(d)
    return float(cr)


def _ability_attack_value(ability):
    if isinstance(ability, MeleeAttack):
        return float(ability.attack_bonus)
    m = _ATTACK_ROLL_RE.search(ability.description)
    return float(m.group(1)) if m else None


def _ability_damage_value(ability):
    if isinstance(ability, MeleeAttack):
        return ability.damage[0].dice.average
    m = _DAMAGE_HIT_RE.search(ability.description)
    return float(m.group(1)) if m else None


def _ability_save_dc(ability):
    # A summon's "DC equals your spell save DC" (dc None) comes from the
    # summoner, not a fixed stat: fall through to the regex path, which
    # correctly finds nothing there.
    if isinstance(ability, SavingThrowEffect) and ability.dc is not None:
        return float(ability.dc)
    m = _SAVE_DC_RE.search(ability.description)
    return float(m.group(1)) if m else None


def _avg_ability_value(instance, value_fn):
    values = []
    for field in _ACTION_LIKE_FIELDS:
        for ability in getattr(instance, field, None) or []:
            v = value_fn(ability)
            if v is not None:
                values.append(v)
    return sum(values) / len(values) if values else None


def _multiattack_count(instance):
    """Total attacks-per-round implied by a Multiattack action's
    attacks_text (e.g. "two Rend attacks" -> 2), or None when there's no
    Multiattack action or its phrasing doesn't parse -- see the heuristic
    note by _MULTIATTACK_COUNT_WORDS above."""
    for ability in instance.actions or []:
        if isinstance(ability, Multiattack):
            m = _MULTIATTACK_COUNT_RE.search(ability.attacks_text)
            if not m:
                return None
            token = m.group(1).lower()
            return _MULTIATTACK_COUNT_WORDS.get(token) or (
                int(token) if token.isdigit() else None
            )
    return None


def _damage_per_round(instance):
    """Multiattack-aware damage estimate: average per-hit damage across the
    monster's attack actions, scaled by its Multiattack count when present
    (e.g. two Rend attacks averaging 9 damage each -> ~18/round). Falls back
    to the plain per-hit average (same as "dmg") when there's no parseable
    Multiattack action, so a single-attack monster's dpr equals its dmg."""
    avg_hit = _avg_ability_value(instance, _ability_damage_value)
    if avg_hit is None:
        return None
    count = _multiattack_count(instance)
    return avg_hit * count if count else avg_hit


_SAVE_ABILITIES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")


def _save_mods(instance):
    """Per-ability saving throw modifier for all six abilities: the listed
    stat-block value from `saving_throws` where the monster is proficient
    (e.g. {WIS: 0} for a Zombie's mediocre Wisdom save), otherwise the
    plain ability modifier floor((score - 10) / 2) -- so every monster gets
    a save mod for every ability, proficient or not. Returns a dict keyed
    by short ability name ("STR".."CHA"), values None only when the
    ability score itself is missing."""
    throws = instance.saving_throws or {}
    scores = instance.ability_scores or {}
    mods = {}
    for short in _SAVE_ABILITIES:
        if throws.get(short) is not None:
            mods[short] = throws[short]
        else:
            score = scores.get(short)
            mods[short] = (score - 10) // 2 if score is not None else None
    return mods


def _damage_type_count(entries) -> int:
    """Counts individual damage types across all entries, e.g. one entry
    covering [BLUDGEONING, PIERCING, SLASHING] counts as 3, not 1."""
    return sum(len(e.damage_types) for e in (entries or []))


def _fixed_hp(block: ExtendedCombatantData) -> float | None:
    """Its Hit Points, or None for a "scaling summon" (a Ranger's Beast
    Master companion, a Find Familiar spirit, ...): those have hp=0 and no
    hp_formula as a placeholder, their real Hit Points coming from the
    summoner's level, so they aren't a fixed number to compare."""
    hp_formula = getattr(block, "hp_formula", "") or ""
    return block.hp if hp_formula.strip() else None


def _ability_score(short: str) -> Callable[[ExtendedCombatantData], float | None]:
    """A reader of one ability's score ("STR"), None when it has none."""
    return lambda block: (block.ability_scores or {}).get(short)


def _save_modifier(short: str) -> Callable[[ExtendedCombatantData], float | None]:
    """A reader of one ability's saving throw modifier (_save_mods)."""
    return lambda block: _save_mods(block)[short]


@dataclass(frozen=True)
class Attribute:
    """One number the model compares monsters by: its key in the reports'
    data, its label in the command-line breakdown, how it's read from a stat
    block (None: the block has no usable value), whether lower is better
    (its z is then flipped, so a positive z always means better), and
    whether it counts toward a monster's scores. An unscored one is still
    shown in the -v breakdown."""

    key: str
    label: str
    read: Callable[[ExtendedCombatantData], float | None]
    lower_is_better: bool = False
    scored: bool = True


# Damage per hit and per round aren't scored: they're read off free ability
# text by a regex where an ability has no structured damage, and swing with
# how a Multiattack is phrased, so they're shown but don't drive the score.
ATTRIBUTES = (
    Attribute("hp", "HP", _fixed_hp),
    Attribute("ac", "AC", lambda block: block.ac),
    Attribute("str", "STR", _ability_score("STR")),
    Attribute("dex", "DEX", _ability_score("DEX")),
    Attribute("con", "CON", _ability_score("CON")),
    Attribute("int", "INT", _ability_score("INT")),
    Attribute("wis", "WIS", _ability_score("WIS")),
    Attribute("cha", "CHA", _ability_score("CHA")),
    Attribute(
        "atk", "ATK", lambda block: _avg_ability_value(block, _ability_attack_value)
    ),
    Attribute(
        "dmg",
        "DMG",
        lambda block: _avg_ability_value(block, _ability_damage_value),
        scored=False,
    ),
    Attribute("dpr", "DPR", _damage_per_round, scored=False),
    Attribute("strsave", "STR-SV", _save_modifier("STR")),
    Attribute("dexsave", "DEX-SV", _save_modifier("DEX")),
    Attribute("consave", "CON-SV", _save_modifier("CON")),
    Attribute("intsave", "INT-SV", _save_modifier("INT")),
    Attribute("wissave", "WIS-SV", _save_modifier("WIS")),
    Attribute("chasave", "CHA-SV", _save_modifier("CHA")),
    Attribute("dc", "DC", lambda block: _avg_ability_value(block, _ability_save_dc)),
    Attribute("condimm", "C-IMM", lambda block: len(block.condition_immunities or [])),
    Attribute(
        "dmgimm", "D-IMM", lambda block: _damage_type_count(block.damage_immunities)
    ),
    Attribute(
        "dmgres", "D-RES", lambda block: _damage_type_count(block.damage_resistances)
    ),
    Attribute(
        "dmgvuln",
        "D-VULN",
        lambda block: _damage_type_count(block.damage_vulnerabilities),
        lower_is_better=True,
    ),
    Attribute("actions", "ACT", lambda block: len(block.actions or [])),
    Attribute("bonusact", "B-ACT", lambda block: len(block.bonus_actions or [])),
    Attribute("speed", "SPD", lambda block: block.speed_ground_ft),
)

SCORED_ATTR_COUNT = sum(1 for attribute in ATTRIBUTES if attribute.scored)


@dataclass(frozen=True)
class MonsterStats:
    """A monster's numbers: its name (combatant_type), its CR as the stat
    block writes it ("1/4") and each attribute's value by its key."""

    name: str
    cr: str
    values: dict[str, float | None]

    @classmethod
    def of(cls, block: ExtendedCombatantData) -> "MonsterStats":
        return cls(
            name=block.combatant_type,
            cr=block.cr,
            values={attribute.key: attribute.read(block) for attribute in ATTRIBUTES},
        )

    def as_json(self) -> dict:
        """The monster as the reports' data holds it: name, cr, then each
        attribute's value under its key, in table order."""
        return {"name": self.name, "cr": self.cr, **self.values}


@dataclass(frozen=True)
class MonsterData:
    """Every monster's numbers, official and homebrew, and the official CR
    tiers in order, which are the ones with a fitted distribution: a
    homebrew-only tier has none."""

    monsters: list[MonsterStats]
    homebrew: list[MonsterStats]
    cr_order: list[str]

    def as_json(self) -> dict:
        """The data as the reports embed it."""
        return {
            "monsters": [monster.as_json() for monster in self.monsters],
            "homebrew": [monster.as_json() for monster in self.homebrew],
            "cr_order": self.cr_order,
        }


def extract_module(
    cr_folder: Path, filename: str, errors: list[str]
) -> list[MonsterStats]:
    module_stem = filename[:-3]  # strip ".py"
    module_file = cr_folder / filename
    if not module_file.exists():
        return []
    module_name = f"Combat.Monsters.{cr_folder.name}.{module_stem}"
    try:
        module = importlib.import_module(module_name)
    except Exception as e:
        errors.append(f"{module_name}: import failed: {e}")
        return []

    out = []
    for name, obj in inspect.getmembers(module, inspect.isclass):
        if obj.__module__ != module_name:
            continue
        if not issubclass(obj, ExtendedCombatantData):
            continue
        try:
            # Catalog monsters take no arguments; one that does is reported below.
            instance = obj()  # pyright: ignore[reportCallIssue]
        except Exception as e:
            errors.append(f"{module_name}.{name}: instantiation failed: {e}")
            continue
        out.append(MonsterStats.of(instance))
    return out


def extract_all() -> tuple[MonsterData, list[str]]:
    cr_folders = sorted(
        (p for p in MONSTERS_DIR.iterdir() if p.is_dir() and p.name.startswith("CR_")),
        key=lambda p: int(p.name.split("_")[1]),
    )

    errors: list[str] = []
    monsters: list[MonsterStats] = []
    homebrew: list[MonsterStats] = []
    for cr_folder in cr_folders:
        monsters.extend(extract_module(cr_folder, "monsters.py", errors))
        homebrew.extend(extract_module(cr_folder, "monsters_homebrew.py", errors))

    cr_order = sorted({m.cr for m in monsters}, key=cr_key)
    return MonsterData(monsters, homebrew, cr_order), errors


def build_stats(official_monsters):
    """stats[attr][cr] = (mean, std, median, min, max, n), fit from official monsters only."""
    by_cr = {}
    for m in official_monsters:
        by_cr.setdefault(m.cr, []).append(m)

    stats = {attribute.key: {} for attribute in ATTRIBUTES}
    for cr, group in by_cr.items():
        for attribute in ATTRIBUTES:
            key = attribute.key
            values = [m.values[key] for m in group if m.values[key] is not None]
            if len(values) >= 2:
                # Sample standard deviation (n-1), matching groupStats() in
                # the distributions report's JS -- keep these two tools' numbers in sync.
                stats[key][cr] = (
                    statistics.mean(values),
                    statistics.stdev(values),
                    statistics.median(values),
                    min(values),
                    max(values),
                    len(values),
                )
    return stats


def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# (key, label) -- ways to collapse a monster's per-attribute z-scores (one
# per ATTRIBUTES entry, positive always meaning "better") into a single 0-1
# power score. "score" is the original metric (unchanged); the rest are
# alternate views over the same z-scores, computed in aggregate_scores().
AGGREGATIONS = [
    ("score", "combined significance score, original/default metric"),
    ("mean", "percentile of the plain average z-score"),
    ("median", "percentile of the median z-score (robust to outlier attrs)"),
    ("min", "percentile of the single weakest attribute (bottleneck)"),
    ("max", "percentile of the single strongest attribute (ceiling)"),
    ("geomean", "geometric mean of each attribute's own percentile"),
    ("vote_share", "fraction of attributes that beat their CR-tier average"),
]


def aggregate_scores(zs):
    """zs is the list of usable per-attribute z-scores for one monster
    (positive = better). Returns {method_key: 0-1 score} for every entry in
    AGGREGATIONS. All fall back to 0.5 ("average") when zs is empty."""
    if not zs:
        return {key: 0.5 for key, _desc in AGGREGATIONS}

    k = len(zs)
    avg_z = sum(zs) / k
    # "score": treat the mean of k z-scores as itself ~N(0, 1/k) under the
    # null hypothesis of an average monster, so this sharpens toward 0/1 as
    # more attributes agree. Kept exactly as before.
    combined = normal_cdf(avg_z * math.sqrt(k))
    # "mean": the average z-score's own percentile, with no sqrt(k)
    # amplification -- reads like "how far above/below average overall."
    mean_score = normal_cdf(avg_z)
    # "median": same idea but robust to one or two extreme attributes.
    median_score = normal_cdf(statistics.median(zs))
    # "min": the monster's weakest dimension, i.e. a bottleneck view --
    # low even if every other attribute is exceptional.
    min_score = normal_cdf(min(zs))
    # "max": the mirror of "min" -- the monster's single standout
    # attribute, i.e. a ceiling/specialization view. High even if every
    # other attribute is mediocre.
    max_score = normal_cdf(max(zs))
    # "geomean": convert each attribute to its own percentile first, then
    # take the geometric mean -- like "mean" but penalizes having any one
    # very weak attribute much more than a linear average would.
    eps = 1e-9
    percentiles = [min(max(normal_cdf(z), eps), 1 - eps) for z in zs]
    geomean_score = math.exp(sum(math.log(p) for p in percentiles) / k)
    # "vote_share": ignores magnitude entirely -- just what fraction of
    # attributes are individually above their CR-tier average. A monster
    # with many small edges scores as well here as one with a few huge
    # ones, unlike every z-magnitude-based metric above.
    vote_share = sum(1 for z in zs if z > 0) / k

    return {
        "score": combined,
        "mean": mean_score,
        "median": median_score,
        "min": min_score,
        "max": max_score,
        "geomean": geomean_score,
        "vote_share": vote_share,
    }


def score_monster(m, stats):
    """Returns (scores, k, breakdown) where scores is {method_key: 0-1
    score} (see AGGREGATIONS) and breakdown is a list of
    (label, value, mean, std, median, lo, hi, z) with mean/std/median/lo/hi/z
    = None when that attribute had no usable CR-tier distribution. z is
    already sign-flipped for "lower is better" attributes, so positive
    always means "better." Every ATTRIBUTES entry appears in breakdown (for
    the -v display), but only scored ones feed the z-scores behind `scores`
    and `k` -- see the ATTRIBUTES comment for why DMG/DPR are excluded."""
    zs = []
    breakdown = []
    for attribute in ATTRIBUTES:
        label = attribute.label
        v = m.values[attribute.key]
        tier = stats[attribute.key].get(m.cr)
        if v is None or tier is None:
            breakdown.append((label, v, None, None, None, None, None, None))
            continue
        mean, std, median, lo, hi, _n = tier
        raw_z = (v - mean) / std if std > 1e-9 else 0.0
        z = -raw_z if attribute.lower_is_better else raw_z
        if attribute.scored:
            zs.append(z)
        breakdown.append((label, v, mean, std, median, lo, hi, z))

    k = len(zs)
    scores = aggregate_scores(zs)
    return scores, k, breakdown


def find_matches(name, official, homebrew):
    needle = name.lower()
    pool = [(m, False) for m in official] + [(m, True) for m in homebrew]
    exact = [pair for pair in pool if pair[0].name.lower() == needle]
    if exact:
        return exact
    return [pair for pair in pool if needle in pair[0].name.lower()]


def build_continuous_stats(official_monsters):
    """attr_tiers[key] = sorted [(cr_num, mean, std), ...] -- the same
    per-CR-tier fitted means/stds build_stats() computes,
    just also keyed by numeric CR (via cr_key) so they can be interpolated
    between tiers instead of only looked up at one exact tier."""
    stats = build_stats(official_monsters)
    attr_tiers = {}
    for attribute in ATTRIBUTES:
        tiers = [
            (cr_key(cr), mean, std)
            for cr, (mean, std, _median, _lo, _hi, _n) in stats[attribute.key].items()
        ]
        tiers.sort(key=lambda t: t[0])
        attr_tiers[attribute.key] = tiers
    return attr_tiers


def _interp(tiers, cr_num):
    """Piecewise-linear interpolation of (mean, std) at cr_num from a
    sorted [(cr_num, mean, std), ...] list. Flat-extrapolates (clamps to
    the nearest known tier) outside the data's CR range -- implied_cr()
    only ever searches within that range, so this only matters for the
    exact boundary points."""
    if not tiers:
        return None, None
    if cr_num <= tiers[0][0]:
        return tiers[0][1], tiers[0][2]
    if cr_num >= tiers[-1][0]:
        return tiers[-1][1], tiers[-1][2]
    for (c0, m0, s0), (c1, m1, s1) in zip(tiers, tiers[1:]):
        if c0 <= cr_num <= c1:
            t = (cr_num - c0) / (c1 - c0) if c1 > c0 else 0.0
            return m0 + t * (m1 - m0), s0 + t * (s1 - s0)
    return tiers[-1][1], tiers[-1][2]


def composite_z(m, cr_num, attr_tiers):
    """Plain average z-score (same recipe as aggregate_scores' "mean") of m's stats against the CR-cr_num distribution
    interpolated from attr_tiers, using only scored ATTRIBUTES. Returns (avg_z, k); avg_z is None if no attribute had
    usable data at that CR."""
    zs = []
    for attribute in ATTRIBUTES:
        if not attribute.scored:
            continue
        v = m.values[attribute.key]
        if v is None:
            continue
        mean, std = _interp(attr_tiers[attribute.key], cr_num)
        if mean is None or std is None or std <= 1e-9:
            continue
        z = (v - mean) / std
        zs.append(-z if attribute.lower_is_better else z)
    return (sum(zs) / len(zs), len(zs)) if zs else (None, 0)


def implied_cr(m, attr_tiers, cr_order_nums):
    """The continuous CR at which m's composite z-score crosses zero (i.e.
    where it would be exactly average), found by bracketing a sign change
    across the official CR tiers and linearly interpolating within that
    bracket. Returns (cr_value, clamped): clamped is "low"/"high" when the
    monster is stronger/weaker than every official tier (cr_value is then
    just that tier's boundary, not a genuine root), or None for a real
    interpolated root. cr_value is None only when no attribute had usable
    data at all."""
    lo, hi = cr_order_nums[0], cr_order_nums[-1]
    f_lo, _ = composite_z(m, lo, attr_tiers)
    f_hi, _ = composite_z(m, hi, attr_tiers)
    if f_lo is None or f_hi is None:
        return None, None
    if f_lo <= 0:
        return lo, "low"
    if f_hi >= 0:
        return hi, "high"

    prev_cr, prev_f = lo, f_lo
    for cr_num in cr_order_nums[1:]:
        f, _ = composite_z(m, cr_num, attr_tiers)
        if f is None:
            continue
        if f <= 0:
            t = 0.0 if prev_f == f else prev_f / (prev_f - f)
            return prev_cr + t * (cr_num - prev_cr), None
        prev_cr, prev_f = cr_num, f
    return hi, "high"
