"""Passive traits with a fixed stat-block text."""

from typing import Optional, Unpack

from Model.Creatures.MonsterAbilities.Base import AbilityOptions, MonsterAbility


class MagicResistance(MonsterAbility):
    """A trait for the standard "Advantage on saving throws against spells
    and other magical effects" text. `creature_name` is the monster's
    lowercase self-reference (e.g. "sphinx"), matching stat-block convention."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Magic Resistance",
            f"The {creature_name} has Advantage on saving throws "
            f"against spells and other magical effects.",
            **options,
        )


class LegendaryResistance(MonsterAbility):
    """A trait for the standard Legendary Resistance text, with the
    "(N/Day, or M/Day in Lair)" name suffix built from the `per_day` every
    ability takes (1 when not given) and `lair_uses`."""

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
        per_day = options.setdefault("per_day", 1)
        lair_note = f", or {lair_uses}/Day in Lair" if lair_uses else ""
        tail = f", {flavor_note}" if flavor_note else ""
        super().__init__(
            f"Legendary Resistance ({per_day}/Day{lair_note})",
            f"If the {creature_name} fails a saving throw, "
            f"it can choose to succeed instead{tail}.",
            **options,
        )


class Regeneration(MonsterAbility):
    """A trait for the standard "regains N Hit Points at the start of each
    of its turns" text. `exception_note` covers riders like "If the troll
    takes Acid or Fire damage, this trait doesn't function on the troll's
    next turn." `name_suffix` covers qualifiers like "(Slaad Only)". Its
    whole text is its `at_turn_start` reminder."""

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
        exception = f" {exception_note}" if exception_note else ""
        text = (
            f"The {creature_name} regains {hp} Hit Points at the start of each"
            f" of its turns if it has at least 1 Hit Point.{exception}"
        )
        super().__init__(
            f"Regeneration ({name_suffix})" if name_suffix else "Regeneration",
            text,
            at_turn_start=text,
            # A caller's at_turn_start is a TypeError here (derived_options).
            **options,  # pyright: ignore[reportCallIssue]
        )


class PackTactics(MonsterAbility):
    """A trait for the standard Pack Tactics text (Advantage on an attack
    roll if an ally is adjacent to the target). `name_suffix` covers
    qualifiers like "(Land and Water Only)"."""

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
            f"Pack Tactics ({name_suffix})" if name_suffix else "Pack Tactics",
            f"The {creature_name} has Advantage on an attack roll against a "
            f"creature if at least one of the {creature_name}'s allies is "
            f"within 5 feet of the creature and the ally doesn't have the "
            f"Incapacitated condition.",
            **options,
        )


class Amphibious(MonsterAbility):
    """A trait for the standard "can breathe air and water" text."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Amphibious", f"The {creature_name} can breathe air and water.", **options
        )


class SunlightSensitivity(MonsterAbility):
    """A trait for the standard Sunlight Sensitivity text (Disadvantage on
    ability checks and attack rolls while in sunlight)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Sunlight Sensitivity",
            f"While in sunlight, the {creature_name} has Disadvantage "
            f"on ability checks and attack rolls.",
            **options,
        )


class SpiderClimb(MonsterAbility):
    """A trait for the standard Spider Climb text (climbing difficult
    surfaces, including ceilings, without an ability check)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Spider Climb",
            f"The {creature_name} can climb difficult surfaces, "
            f"including along ceilings, without needing to make an ability check.",
            **options,
        )


class Illumination(MonsterAbility):
    """A trait for the standard Illumination text (shedding Bright/Dim
    Light in a radius). `dim_radius_ft` is the extra Dim Light distance
    beyond `radius_ft`, matching the "an additional N feet" stat-block
    phrasing."""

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
            f"The {creature_name} sheds Bright Light in a {radius_ft}-foot "
            f"radius and Dim Light for an additional {dim_radius_ft} feet.",
            **options,
        )


class SiegeMonster(MonsterAbility):
    """A trait for the standard Siege Monster text (double damage to
    objects and structures)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Siege Monster",
            f"The {creature_name} deals double damage to objects and structures.",
            **options,
        )


class WebWalker(MonsterAbility):
    """A trait for the standard Web Walker text (ignoring web movement
    restrictions). Set `knows_location=False` for the shorter variant that
    omits the "knows the location of any other creature in contact with the
    same web" clause."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        knows_location: bool = True,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.knows_location = knows_location
        description = (
            f"The {creature_name} ignores movement restrictions caused by webs"
        )
        if knows_location:
            description += (
                f", and the {creature_name} knows the location of any "
                f"other creature in contact with the same web."
            )
        else:
            description += "."
        super().__init__("Web Walker", description, **options)


class WaterBreathing(MonsterAbility):
    """A trait for the standard "can breathe only underwater" text."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Water Breathing",
            f"The {creature_name} can breathe only underwater.",
            **options,
        )


class PrimalBond(MonsterAbility):
    """A trait for the standard Primal Bond text (add your Proficiency
    Bonus to the beast's ability checks/saving throws). Always phrased
    around "the beast" regardless of the specific creature, matching the
    5e source text verbatim -- no variable arguments."""

    def __init__(self, **options: Unpack[AbilityOptions]):
        super().__init__(
            "Primal Bond",
            "Add your Proficiency Bonus to any ability check or saving throw the beast makes.",
            **options,
        )


class Flyby(MonsterAbility):
    """A trait for the standard Flyby text (no Opportunity Attack when
    flying out of an enemy's reach)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Flyby",
            f"The {creature_name} doesn't provoke Opportunity Attacks "
            f"when it flies out of an enemy's reach.",
            **options,
        )


class TinySwarm(MonsterAbility):
    """A trait for the standard tiny-creature Swarm text (occupying another
    creature's space, moving through Tiny-sized openings, and losing the
    ability to regain Hit Points/gain Temporary Hit Points while at reduced
    strength). `creature_type` is the singular Tiny creature named in the
    "opening large enough for a Tiny X" clause (e.g. "bat", "insect",
    "rat", "raven")."""

    def __init__(
        self, *, creature_type: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_type = creature_type
        super().__init__(
            "Swarm",
            f"The swarm can occupy another creature's space and vice versa, "
            f"and the swarm can move through any opening large enough for a "
            f"Tiny {creature_type}. The swarm can't regain Hit Points "
            f"or gain Temporary Hit Points.",
            **options,
        )
