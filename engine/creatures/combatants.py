"""A creature's stat block and its starting combat state: BasicCombatantData
(hit points, AC, conditions, ...) and ExtendedCombatantData (the full monster
stat block). Shared by the monster catalog (content/monsters), summons and
wild shapes (content) and the combat engine."""

from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional

import attr

from rules.abilities import Ability, Skill
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.dice import Dice
from rules.numbers import monster_proficiency_bonus
from engine.creatures.monster_abilities import (
    CreatureSpecies,
    MonsterAbility,
    SpeciesGifts,
    SpeciesTrait,
    species_gifts,
)
from engine.creatures.monster_stat_text import read_senses


def _normalize_ability_keyed_dict(d: Optional[dict]) -> dict:
    """Allow `Ability` enum members as dict keys (e.g. `{Ability.STRENGTH: 10}`)
    alongside plain short-name strings (`{"STR": 10}`), collapsing both to
    short-name string keys — the form the rest of the combat pipeline expects.
    Any other key (e.g. "Str") raises, since stat blocks would silently read it
    as missing and show 10."""
    if not d:
        return {}
    valid = {ability.short_name for ability in Ability}
    normalized = {}
    for key, value in d.items():
        short = key.short_name if isinstance(key, Ability) else key
        if short not in valid:
            raise ValueError(
                f"Invalid ability key {key!r}; use an Ability member "
                f"(e.g. Ability.STRENGTH) or one of {sorted(valid)}"
            )
        normalized[short] = value
    return normalized


class MonsterType(str, Enum):
    ABERRATION = "Aberration"
    BEAST = "Beast"
    CELESTIAL = "Celestial"
    CONSTRUCT = "Construct"
    DRAGON = "Dragon"
    ELEMENTAL = "Elemental"
    FEY = "Fey"
    FIEND = "Fiend"
    GIANT = "Giant"
    HUMANOID = "Humanoid"
    MONSTROSITY = "Monstrosity"
    OOZE = "Ooze"
    PLANT = "Plant"
    UNDEAD = "Undead"


class Alignment(str, Enum):
    LAWFUL_GOOD = "Lawful Good"
    NEUTRAL_GOOD = "Neutral Good"
    CHAOTIC_GOOD = "Chaotic Good"
    LAWFUL_NEUTRAL = "Lawful Neutral"
    NEUTRAL = "Neutral"
    CHAOTIC_NEUTRAL = "Chaotic Neutral"
    LAWFUL_EVIL = "Lawful Evil"
    NEUTRAL_EVIL = "Neutral Evil"
    CHAOTIC_EVIL = "Chaotic Evil"
    UNALIGNED = "Unaligned"
    ANY_ALIGNMENT = "Any Alignment"


class Visibility(str, Enum):
    LIGHTLY_OBSCURED = "Lightly Obscured"
    HEAVILY_OBSCURED = "Heavily Obscured"
    INVISIBLE = "Invisible"
    DARKNESS = "Darkness"
    HALF_COVER = "Half Cover"
    THREE_QUARTERS_COVER = "Three-Quarters Cover"
    TOTAL_COVER = "Total Cover"

    @staticmethod
    def list_all():
        return [vis.value for vis in Visibility]


# A stdlib dataclass (not attrs) so the combat log's JSON encoder can
# dataclasses.asdict() it.
@dataclass
class DamageTypeEntry:
    """One resistance/immunity/vulnerability entry from a monster's stat block,
    e.g. "Bludgeoning, Piercing, and Slashing from Nonmagical Attacks" becomes
    DamageTypeEntry(damage_types=[BLUDGEONING, PIERCING, SLASHING], note="from Nonmagical Attacks").
    """

    damage_types: list[DamageType]
    note: str = ""


@attr.dataclass
class BasicCombatantData:
    combatant_type: str
    hp: int
    ac: int
    temp_hp: int
    conditions: list[Condition]
    spell_slots: Optional[dict[int, int]] = None
    ability_scores: Optional[dict[str, int]] = None
    saving_throws: Optional[dict[str, int]] = None
    max_hp: Optional[int] = None
    name: Optional[str] = None  # Optional custom name for the combatant
    create_name: Optional[str] = (
        None  # Instance name (display name), distinct from creature type
    )
    visibility_states: Optional[list[Visibility]] = None
    # Combatants with the same group share one initiative roll and one turn,
    # as a GM runs a pack of identical monsters (the encounters.py "group").
    initiative_group: Optional[str] = None
    # Kept off the players' screen until the GM reveals it, for one that joins
    # the fight later (the encounters.py "hidden_from_players").
    hidden_from_players: bool = False
    # The character name of the player whose feature or spell summons it (a
    # Drake Companion's Ranger), for a player's summon (combat/fight/summoning.py).
    summon_of: Optional[str] = None

    def __attrs_post_init__(self):
        if self.spell_slots is None:
            self.spell_slots = {}
        self.ability_scores = _normalize_ability_keyed_dict(self.ability_scores)
        self.saving_throws = _normalize_ability_keyed_dict(self.saving_throws)
        if self.max_hp is None:
            self.max_hp = self.hp
        if self.visibility_states is None:
            self.visibility_states = []

    def set_name(self, new_name: str):
        self.name = new_name

    def set_create_name(self, new_create_name: str):
        self.create_name = new_create_name


@attr.dataclass
class ExtendedCombatantData(BasicCombatantData):
    """Extended combatant data with additional monster stat block information."""

    # Every monster has a challenge rating ("1/4", "5"); keyword-only so it
    # can be required after the base class's defaulted fields.
    cr: str = attr.ib(kw_only=True)
    monster_type: Optional[MonsterType] = None
    monster_type_note: str = (
        ""  # e.g. "Metallic" or "Swarm of Tiny" -- subtype/swarm qualifier alongside monster_type
    )
    # A playable species (a dwarf or orc NPC): its species traits are added
    # as the stat block is built (_take_species_gifts).
    species: Optional[CreatureSpecies] = None
    alignment: Optional[Alignment] = None
    size: Optional[CreatureSize] = None
    ac_note: str = ""  # e.g. "natural armor"
    hp_formula: str = ""  # e.g. "8d10+8"
    initiative_bonus: Optional[int] = None  # None = DEX modifier
    speed_ground_ft: Optional[int] = None
    speed_fly_ft: Optional[int] = None
    speed_climb_ft: Optional[int] = None
    speed_special_rules: str = (
        ""  # e.g. "hover" or any speed text that doesn't fit the fields above
    )
    # The speeds and hovering the speed text states; that text is only shown.
    # engine/creatures/monster_stat_text.py reads it when a stat block is written.
    speed_swim_ft: Optional[int] = None
    speed_burrow_ft: Optional[int] = None
    hover: bool = False
    skills: Optional[dict[Skill, int]] = None
    damage_vulnerabilities: Optional[list[DamageTypeEntry]] = None
    damage_resistances: Optional[list[DamageTypeEntry]] = None
    damage_immunities: Optional[list[DamageTypeEntry]] = None
    # A str is a qualified immunity the enum can't express, e.g. the
    # Archmage's "Charmed (with Mind Blank)"; it's shown but never enforced.
    condition_immunities: Optional[list[Condition | str]] = None
    senses: str = ""  # shown; the fight reads the fields below
    darkvision_ft: Optional[int] = None
    blindsight_ft: Optional[int] = None
    blind_beyond: bool = False  # sees nothing beyond its Blindsight
    truesight_ft: Optional[int] = None
    tremorsense_ft: Optional[int] = None
    passive_perception: Optional[int] = None
    # What its Spellcasting states ("spell save DC 15", "+7 to hit with spell
    # attacks"); None where it states none.
    spell_save_dc: Optional[int] = None
    spell_attack_bonus: Optional[int] = None
    languages: str = ""
    description: str = ""  # freeform flavor text / notes about the monster
    traits: Optional[list[MonsterAbility]] = None  # special traits / passive abilities
    actions: Optional[list[MonsterAbility]] = None  # standard action entries
    bonus_actions: Optional[list[MonsterAbility]] = (
        None  # bonus actions (some monsters)
    )
    reactions: Optional[list[MonsterAbility]] = None  # reactions
    legendary_actions: Optional[list[MonsterAbility]] = None  # legendary actions
    legendary_resistances: int = 0  # count of legendary resistances
    lair_actions: Optional[list[MonsterAbility]] = None  # lair actions
    mythic_actions: Optional[list[MonsterAbility]] = (
        None  # mythic actions (some monsters)
    )
    # Makes Death Saving Throws at 0 HP like a player character (an important
    # NPC); otherwise the combatant dies at 0 HP.
    death_saves: bool = False

    def __attrs_post_init__(self):
        super().__attrs_post_init__()
        if self.skills is None:
            self.skills = {}
        if self.damage_vulnerabilities is None:
            self.damage_vulnerabilities = []
        if self.damage_resistances is None:
            self.damage_resistances = []
        if self.damage_immunities is None:
            self.damage_immunities = []
        if self.condition_immunities is None:
            self.condition_immunities = []
        for field in (
            "traits",
            "actions",
            "bonus_actions",
            "reactions",
            "legendary_actions",
            "lair_actions",
            "mythic_actions",
        ):
            if getattr(self, field) is None:
                setattr(self, field, [])
        if self.legendary_resistances is None:
            self.legendary_resistances = 0
        if self.species is not None:
            self._take_species_gifts(
                species_gifts(self.species, monster_proficiency_bonus(self.cr))
            )

    def _take_species_gifts(self, gifts: SpeciesGifts) -> None:
        """Adds what its species gives: the species traits and bonus actions
        after its own, the Darkvision (its field, and first in the senses
        text), the Resistances, and the extra Hit Points per Hit Die on top
        of the hp, max_hp and hp_formula it's written with. The stat block
        states none of these itself: one that does raises ValueError, so
        nothing is ever added twice."""
        self._refuse_written_species_gifts(gifts)
        self.traits = [*(self.traits or []), *gifts.traits]
        self.bonus_actions = [*(self.bonus_actions or []), *gifts.bonus_actions]
        if gifts.darkvision_ft is not None:
            self.darkvision_ft = gifts.darkvision_ft
            darkvision = f"Darkvision {gifts.darkvision_ft} ft."
            self.senses = ", ".join(part for part in (darkvision, self.senses) if part)
        if gifts.resistances:
            resistance = DamageTypeEntry(damage_types=list(gifts.resistances))
            self.damage_resistances = [*(self.damage_resistances or []), resistance]
        if gifts.hit_points_per_hit_die:
            formula = Dice.parse(self.hp_formula)
            extra = gifts.hit_points_per_hit_die * formula.dice_count
            self.hp_formula = str(formula + extra)
            self.hp += extra
            assert self.max_hp is not None  # BasicCombatantData sets it
            self.max_hp += extra

    def _refuse_written_species_gifts(self, gifts: SpeciesGifts) -> None:
        """Raises ValueError, naming the stat block and the field, if it
        writes something its species gives itself."""
        problems = []
        sections = (self.traits, self.actions, self.bonus_actions, self.reactions)
        if any(isinstance(a, SpeciesTrait) for s in sections for a in s or []):
            problems.append("writes a species trait in its own abilities")
        has_darkvision = "darkvision_ft" in read_senses(self.senses)
        if gifts.darkvision_ft is not None and (self.darkvision_ft or has_darkvision):
            problems.append("writes Darkvision in darkvision_ft or senses")
        resisted = {t for e in self.damage_resistances or [] for t in e.damage_types}
        for damage_type in sorted(resisted & set(gifts.resistances)):
            problems.append(f"writes {damage_type.value} in damage_resistances")
        if gifts.hit_points_per_hit_die and not self.hp_formula:
            problems.append("has no hp_formula to count its Hit Dice from")
        if problems:
            raise ValueError(
                f"{self.combatant_type}'s species gives its Darkvision,"
                f" Resistances, Hit Points and species traits, but it"
                f" {'; '.join(problems)}"
            )


# A stat block class from the monster catalog, built with no arguments
# (BrownBear()) - what a Druid's known Wild Shape forms are.
CreatureForm = Callable[[], ExtendedCombatantData]
