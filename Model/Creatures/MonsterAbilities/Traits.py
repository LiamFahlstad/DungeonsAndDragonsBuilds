"""Passive traits whose stat-block text is fixed apart from a few values.

`creature_name` is how the text names the monster, lowercase as stat blocks
write it ("sphinx", "young gold dragon")."""

from typing import Optional, Unpack

from Model.Creatures.MonsterAbilities.Base import AbilityOptions, MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    name_with_note,
    subject,
    then,
)


class MagicResistance(MonsterAbility):
    """ "The X has Advantage on saving throws against spells and other magical
    effects." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Magic Resistance",
            f"{subject(creature_name)} has Advantage on saving throws against"
            " spells and other magical effects.",
            **options,
        )


class LegendaryResistance(MonsterAbility):
    """Legendary Resistance (N/Day, or M/Day in Lair): "If the X fails a saving
    throw, it can choose to succeed instead." N is the `per_day` every ability
    takes (1 when not given), which the combat UI counts. `flavor_note` is
    written after "instead", following a comma."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        lair_uses: Optional[int] = None,
        flavor_note: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.lair_uses = lair_uses
        self.flavor_note = flavor_note
        # Legendary Resistance always has a count: 1 when none is given.
        per_day = options["per_day"] = options.get("per_day") or 1
        lair = f", or {lair_uses}/Day in Lair" if lair_uses else ""
        tail = f", {flavor_note}" if flavor_note else ""
        super().__init__(
            f"Legendary Resistance ({per_day}/Day{lair})",
            f"If the {creature_name} fails a saving throw, it can choose to"
            f" succeed instead{tail}.",
            **options,
        )


class Regeneration(MonsterAbility):
    """ "The X regains N Hit Points at the start of each of its turns if it has
    at least 1 Hit Point." `exception_note` is a sentence after it ("If the
    troll takes Acid or Fire damage, ..."); `name_suffix` goes in parentheses
    after the name ("Slaad Only"). The whole text is its `at_turn_start`
    reminder."""

    derived_options = frozenset({"at_turn_start"})

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        hp: int = 5,
        exception_note: str = "",
        name_suffix: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.hp = hp
        self.exception_note = exception_note
        self.name_suffix = name_suffix
        text = (
            f"{subject(creature_name)} regains {hp} Hit Points at the start of"
            f" each of its turns if it has at least 1 Hit Point."
            f"{then(exception_note)}"
        )
        super().__init__(
            name_with_note("Regeneration", name_suffix),
            text,
            at_turn_start=text,
            # A caller's at_turn_start is a TypeError here (derived_options).
            **options,  # pyright: ignore[reportCallIssue]
        )


class PackTactics(MonsterAbility):
    """Advantage on an attack roll when an ally that isn't Incapacitated is
    within 5 feet of the target. `name_suffix` goes in parentheses after the
    name ("Land and Water Only")."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        name_suffix: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.name_suffix = name_suffix
        super().__init__(
            name_with_note("Pack Tactics", name_suffix),
            f"{subject(creature_name)} has Advantage on an attack roll against a"
            f" creature if at least one of the {creature_name}'s allies is within"
            " 5 feet of the creature and the ally doesn't have the Incapacitated"
            " condition.",
            **options,
        )


class Amphibious(MonsterAbility):
    """ "The X can breathe air and water." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Amphibious",
            f"{subject(creature_name)} can breathe air and water.",
            **options,
        )


class SunlightSensitivity(MonsterAbility):
    """ "While in sunlight, the X has Disadvantage on ability checks and attack
    rolls." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Sunlight Sensitivity",
            f"While in sunlight, the {creature_name} has Disadvantage on ability"
            " checks and attack rolls.",
            **options,
        )


class SpiderClimb(MonsterAbility):
    """ "The X can climb difficult surfaces, including along ceilings, without
    needing to make an ability check." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Spider Climb",
            f"{subject(creature_name)} can climb difficult surfaces, including"
            " along ceilings, without needing to make an ability check.",
            **options,
        )


class Illumination(MonsterAbility):
    """ "The X sheds Bright Light in a N-foot radius and Dim Light for an
    additional M feet." `dim_radius_ft` is that additional M, beyond
    `radius_ft`."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        radius_ft: int = 10,
        dim_radius_ft: int = 10,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.radius_ft = radius_ft
        self.dim_radius_ft = dim_radius_ft
        super().__init__(
            "Illumination",
            f"{subject(creature_name)} sheds Bright Light in a {radius_ft}-foot"
            f" radius and Dim Light for an additional {dim_radius_ft} feet.",
            **options,
        )


class SiegeMonster(MonsterAbility):
    """ "The X deals double damage to objects and structures." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Siege Monster",
            f"{subject(creature_name)} deals double damage to objects and"
            " structures.",
            **options,
        )


class WebWalker(MonsterAbility):
    """ "The X ignores movement restrictions caused by webs, and the X knows the
    location of any other creature in contact with the same web."
    `knows_location=False` ends the sentence after "webs"."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        knows_location: bool = True,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.knows_location = knows_location
        knows = (
            f", and the {creature_name} knows the location of any other creature"
            " in contact with the same web"
            if knows_location
            else ""
        )
        super().__init__(
            "Web Walker",
            f"{subject(creature_name)} ignores movement restrictions caused by"
            f" webs{knows}.",
            **options,
        )


class WaterBreathing(MonsterAbility):
    """ "The X can breathe only underwater." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Water Breathing",
            f"{subject(creature_name)} can breathe only underwater.",
            **options,
        )


class PrimalBond(MonsterAbility):
    """A primal companion's "Add your Proficiency Bonus to any ability check or
    saving throw the beast makes." Its text names no creature."""

    def __init__(self, **options: Unpack[AbilityOptions]):
        super().__init__(
            "Primal Bond",
            "Add your Proficiency Bonus to any ability check or saving throw the"
            " beast makes.",
            **options,
        )


class Flyby(MonsterAbility):
    """ "The X doesn't provoke Opportunity Attacks when it flies out of an
    enemy's reach." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Flyby",
            f"{subject(creature_name)} doesn't provoke Opportunity Attacks when it"
            " flies out of an enemy's reach.",
            **options,
        )


class TinySwarm(MonsterAbility):
    """A swarm of Tiny creatures' Swarm trait: it shares spaces, moves through
    an opening large enough for one of them, and can't regain Hit Points or
    gain Temporary Hit Points. `creature_type` is the one creature its text
    names ("bat", "insect", "rat", "raven")."""

    def __init__(
        self, *, creature_type: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_type = creature_type
        super().__init__(
            "Swarm",
            "The swarm can occupy another creature's space and vice versa, and"
            " the swarm can move through any opening large enough for a Tiny"
            f" {creature_type}. The swarm can't regain Hit Points or gain"
            " Temporary Hit Points.",
            **options,
        )
