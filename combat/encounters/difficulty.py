"""Encounter difficulty calculator for the OFFICIAL D&D 2024 ("5.5e") rules.

This is deliberately NOT the 2014/5e Dungeon Master's Guide system. Key
things that changed between 2014 and 2024, implemented here:

1. XP thresholds. The 2014 DMG had four difficulty tiers per character
   level -- Easy/Medium/Hard/Deadly. The 2024 rules (SRD 5.2.1, "XP Budget
   per Character") replaced these with THREE tiers -- Low/Moderate/High.
   There is no "Deadly" tier in the current rules. Each budget is the
   most XP an encounter of that difficulty may cost, so an encounter is
   rated by the lowest budget its XP stays within: 800 XP against a Low
   budget of 600 and a Moderate of 900 is Moderate. Past the High budget
   it is "Beyond High", which the rules don't build to.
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

Two rules here are this repo's, not the DMG's:

- Friendly NPCs fighting beside the party offset the monsters by their own
  XP, and the encounter is rated on what is left
  (`EncounterDifficultyResult.net_xp`). The party still earns the monsters'
  whole XP.
- A boss fight is also rated on budgets BOSS_FIGHT_BUDGET_SCALE times the
  DMG's (`EncounterDifficultyResult.boss_difficulty`). The 2024 tables
  rate one fight of several between long rests: their Moderate is only
  lethal "if the characters have been stripped of their resources". A boss
  fight is the day's last or only one, met by a party that can spend
  everything on it, so it takes more XP to be as dangerous.

Sources consulted: D&D SRD 5.2.1 (via Roll20 Compendium, cross-checked
against other sources), "Building Combat Encounters" section (XP Budget
per Character table, CR-to-XP table). CR_TO_XP (in rules/numbers.py) and
XP_THRESHOLDS_BY_LEVEL below are the two tables to revisit if these rules
are ever re-verified against a fresh printing/errata; everything else is
plumbing.

Usage:

    from combat.encounters.difficulty import evaluate_encounter

    result = evaluate_encounter(
        character_levels=[5, 5, 6, 6],
        monster_crs=["6", "3", "3"],
        ally_crs=["1"],
    )
    print(result.difficulty, result.net_xp, result.xp)
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from rules.numbers import cr_to_xp
from engine.creatures.combatants import BasicCombatantData, ExtendedCombatantData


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

    def scaled(self, factor: float) -> "PartyThresholds":
        """Every threshold times `factor`, rounded up (an encounter has to
        reach the whole scaled amount)."""
        return PartyThresholds(
            low=math.ceil(self.low * factor),
            moderate=math.ceil(self.moderate * factor),
            high=math.ceil(self.high * factor),
        )


# This repo's rule for a boss fight (the day's last or only fight, met with
# every resource left): its budgets are the DMG's times this. 1.5 because a
# fresh party can spend about three High fights' worth of resources in a day
# (the 2014 DMG's adventuring-day budget), but a fight lasts only a few
# rounds, so it can't spend them all on one.
BOSS_FIGHT_BUDGET_SCALE = 1.5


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
    and High, and Beyond High past the High budget."""

    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    BEYOND_HIGH = "Beyond High"


def classify_difficulty(xp: int, thresholds: PartyThresholds) -> Difficulty:
    """The lowest tier whose XP budget `xp` doesn't exceed. A 2024 budget is
    the most XP an encounter of that difficulty may cost, so XP on a budget
    is that tier and XP past it is the next one; past the High budget it is
    Beyond High."""
    if xp <= thresholds.low:
        return Difficulty.LOW
    if xp <= thresholds.moderate:
        return Difficulty.MODERATE
    if xp <= thresholds.high:
        return Difficulty.HIGH
    return Difficulty.BEYOND_HIGH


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

    @property
    def high_budget_ratio(self) -> float:
        """`net_xp` as a multiple of the party's High threshold: how far past
        High an encounter goes, which Beyond High doesn't say (1.5 for an
        encounter half again over High)."""
        return self.net_xp / self.thresholds.high

    @property
    def boss_thresholds(self) -> PartyThresholds:
        """The party's thresholds for a boss fight (this repo's rule,
        BOSS_FIGHT_BUDGET_SCALE)."""
        return self.thresholds.scaled(BOSS_FIGHT_BUDGET_SCALE)

    @property
    def boss_difficulty(self) -> Difficulty:
        """How hard the encounter is as a boss fight, against a party with
        all its resources: `net_xp` against `boss_thresholds`."""
        return classify_difficulty(self.net_xp, self.boss_thresholds)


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
    """`evaluate_encounter` for stat blocks (e.g. from content/monsters/cr_*/):
    reads each one's CR. Raises ValueError for a stat block without one."""
    return evaluate_encounter(
        character_levels,
        [combatant_cr(monster) for monster in monsters],
        [combatant_cr(ally) for ally in allies],
    )


def combatant_cr(combatant: BasicCombatantData) -> str:
    """A combatant's CR string. Every monster (`ExtendedCombatantData`) has
    one; a plain `BasicCombatantData` has none and raises ValueError."""
    if not isinstance(combatant, ExtendedCombatantData):
        raise ValueError(f"{combatant.combatant_type} is not a monster and has no CR")
    return combatant.cr
