"""Encounter difficulty calculator for the OFFICIAL D&D 2024 ("5.5e") rules.

This is deliberately NOT the 2014/5e Dungeon Master's Guide system. Key
things that changed between 2014 and 2024, implemented here:

1. XP thresholds. The 2014 DMG had four difficulty tiers per character
   level -- Easy/Medium/Hard/Deadly. The 2024 rules (SRD 5.2.1, "XP Budget
   per Character") replaced these with THREE tiers -- Low/Moderate/High.
   There is no "Deadly" tier in the current rules: an encounter at or
   above a party's High threshold is simply classified "High" difficulty.
   Thresholds are class-agnostic (based purely on character level), and a
   party's threshold is the sum of each member's own per-level threshold,
   so mixed-level parties are handled naturally.

2. The multiple-monster adjustment was REMOVED entirely in 2024. The 2014
   DMG multiplied total monster XP by a table value (x1.5/x2/x2.5/x3/x4)
   that scaled with monster count (and, in 2014, party size too). The
   2024 SRD 5.2.1 encounter-building rules drop this step completely --
   you simply sum each monster's XP against the party's budget with no
   multiplier of any kind. So an encounter has one XP number: what the
   party earns for winning is what is set against its thresholds.

3. CR -> XP table. The 2024 rules' CR-to-XP table gives CR 0 a flat 10 XP
   (2014 split CR 0 into "0 or 10" depending on whether the monster has
   any actions). CR 1/8 through CR 30 are unchanged from 2014.

One rule here is this repo's, not the DMG's: friendly NPCs fighting beside
the party offset the monsters by their own XP, and the encounter is rated
on what is left (`EncounterDifficultyResult.net_xp`). The party still earns
the monsters' whole XP.

Sources consulted: D&D SRD 5.2.1 (via Roll20 Compendium, cross-checked
against other sources), "Building Combat Encounters" section (XP Budget
per Character table, CR-to-XP table). CR_TO_XP and XP_THRESHOLDS_BY_LEVEL
below are the two tables to revisit if these rules are ever re-verified
against a fresh printing/errata; everything else is plumbing.

Usage:

    from Combat.Encounters.difficulty import evaluate_encounter

    result = evaluate_encounter(
        character_levels=[5, 5, 6, 6],
        monster_crs=["6", "3", "3"],
        ally_crs=["1"],
    )
    print(result.difficulty, result.net_xp, result.xp)
"""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from Model.Creatures.Combatants import BasicCombatantData, ExtendedCombatantData

# ---------------------------------------------------------------------------
# CR -> XP (2024 DMG). Keys match the `cr` string format already used by
# `ExtendedCombatantData.cr` in Combat/Definitions.py (e.g. cr="1/2", cr="7").
# ---------------------------------------------------------------------------
CR_TO_XP: dict[str, int] = {
    "0": 10,
    "1/8": 25,
    "1/4": 50,
    "1/2": 100,
    "1": 200,
    "2": 450,
    "3": 700,
    "4": 1100,
    "5": 1800,
    "6": 2300,
    "7": 2900,
    "8": 3900,
    "9": 5000,
    "10": 5900,
    "11": 7200,
    "12": 8400,
    "13": 10000,
    "14": 11500,
    "15": 13000,
    "16": 15000,
    "17": 18000,
    "18": 20000,
    "19": 22000,
    "20": 25000,
    "21": 33000,
    "22": 41000,
    "23": 50000,
    "24": 62000,
    "25": 75000,
    "26": 90000,
    "27": 105000,
    "28": 120000,
    "29": 135000,
    "30": 155000,
}


def cr_to_xp(cr: str) -> int:
    """Look up a monster's XP value from its CR string, e.g. "1/2", "7",
    "30". Raises ValueError for an unrecognized CR."""
    key = str(cr).strip()
    if key not in CR_TO_XP:
        raise ValueError(f"Unrecognized challenge rating: {cr!r}")
    return CR_TO_XP[key]


# ---------------------------------------------------------------------------
# Party XP thresholds by character level (SRD 5.2.1 "XP Budget per
# Character" table). Three tiers -- Low, Moderate, High -- per level 1-20.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LevelThreshold:
    low: int
    moderate: int
    high: int


XP_THRESHOLDS_BY_LEVEL: dict[int, LevelThreshold] = {
    1: LevelThreshold(50, 75, 100),
    2: LevelThreshold(100, 150, 200),
    3: LevelThreshold(150, 225, 400),
    4: LevelThreshold(250, 375, 500),
    5: LevelThreshold(500, 750, 1100),
    6: LevelThreshold(600, 1000, 1400),
    7: LevelThreshold(750, 1300, 1700),
    8: LevelThreshold(1000, 1700, 2100),
    9: LevelThreshold(1300, 2000, 2600),
    10: LevelThreshold(1600, 2300, 3100),
    11: LevelThreshold(1900, 2900, 4100),
    12: LevelThreshold(2200, 3700, 4700),
    13: LevelThreshold(2600, 4200, 5400),
    14: LevelThreshold(2900, 4900, 6200),
    15: LevelThreshold(3300, 5400, 7800),
    16: LevelThreshold(3800, 6100, 9800),
    17: LevelThreshold(4500, 7200, 11700),
    18: LevelThreshold(5000, 8700, 14200),
    19: LevelThreshold(5500, 10700, 17200),
    20: LevelThreshold(6400, 13200, 22000),
}


@dataclass(frozen=True)
class PartyThresholds:
    """Party-wide XP thresholds -- the sum of every character's own
    per-level threshold. An encounter is considered to have reached a tier
    once its XP is >= that tier's number (standard 5e convention:
    thresholds are inclusive floors, not exclusive ceilings)."""

    low: int
    moderate: int
    high: int


def party_thresholds(character_levels: list[int]) -> PartyThresholds:
    """Sum each character's per-level threshold (2024 DMG). Works for any
    party size (including a single character) and any mix of levels --
    it's purely a per-character sum, so mixed-level parties fall out
    naturally with no special-casing."""
    if not character_levels:
        raise ValueError("character_levels must contain at least one character")
    low = moderate = high = 0
    for level in character_levels:
        if level not in XP_THRESHOLDS_BY_LEVEL:
            raise ValueError(f"Unsupported character level: {level!r} (must be 1-20)")
        threshold = XP_THRESHOLDS_BY_LEVEL[level]
        low += threshold.low
        moderate += threshold.moderate
        high += threshold.high
    return PartyThresholds(low=low, moderate=moderate, high=high)


class Difficulty(StrEnum):
    """How hard an encounter is for a party: the 2024 rules' Low, Moderate
    and High, and Trivial below Low."""

    TRIVIAL = "Trivial"
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"


def classify_difficulty(xp: int, thresholds: PartyThresholds) -> Difficulty:
    """Standard 5e ">=" convention: an encounter is classified by the
    highest tier its XP has reached or passed. Below the party's Low
    threshold, the encounter is "Trivial" (not a 2024 DMG term, but a
    useful bottom bucket -- the DMG only names Low/Moderate/High)."""
    if xp >= thresholds.high:
        return Difficulty.HIGH
    if xp >= thresholds.moderate:
        return Difficulty.MODERATE
    if xp >= thresholds.low:
        return Difficulty.LOW
    return Difficulty.TRIVIAL


@dataclass(frozen=True)
class EncounterDifficultyResult:
    """An encounter rated for a party: the monsters' XP, the allies' that
    offsets it, and the party's thresholds; the difficulties follow from
    them. `xp` is what the party earns for winning."""

    xp: int
    ally_xp: int
    monster_count: int
    thresholds: PartyThresholds

    @property
    def net_xp(self) -> int:
        """The monsters' XP less the allies': what the encounter is rated on."""
        return self.xp - self.ally_xp

    @property
    def difficulty(self) -> Difficulty:
        """How hard the encounter is, with the allies' help counted."""
        return classify_difficulty(self.net_xp, self.thresholds)

    @property
    def monsters_difficulty(self) -> Difficulty:
        """How hard the monsters alone are, as if no ally fought beside the
        party. The same as `difficulty` when there are no allies."""
        return classify_difficulty(self.xp, self.thresholds)


def evaluate_encounter(
    character_levels: list[int],
    monster_crs: Sequence[str],
    ally_crs: Sequence[str] = (),
) -> EncounterDifficultyResult:
    """Rate an encounter for a party: its monsters' XP, less its allies', set
    against the party's summed thresholds. `monster_crs` and `ally_crs` take
    one CR string per creature (["3", "3"] for two CR 3 monsters). Raises
    ValueError for an encounter without monsters, an unknown CR or a level
    outside 1-20."""
    if not monster_crs:
        raise ValueError("monster_crs must contain at least one monster")
    return EncounterDifficultyResult(
        xp=sum(cr_to_xp(cr) for cr in monster_crs),
        ally_xp=sum(cr_to_xp(cr) for cr in ally_crs),
        monster_count=len(monster_crs),
        thresholds=party_thresholds(character_levels),
    )


def evaluate_encounter_combatants(
    character_levels: list[int],
    monsters: Sequence[BasicCombatantData],
    allies: Sequence[BasicCombatantData] = (),
) -> EncounterDifficultyResult:
    """`evaluate_encounter` for stat blocks (e.g. from Combat/Monsters/CR_*/):
    reads each one's CR. Raises ValueError for a stat block without one."""
    return evaluate_encounter(
        character_levels,
        [combatant_cr(monster) for monster in monsters],
        [combatant_cr(ally) for ally in allies],
    )


def combatant_cr(combatant: BasicCombatantData) -> str:
    """A combatant's CR string. Only `ExtendedCombatantData` stat blocks carry
    one, so a plain `BasicCombatantData` raises ValueError."""
    if not isinstance(combatant, ExtendedCombatantData) or not combatant.cr:
        raise ValueError(f"Combatant {combatant!r} has no usable `cr` attribute")
    return combatant.cr
