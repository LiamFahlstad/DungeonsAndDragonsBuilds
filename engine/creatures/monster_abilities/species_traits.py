"""The traits a playable species gives every creature of it, NPCs included:
the same rules as a player's species traits (character_content/species),
written for a stat block in the third person.

A stat block never writes these itself. It declares its species with
ExtendedCombatantData's `species=CreatureSpecies(...)`, and gets the traits
(SpeciesGifts) as it's built. They don't count toward a homebrew monster's
ability limit, and a monster sheet labels each one "<Species> Trait".

`creature_name` and `use_article` name the creature as Multiattack does:
"Harat has ..." (use_article=False) or "The dwarf has ...". A stat block
counts uses per day, so a trait used "a number of times equal to your
Proficiency Bonus" is "(N/Day)", N being the monster's Proficiency Bonus
from its Challenge Rating. Each trait's name and text are written by the
class (MonsterAbility explains the pattern)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from rules.damage import DamageType
from rules.species import Species
from rules.dice import Dice
from combat_effects.combat_effect import CombatEffect, CombatHitPoints
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.standard_action import StandardAction
from combat_effects.standard_action_effects import take_actions
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.stat_block_text import subject


@dataclass(frozen=True)
class CreatureSpecies:
    """A stat block's playable species, and how its species traits' text
    names the creature: CreatureSpecies(Species.DWARF, "Harat",
    use_article=False)."""

    species: Species
    creature_name: str
    use_article: bool = True


@dataclass(kw_only=True, repr=False)
class SpeciesTrait(MonsterAbility, ABC):
    """A trait or bonus action every creature of its `species` has. A stat
    block never lists one itself: its `species=` adds them (species_gifts)."""

    creature_name: str = "creature"
    use_article: bool = True

    @property
    @abstractmethod
    def species(self) -> Species:
        """The species whose every creature has it."""

    @property
    def label(self) -> str:
        """ "Dwarf Trait": what the player's species trait is labelled."""
        return f"{self.species.value} Trait"

    def _subject(self) -> str:
        return subject(self.creature_name, self.use_article)


def _per_day_name(name: str, per_day: Optional[int]) -> str:
    """ "Stonecunning (2/Day)". Raises ValueError, naming the trait, for no
    uses: these traits are always limited."""
    if per_day is None:
        raise ValueError(f"{name} always has a per_day count")
    return f"{name} ({per_day}/Day)"


@dataclass(kw_only=True, repr=False)
class Darkvision(SpeciesTrait, ABC):
    """ "The X has Darkvision with a range of N feet." The stat block's
    darkvision_ft and senses text get the range too."""

    range_ft: int = 120
    # Written by the class, not passed in:
    name: str = field(init=False, default="Darkvision")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{self._subject()} has Darkvision with a range of {self.range_ft}" " feet."
        )


@dataclass(kw_only=True, repr=False)
class DwarfDarkvision(Darkvision):
    """The Dwarf's Darkvision (120 feet)."""

    @property
    def species(self) -> Species:
        return Species.DWARF


@dataclass(kw_only=True, repr=False)
class OrcDarkvision(Darkvision):
    """The Orc's Darkvision (120 feet)."""

    @property
    def species(self) -> Species:
        return Species.ORC


@dataclass(kw_only=True, repr=False)
class DwarvenResilience(SpeciesTrait):
    """Resistance to Poison damage (the stat block's damage_resistances get
    it too) and Advantage on saving throws to avoid or end the Poisoned
    condition, which the GM applies."""

    # Written by the class, not passed in:
    resistance: DamageType = field(init=False, default=DamageType.POISON)
    name: str = field(init=False, default="Dwarven Resilience")
    description: str = field(init=False)

    @property
    def species(self) -> Species:
        return Species.DWARF

    def __post_init__(self) -> None:
        self.description = (
            f"{self._subject()} has Resistance to {self.resistance.value}"
            " damage and Advantage on saving throws to avoid or end the"
            " Poisoned condition."
        )


@dataclass(kw_only=True, repr=False)
class DwarvenToughness(SpeciesTrait):
    """An extra Hit Point per Hit Die (the player's "for each level"), which
    the stat block's hp, max_hp and hp_formula get when it's built."""

    # Written by the class, not passed in:
    hit_points_per_hit_die: int = field(init=False, default=1)
    name: str = field(init=False, default="Dwarven Toughness")
    description: str = field(init=False)

    @property
    def species(self) -> Species:
        return Species.DWARF

    def __post_init__(self) -> None:
        self.description = (
            f"{self._subject()} has {self.hit_points_per_hit_die} extra Hit"
            " Point per Hit Die, already counted in the Hit Points above."
        )


@dataclass(kw_only=True, repr=False)
class Stonecunning(SpeciesTrait):
    """A bonus action: Tremorsense 60 feet for 10 minutes while on or
    touching stone, `proficiency_bonus` times a day."""

    proficiency_bonus: int = 2
    # Written by the class, not passed in:
    per_day: Optional[int] = field(init=False, default=None)
    name: str = field(init=False)
    description: str = field(init=False)

    @property
    def species(self) -> Species:
        return Species.DWARF

    def __post_init__(self) -> None:
        self.per_day = self.proficiency_bonus
        self.name = _per_day_name("Stonecunning", self.per_day)
        self.description = (
            f"{self._subject()} gains Tremorsense with a range of 60 feet for"
            " 10 minutes, usable only while on or touching a stone surface,"
            " natural or worked."
        )


@dataclass(kw_only=True, repr=False)
class AdrenalineRush(SpeciesTrait):
    """A bonus action: the Dash action and Temporary Hit Points equal to the
    Proficiency Bonus, `proficiency_bonus` times a day."""

    proficiency_bonus: int = 2
    # Written by the class, not passed in:
    per_day: Optional[int] = field(init=False, default=None)
    name: str = field(init=False)
    description: str = field(init=False)
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    @property
    def species(self) -> Species:
        return Species.ORC

    def __post_init__(self) -> None:
        self.per_day = self.proficiency_bonus
        self.name = _per_day_name("Adrenaline Rush", self.per_day)
        self.description = (
            f"{self._subject()} takes the Dash action and gains"
            f" {self.proficiency_bonus} Temporary Hit Points."
        )
        self.combat_effects = (
            take_actions(
                "Adrenaline Rush",
                StandardAction.DASH,
                temp_hp=CombatHitPoints(Dice(bonus=self.proficiency_bonus)),
            ),
        )


@dataclass(kw_only=True, repr=False)
class RelentlessEndurance(SpeciesTrait):
    """Once a day, drops to 1 Hit Point instead of 0 unless killed outright;
    the fight asks as the damage would drop it to 0."""

    # Written by the class, not passed in:
    per_day: Optional[int] = field(init=False, default=1)
    name: str = field(init=False)
    description: str = field(init=False)
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    @property
    def species(self) -> Species:
        return Species.ORC

    def __post_init__(self) -> None:
        self.name = _per_day_name("Relentless Endurance", self.per_day)
        self.description = (
            f"{self._subject()} drops to 1 Hit Point instead of 0 when reduced"
            " to 0 Hit Points but not killed outright."
        )
        self.combat_effects = (
            CombatEffect(
                name="Relentless Endurance",
                targets_self=True,
                trigger=CombatTrigger(TriggerEvent.DROPS_TO_ZERO),
                drops_to=1,
            ),
        )


@dataclass(frozen=True)
class SpeciesGifts:
    """Everything a species gives a stat block: its traits and bonus
    actions, and what they put in the stat block's fields (Darkvision,
    Resistances, extra Hit Points per Hit Die)."""

    traits: tuple[SpeciesTrait, ...]
    bonus_actions: tuple[SpeciesTrait, ...]
    darkvision_ft: Optional[int]
    resistances: tuple[DamageType, ...]
    hit_points_per_hit_die: int


def _dwarf_gifts(named: CreatureSpecies, proficiency_bonus: int) -> SpeciesGifts:
    darkvision = DwarfDarkvision(
        creature_name=named.creature_name, use_article=named.use_article
    )
    resilience = DwarvenResilience(
        creature_name=named.creature_name, use_article=named.use_article
    )
    toughness = DwarvenToughness(
        creature_name=named.creature_name, use_article=named.use_article
    )
    stonecunning = Stonecunning(
        creature_name=named.creature_name,
        use_article=named.use_article,
        proficiency_bonus=proficiency_bonus,
    )
    return SpeciesGifts(
        traits=(darkvision, resilience, toughness),
        bonus_actions=(stonecunning,),
        darkvision_ft=darkvision.range_ft,
        resistances=(resilience.resistance,),
        hit_points_per_hit_die=toughness.hit_points_per_hit_die,
    )


def _orc_gifts(named: CreatureSpecies, proficiency_bonus: int) -> SpeciesGifts:
    darkvision = OrcDarkvision(
        creature_name=named.creature_name, use_article=named.use_article
    )
    endurance = RelentlessEndurance(
        creature_name=named.creature_name, use_article=named.use_article
    )
    adrenaline_rush = AdrenalineRush(
        creature_name=named.creature_name,
        use_article=named.use_article,
        proficiency_bonus=proficiency_bonus,
    )
    return SpeciesGifts(
        traits=(darkvision, endurance),
        bonus_actions=(adrenaline_rush,),
        darkvision_ft=darkvision.range_ft,
        resistances=(),
        hit_points_per_hit_die=0,
    )


def species_gifts(named: CreatureSpecies, proficiency_bonus: int) -> SpeciesGifts:
    """What `named`'s species gives a creature whose Proficiency Bonus is
    `proficiency_bonus`. Raises ValueError for a species whose stat-block
    traits aren't written yet."""
    if named.species is Species.DWARF:
        return _dwarf_gifts(named, proficiency_bonus)
    if named.species is Species.ORC:
        return _orc_gifts(named, proficiency_bonus)
    raise ValueError(
        f"No stat-block traits are written for the {named.species.value} species"
        " yet (engine/creatures/monster_abilities/species_traits.py)"
    )
