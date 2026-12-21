"""The numbers the rules define, each named after its rule, and the few rules
that are plain formulas.

What belongs here: a number the engine or many features share (the level
range, the ability score cap, the spell save DC base). What doesn't: a number
that is one feature's own rule ("a Ring of Intellect gives +2", "Primal
Champion raises the maximum to 25") - that stays in the feature, where it's
read in context. Class tables (hit dice, starting gold, multiclass
prerequisites) live on CharacterClass in rules/classes.py.

Every value is from the 2024 Player's Handbook, except the monster tables
(XP and Proficiency Bonus by Challenge Rating), which are from the 2024
Dungeon Master's Guide and Monster Manual, and the carrying capacity in item
slots, which is this repo's house rule.
"""

from fractions import Fraction

from rules.abilities import Ability
from rules.dice import Die

# ── Levels ───────────────────────────────────────────────────────────────────

# A character's level, and their level in any one class, runs from 1 to 20.
MIN_LEVEL = 1
MAX_LEVEL = 20
ALL_LEVELS = range(MIN_LEVEL, MAX_LEVEL + 1)


def proficiency_bonus(character_level: int) -> int:
    """+2 at levels 1-4, rising by 1 every 4 levels, to +6 at 17-20."""
    return 2 + (character_level - 1) // 4


# The bonus at level 20. Used as the box-count ceiling for features whose
# uses scale with the proficiency bonus.
MAX_PROFICIENCY_BONUS = proficiency_bonus(MAX_LEVEL)


def levels_gained(count_at_level, from_level: int = MIN_LEVEL) -> list[int]:
    """For a count that grows with level (`count_at_level(level) -> int`), the
    level each unit of it is gained at, in order - e.g. the proficiency bonus
    gives [1, 1, 5, 9, 13, 17]. Used as FeatureUses.gained_at, the number
    printed under each use box. `from_level` is the level the feature itself
    is gained at: nothing is gained before it, so a level-3 feature scaling
    with the proficiency bonus gives [3, 3, 5, 9, 13, 17]."""
    gained: list[int] = []
    for level in range(from_level, MAX_LEVEL + 1):
        while len(gained) < count_at_level(level):
            gained.append(level)
    return gained


# The level each box of a proficiency-bonus-scaled feature is gained at.
PROFICIENCY_BONUS_GAINED_AT = levels_gained(proficiency_bonus)

# Expertise doubles the proficiency bonus.
EXPERTISE_MULTIPLIER = 2

# ── Ability scores ───────────────────────────────────────────────────────────


def ability_modifier(score: int) -> int:
    """(score - 10) / 2, rounded down: 10-11 is +0, 12-13 is +1, 8-9 is -1."""
    return (score - 10) // 2


# "To a maximum of 20": the cap on ability score increases from the
# background, feats and Ability Score Improvements.
MAX_ABILITY_SCORE = 20

# No ability score can ever exceed 30.
ABSOLUTE_MAX_ABILITY_SCORE = 30

# The modifier of a score of 30. Used as the box-count ceiling for features
# whose uses scale with an ability modifier.
MAX_ABILITY_MODIFIER = ability_modifier(ABSOLUTE_MAX_ABILITY_SCORE)

STANDARD_ARRAY = (15, 14, 13, 12, 10, 8)

POINT_BUY_BUDGET = 27
POINT_BUY_MIN_SCORE = 8
POINT_BUY_MAX_SCORE = 15


def point_buy_cost(score: int) -> int:
    """Points a score costs: 8 is free, each point up to 13 costs 1, and 14
    and 15 cost 2 each (8:0, 9:1, 10:2, 11:3, 12:4, 13:5, 14:7, 15:9)."""
    if score <= 13:
        return score - POINT_BUY_MIN_SCORE
    cost_of_13 = 13 - POINT_BUY_MIN_SCORE
    return cost_of_13 + 2 * (score - 13)


# Multiclassing needs a score of at least 13 in each prerequisite ability.
MULTICLASS_MIN_SCORE = 13

# ── Armor, spellcasting, equipment ───────────────────────────────────────────

# Without armor: AC 10 + Dexterity modifier.
UNARMORED_AC_BASE = 10

# Wearing armor without training gives Disadvantage on every D20 Test that
# involves Strength or Dexterity.
UNTRAINED_ARMOR_ABILITIES = (Ability.STRENGTH, Ability.DEXTERITY)

# A save DC = 8 + an ability modifier + Proficiency Bonus: the spell save DC,
# and every feature's, feat's or species trait's that sets one (save_dc).
SAVE_DC_BASE = 8


def save_dc(ability_modifier: int, proficiency_bonus: int) -> int:
    """The DC of a save something of a creature's forces: 8 + the
    modifier of the ability it uses + the creature's Proficiency Bonus."""
    return SAVE_DC_BASE + ability_modifier + proficiency_bonus


# A Concentration save's DC: half the damage taken, between these.
MIN_CONCENTRATION_DC = 10
MAX_CONCENTRATION_DC = 30


def concentration_save_dc(damage: int) -> int:
    """The DC of the Constitution save that keeps Concentration after taking
    `damage`: 10 or half the damage (rounded down), whichever is higher, up
    to 30."""
    return min(MAX_CONCENTRATION_DC, max(MIN_CONCENTRATION_DC, damage // 2))


# A creature can be attuned to at most three magic items at once.
MAX_ATTUNED_ITEMS = 3

# House rule: a person carries 3 + Strength modifier item slots, plus
# bonuses from containers and features.
CARRYING_CAPACITY_BASE_SLOTS = 3

# ── Combat ───────────────────────────────────────────────────────────────────

# A round, in which every combatant takes one turn, lasts about 6 seconds.
SECONDS_PER_ROUND = 6

# A creature has one Action and one Bonus Action on its turn, and one Reaction,
# which comes back at the start of its turn. Each is counted per round.
ACTIONS_PER_TURN = 1


def bloodied_hit_points(hit_point_maximum: int) -> int:
    """The most Hit Points a creature can have and be Bloodied: half its
    maximum or fewer, so 75 gives 37."""
    return hit_point_maximum // 2


# Exhaustion levels are cumulative; a creature dies at level 6.
MAX_EXHAUSTION_LEVEL = 6

# A creature's Initiative score, which a GM can use instead of rolling:
# 10 + its Initiative modifier.
INITIATIVE_SCORE_BASE = 10


def initiative_score(initiative_modifier: int) -> int:
    """10 + the Initiative modifier: +3 gives 13."""
    return INITIATIVE_SCORE_BASE + initiative_modifier


# ── Monsters ─────────────────────────────────────────────────────────────────

# The XP a monster is worth, by its Challenge Rating as stat blocks write it
# ("1/2", "7"). CR 0 is a flat 10 in the 2024 rules.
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


# The Legendary Action uses a legendary monster regains at the start of each
# of its turns. The stat blocks don't record it; nearly every legendary
# creature has 3 (some 4 in their lair).
LEGENDARY_ACTIONS_PER_ROUND = 3


def _known_cr(cr: str) -> str:
    """`cr` without surrounding spaces, once checked against CR_TO_XP, the
    one list of Challenge Ratings. Raises ValueError for any other."""
    key = str(cr).strip()
    if key not in CR_TO_XP:
        raise ValueError(f"Unrecognized challenge rating: {cr!r}")
    return key


def cr_to_xp(cr: str) -> int:
    """A monster's XP from its CR: "1/2" gives 100, "7" gives 2,900. Raises
    ValueError for a CR the table doesn't have."""
    return CR_TO_XP[_known_cr(cr)]


def monster_proficiency_bonus(cr: str) -> int:
    """A monster's Proficiency Bonus from its CR: +2 up to CR 4, rising by 1
    every 4 CR, to +9 at CR 29-30. Raises ValueError for a CR the XP table
    doesn't have."""
    challenge_rating = Fraction(_known_cr(cr))
    if challenge_rating < 1:
        return 2
    return 2 + (int(challenge_rating) - 1) // 4


# ── Psionic Energy Dice ──────────────────────────────────────────────────────

# The Psi Warrior and Soulknife Energy Dice tables are the same table, read by
# Fighter or Rogue level respectively: (from level, die size, number of dice).
_PSIONIC_ENERGY_DICE = (
    (17, Die.D12, 12),
    (13, Die.D10, 10),
    (11, Die.D10, 8),
    (9, Die.D8, 8),
    (5, Die.D8, 6),
    (3, Die.D6, 4),
)


def psionic_energy_dice(class_level: int) -> tuple[Die, int]:
    """(die size, number of dice) at a Psi Warrior or Soulknife class level."""
    for from_level, die, count in _PSIONIC_ENERGY_DICE:
        if class_level >= from_level:
            return die, count
    return Die.D6, 0


# The level each Psionic Energy Die box is gained at: [3, 3, 3, 3, 5, 5, ...].
PSIONIC_ENERGY_DICE_GAINED_AT = levels_gained(
    lambda level: psionic_energy_dice(level)[1]
)
