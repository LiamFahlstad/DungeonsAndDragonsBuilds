"""Passive traits whose stat-block text is fixed apart from a few values.

`creature_name` is how the text names the monster, lowercase as stat blocks
write it ("sphinx", "young gold dragon"). Each trait's name and text are
written by the class (MonsterAbility explains the pattern)."""

from dataclasses import dataclass, field
from typing import Optional

from Core.Wording import joined
from Model.Creatures.MonsterAbilities.Base import MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    name_with_note,
    subject,
)


@dataclass(kw_only=True, repr=False)
class MagicResistance(MonsterAbility):
    """ "The X has Advantage on saving throws against spells and other magical
    effects." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Magic Resistance")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} has Advantage on saving throws"
            " against spells and other magical effects."
        )


@dataclass(kw_only=True, repr=False)
class LegendaryResistance(MonsterAbility):
    """Legendary Resistance (N/Day, or M/Day in Lair): "If the X fails a saving
    throw, it can choose to succeed instead." N is the `per_day` every ability
    takes, which the combat UI counts; here it defaults to 1 and can't be
    None. `flavor_note` is written after "instead", following a comma."""

    creature_name: str = "creature"
    lair_uses: Optional[int] = None
    flavor_note: str = ""
    per_day: Optional[int] = 1
    # Written by the class, not passed in:
    name: str = field(init=False)
    description: str = field(init=False)

    def __post_init__(self) -> None:
        if self.per_day is None:
            raise ValueError("Legendary Resistance always has a per_day count")
        lair = f", or {self.lair_uses}/Day in Lair" if self.lair_uses else ""
        self.name = f"Legendary Resistance ({self.per_day}/Day{lair})"
        flavor = f", {self.flavor_note}" if self.flavor_note else ""
        self.description = (
            f"If the {self.creature_name} fails a saving throw, it can choose to"
            f" succeed instead{flavor}."
        )


@dataclass(kw_only=True, repr=False)
class Regeneration(MonsterAbility):
    """ "The X regains N Hit Points at the start of each of its turns if it has
    at least 1 Hit Point." `exception_note` is a sentence after it ("If the
    troll takes Acid or Fire damage, ..."); `name_suffix` goes in parentheses
    after the name ("Slaad Only"). The whole text is its `at_turn_start`
    reminder."""

    creature_name: str = "creature"
    hp: int = 5
    exception_note: str = ""
    name_suffix: str = ""
    # Written by the class, not passed in:
    name: str = field(init=False)
    description: str = field(init=False)
    at_turn_start: str = field(init=False, default="")

    def __post_init__(self) -> None:
        self.name = name_with_note("Regeneration", self.name_suffix)
        self.description = joined(
            f"{subject(self.creature_name)} regains {self.hp} Hit Points at the"
            " start of each of its turns if it has at least 1 Hit Point.",
            self.exception_note,
        )
        self.at_turn_start = self.description


@dataclass(kw_only=True, repr=False)
class PackTactics(MonsterAbility):
    """Advantage on an attack roll when an ally that isn't Incapacitated is
    within 5 feet of the target. `name_suffix` goes in parentheses after the
    name ("Land and Water Only")."""

    creature_name: str = "creature"
    name_suffix: str = ""
    # Written by the class, not passed in:
    name: str = field(init=False)
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.name = name_with_note("Pack Tactics", self.name_suffix)
        self.description = (
            f"{subject(self.creature_name)} has Advantage on an attack roll"
            " against a creature if at least one of the"
            f" {self.creature_name}'s allies is within 5 feet of the creature"
            " and the ally doesn't have the Incapacitated condition."
        )


@dataclass(kw_only=True, repr=False)
class Amphibious(MonsterAbility):
    """ "The X can breathe air and water." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Amphibious")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = f"{subject(self.creature_name)} can breathe air and water."


@dataclass(kw_only=True, repr=False)
class SunlightSensitivity(MonsterAbility):
    """ "While in sunlight, the X has Disadvantage on ability checks and attack
    rolls." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Sunlight Sensitivity")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"While in sunlight, the {self.creature_name} has Disadvantage on"
            " ability checks and attack rolls."
        )


@dataclass(kw_only=True, repr=False)
class SpiderClimb(MonsterAbility):
    """ "The X can climb difficult surfaces, including along ceilings, without
    needing to make an ability check." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Spider Climb")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} can climb difficult surfaces,"
            " including along ceilings, without needing to make an ability"
            " check."
        )


@dataclass(kw_only=True, repr=False)
class Illumination(MonsterAbility):
    """ "The X sheds Bright Light in a N-foot radius and Dim Light for an
    additional M feet." `dim_radius_ft` is that additional M, beyond
    `radius_ft`."""

    creature_name: str = "creature"
    radius_ft: int = 10
    dim_radius_ft: int = 10
    # Written by the class, not passed in:
    name: str = field(init=False, default="Illumination")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} sheds Bright Light in a"
            f" {self.radius_ft}-foot radius and Dim Light for an additional"
            f" {self.dim_radius_ft} feet."
        )


@dataclass(kw_only=True, repr=False)
class SiegeMonster(MonsterAbility):
    """ "The X deals double damage to objects and structures." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Siege Monster")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} deals double damage to objects and"
            " structures."
        )


@dataclass(kw_only=True, repr=False)
class WebWalker(MonsterAbility):
    """ "The X ignores movement restrictions caused by webs, and the X knows the
    location of any other creature in contact with the same web."
    `knows_location=False` ends the sentence after "webs"."""

    creature_name: str = "creature"
    knows_location: bool = True
    # Written by the class, not passed in:
    name: str = field(init=False, default="Web Walker")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        knows = (
            f", and the {self.creature_name} knows the location of any other"
            " creature in contact with the same web"
            if self.knows_location
            else ""
        )
        self.description = (
            f"{subject(self.creature_name)} ignores movement restrictions caused"
            f" by webs{knows}."
        )


@dataclass(kw_only=True, repr=False)
class WaterBreathing(MonsterAbility):
    """ "The X can breathe only underwater." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Water Breathing")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = f"{subject(self.creature_name)} can breathe only underwater."


@dataclass(kw_only=True, repr=False)
class PrimalBond(MonsterAbility):
    """A primal companion's "Add your Proficiency Bonus to any ability check or
    saving throw the beast makes." Its text names no creature."""

    # Written by the class, not passed in:
    name: str = field(init=False, default="Primal Bond")
    description: str = field(
        init=False,
        default="Add your Proficiency Bonus to any ability check or saving throw"
        " the beast makes.",
    )


@dataclass(kw_only=True, repr=False)
class Flyby(MonsterAbility):
    """ "The X doesn't provoke Opportunity Attacks when it flies out of an
    enemy's reach." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Flyby")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} doesn't provoke Opportunity Attacks"
            " when it flies out of an enemy's reach."
        )


@dataclass(kw_only=True, repr=False)
class TinySwarm(MonsterAbility):
    """A swarm of Tiny creatures' Swarm trait: it shares spaces, moves through
    an opening large enough for one of them, and can't regain Hit Points or
    gain Temporary Hit Points. `creature_type` is the one creature its text
    names ("bat", "insect", "rat", "raven")."""

    creature_type: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Swarm")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            "The swarm can occupy another creature's space and vice versa, and"
            " the swarm can move through any opening large enough for a Tiny"
            f" {self.creature_type}. The swarm can't regain Hit Points or gain"
            " Temporary Hit Points."
        )
