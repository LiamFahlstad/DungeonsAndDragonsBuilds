from abc import ABC, abstractmethod
from typing import Final, Iterable, NamedTuple, Optional
from rules import odds
from rules.abilities import Ability
from rules.dice import DiceRollCondition
from engine.features.improvements import CharacterImprovement
from engine.items.item import ItemImprovement, Item, ItemCategory
from engine.character.view import CharacterView
from rules.weapons import (
    WeaponMastery,
    WeaponProficiency,
    WeaponProperty,
    WeaponTraits,
    WeaponType,
    WeaponDamageRolls,
    WeaponDamageTypes,
    weapon_matches_proficiency,
)
from engine.features.extra_damage import ExtraDamage

HIT_TABLE_ACS: Final = range(10, 26)
"""The Armor Classes every hit-chance table on the sheet covers (a weapon
card's "Hit % by AC" and the spell attack table), so they line up."""

HIT_TABLE_ROLL_MODES: Final = (
    DiceRollCondition.NEUTRAL,
    DiceRollCondition.ADVANTAGE,
    DiceRollCondition.DISADVANTAGE,
)
"""The rows of a hit-chance table, in the order the sheet lists them."""


def hit_probabilities(
    attack_bonus: int,
    condition: DiceRollCondition = DiceRollCondition.NEUTRAL,
) -> list[tuple[int, float]]:
    """The chance a d20 attack roll with `attack_bonus` hits each AC in
    HIT_TABLE_ACS, as (AC, probability) pairs."""
    return [
        (
            ac,
            odds.probability_of_success(
                difficulty_class=ac,
                die=odds.Die.D20,
                condition=condition,
                bonus=attack_bonus,
            ),
        )
        for ac in HIT_TABLE_ACS
    ]


class BonusPart(NamedTuple):
    """One part of a weapon's attack or damage roll bonus. A `from_stats`
    part (ability modifier, proficiency bonus) comes from the wielder's
    stats and is written by name ("Dex Mod"); any other part is a flat
    bonus written as its value and source ("2 (Archery Fighting Style)")."""

    value: int
    label: str
    from_stats: bool = False


class AbstractWeapon(Item, ABC):
    """Abstract base class for weapons. Weapons are wearable items: their
    improvements only apply while worn/wielded (is_wearing).

    Two independent ways to attach behavior to a weapon:
    - `improvements=[...]` (list[CharacterImprovement], defined in engine.features.improvements):
      character-affecting effects, applied to the wielder's stat block while
      worn - e.g. FlameTongueSword granting +1 Strength, the same mechanism
      RingOfIntellect uses in content.items.gear.
    - `weapon_improvements=[...]` (list[ItemImprovement], defined below and in
      engine.features.improvements): typically a WeaponImprovement - a
      weapon-only effect that modifies the weapon itself (damage die/type,
      properties, attack/damage bonuses, ...), not applicable to any other
      item type - but also accepts the generic ItemImprovements (Reskin,
      SetItemName, ...). See the WeaponImprovement showcase further down."""

    # Required fields every base_stats() must set; declared here (with no
    # class-level value) purely so static type checkers know they exist.
    name: str
    ability: Ability
    properties: list[WeaponProperty]
    weapon_type: WeaponType
    damage_type: WeaponDamageTypes
    damage_roll: WeaponDamageRolls

    # The weapon's own kind, for the few a proficiency names on its own
    # (Scimitar, Longbow, Shortbow). Magic versions subclass those, so
    # they inherit it.
    kind: Optional[WeaponProficiency] = None
    is_unarmed_strike = False

    # Carrying capacity slots (house rule, see rules/numbers.py): a weapon with
    # the Heavy property is bulky and takes two; any other weapon takes one.
    _SLOTS = 1
    _HEAVY_SLOTS = 2

    def __init__(
        self,
        player_is_proficient: bool = False,
        player_has_mastery: bool = False,
        attack_roll_bonuses: Optional[list[tuple[int, str]]] = None,
        ability: Optional[Ability] = None,
        is_wearing: bool = True,
        category: ItemCategory = ItemCategory.WEAPON,
        slots: Optional[int] = None,
        improvements: Optional[list[CharacterImprovement]] = None,
        weapon_improvements: "Optional[list[ItemImprovement[AbstractWeapon]]]" = None,
    ):
        # Item first, with the defaults every item has; base_stats() and the
        # improvements below then overwrite whatever they set, and the slots
        # (which depend on the finished properties) come last.
        super().__init__(
            name=type(self).__name__,
            category=category,
            improvements=improvements,
            is_homebrew=False,
            is_wearing=is_wearing,
        )
        self.player_is_proficient = player_is_proficient
        self.player_has_mastery = player_has_mastery
        self.attack_roll_bonuses = (
            attack_roll_bonuses if attack_roll_bonuses is not None else []
        )
        self.damage_roll_bonuses: list[tuple[int, str]] = []

        # Ability/attack-roll/damage-bonus overrides live outside base_stats()
        # entirely: they're read directly by the bonus-calculation methods
        # below rather than composed into a weapon field.
        self._ability_override: Optional[Ability] = ability
        self._attack_roll_override: Optional[int] = None
        self._damage_bonus_override: Optional[int] = None

        # Defaults for the weapon fields a concrete weapon's base_stats() may
        # leave unset; required fields (name, ability, properties,
        # weapon_type, damage_type, damage_roll) have no default and must
        # always be set.
        self.mastery: Optional[WeaponMastery] = None
        self.extra_damage: list[ExtraDamage] = []

        self.base_stats()

        for weapon_improvement in weapon_improvements or []:
            self.add_weapon_improvement(weapon_improvement)
        self.setup_improvements()

        self.slots = (
            slots
            if slots is not None
            else (
                self._HEAVY_SLOTS
                if WeaponProperty.HEAVY in self.properties
                else self._SLOTS
            )
        )

    @abstractmethod
    def base_stats(self) -> None:
        """Set this weapon's base (pre-improvement) attributes directly
        (self.name, self.ability, self.properties, ...). Called once during
        __init__, before any improvement is applied."""
        raise NotImplementedError("Subclasses must implement base_stats().")

    def add_weapon_improvement(
        self, weapon_improvement: "ItemImprovement[AbstractWeapon]"
    ) -> None:
        """Attach an ItemImprovement to this weapon - typically a
        WeaponImprovement (a weapon-only improvement: damage die/type,
        properties, attack/damage bonuses, ...), but also accepts the
        generic ones (Reskin, SetItemName, ...) since those apply to any
        item. Named for clarity alongside add_character_improvement(),
        which attaches an effect on the wielder instead."""
        self.add_improvement(weapon_improvement)

    def _calculate_ability_modifier_bonus(
        self, character: CharacterView
    ) -> tuple[int, str]:
        if self._ability_override is not None:
            ability = self._ability_override
            return character.get_ability_modifier(ability), ability.value
        alternative = self._alternative_damage_die(character)
        if alternative is not None:
            # Its ability is the one this weapon attacks with too (a Monk's
            # Dexterous Attacks).
            ability = alternative[1]
            return character.get_ability_modifier(ability), ability.value

        abilities_to_consider = {self.ability}

        if WeaponProperty.FINESSE in self.properties:
            abilities_to_consider.add(Ability.STRENGTH)
            abilities_to_consider.add(Ability.DEXTERITY)

        # Ties (e.g. equal Strength/Dexterity on a Finesse weapon) keep the
        # first ability in Ability declaration order - iterating a set of
        # Ability members directly would pick arbitrarily, since Ability
        # inherits str and str hashing is randomized per process.
        order = list(Ability)
        best_ability_modifier = -9999
        best_ability = None
        for ability in sorted(abilities_to_consider, key=order.index):
            ability_modifier = character.get_ability_modifier(ability)
            if ability_modifier > best_ability_modifier:
                best_ability_modifier = ability_modifier
                best_ability = ability.value

        if best_ability is None:
            raise ValueError("No valid ability found for weapon damage calculation.")

        return best_ability_modifier, best_ability

    def attack_ability_modifier(self, character: CharacterView) -> int:
        """The ability modifier the wielder makes this weapon's attack rolls
        with (the better of Strength and Dexterity for a Finesse weapon):
        what Topple's DC and Graze's damage are made of."""
        return self._calculate_ability_modifier_bonus(character)[0]

    def calculate_ability_modifier_bonus(self, character: CharacterView) -> str:
        ability_modifier, ability = self._calculate_ability_modifier_bonus(character)
        return f"{ability_modifier} (ability mod: {ability})"

    @property
    def traits(self) -> WeaponTraits:
        """The facts proficiency rules and wielder bonuses check."""
        return WeaponTraits(
            weapon_type=self.weapon_type,
            properties=frozenset(self.properties),
            kind=self.kind,
            is_unarmed_strike=self.is_unarmed_strike,
        )

    def is_proficient(self, character: CharacterView) -> bool:
        """Whether the wielder is proficient with this weapon: an explicit
        player_is_proficient override (e.g. Unarmed Strike), or any weapon
        proficiency recorded on the stat block - worked out on read, so it
        doesn't matter when the proficiency or the weapon was added."""
        return self.player_is_proficient or character.is_proficient_with_weapon(
            self.traits
        )

    def has_mastery(self, weapon_masteries: "list[AbstractWeapon]") -> bool:
        """Whether the wielder can use this weapon's mastery property: an
        explicit player_has_mastery, or a chosen Weapon Mastery of the same
        kind of weapon. A magic weapon is a weapon of its kind (Halfling's
        Trick is a Shortsword), so a Shortsword mastery covers it. Worked out
        on read, so the weapon is never changed."""
        return self.player_has_mastery or any(
            isinstance(self, type(mastery)) for mastery in weapon_masteries
        )

    def attack_roll_condition(self, character: CharacterView) -> DiceRollCondition:
        """Disadvantage when the attack uses Strength or Dexterity while
        wearing armor the wielder lacks training with (2024 PHB)."""
        _, ability_name = self._calculate_ability_modifier_bonus(character)
        if character.has_untrained_armor_disadvantage(Ability(ability_name)):
            return DiceRollCondition.DISADVANTAGE
        return DiceRollCondition.NEUTRAL

    def _calculate_proficiency_damage_bonus(self, character: CharacterView) -> int:
        if self.is_proficient(character):
            proficiency_bonus = character.get_proficiency_bonus()
            return proficiency_bonus
        return 0

    def calculate_proficiency_damage_bonus(self, character: CharacterView) -> str:
        proficiency_bonus = self._calculate_proficiency_damage_bonus(character)
        if proficiency_bonus > 0:
            return f"{proficiency_bonus} (Proficient)"
        return "0 (Not Proficient)"

    def get_attack_roll_bonuses(
        self, character: CharacterView
    ) -> list[tuple[int, str]]:
        """This weapon's own attack roll bonuses (e.g. a +1 weapon), then the
        wielder's that apply to it (e.g. the Archery fighting style) - those
        are recorded on the stat block, never written into the weapon."""
        return self.attack_roll_bonuses + character.get_weapon_attack_bonuses(
            self.traits
        )

    def get_damage_roll_bonuses(
        self, character: CharacterView
    ) -> list[tuple[int, str]]:
        """Damage roll counterpart of get_attack_roll_bonuses."""
        return self.damage_roll_bonuses + character.get_weapon_damage_bonuses(
            self.traits
        )

    def calculate_total_attack_roll_bonus(self, character: CharacterView) -> str:
        if self._attack_roll_override is not None:
            return f"{self._attack_roll_override:+} (fixed)"
        attack_roll_bonus = self.calculate_ability_modifier_bonus(character)
        attack_roll_bonus += f" + {self.calculate_proficiency_damage_bonus(character)}"
        for _, bonus in self.get_attack_roll_bonuses(character):
            attack_roll_bonus += f" + {bonus}"
        return attack_roll_bonus

    @staticmethod
    def _bonus_source(value: int, label: str) -> str:
        """The source named in a bonus label - "Archery Fighting Style" out
        of "2 (Archery Fighting Style)" - or the whole label when it isn't
        in that "<value> (<source>)" shape."""
        prefix = f"{value} ("
        if label.startswith(prefix) and label.endswith(")"):
            return label[len(prefix) : -1]
        return label

    def _ability_modifier_part(self, character: CharacterView) -> BonusPart:
        modifier, ability_name = self._calculate_ability_modifier_bonus(character)
        short_name = Ability(ability_name).short_name.title()
        return BonusPart(modifier, f"{short_name} Mod", from_stats=True)

    def get_attack_roll_breakdown(self, character: CharacterView) -> list[BonusPart]:
        """Each part of the attack roll bonus: ability modifier, proficiency
        bonus (when proficient), then every flat bonus. A fixed override is
        its single part. Sums to calculate_total_attack_roll_bonus_int."""
        if self._attack_roll_override is not None:
            return [BonusPart(self._attack_roll_override, "fixed")]
        parts = [self._ability_modifier_part(character)]
        proficiency_bonus = self._calculate_proficiency_damage_bonus(character)
        if proficiency_bonus:
            parts.append(
                BonusPart(proficiency_bonus, "Proficiency Bonus", from_stats=True)
            )
        parts += [
            BonusPart(bonus, self._bonus_source(bonus, label))
            for bonus, label in self.get_attack_roll_bonuses(character)
        ]
        return parts

    def _alternative_damage_die(
        self, character: CharacterView
    ) -> Optional[tuple[WeaponDamageRolls, Ability, str]]:
        """The wielder's alternative damage (e.g. Tavern Brawler's 1d4 +
        Strength) with the highest average die, if that die is at least this
        weapon's own (a Monk's d6 Spear still gets Dexterity) - else None,
        and the weapon's normal damage stands. Worked out on read, so it
        doesn't matter what set the weapon's die or when."""
        best = None
        best_average = _average_roll(self.damage_roll)
        for alternative in character.get_weapon_damage_dice(self.traits):
            average = _average_roll(alternative[0])
            if average > best_average or (best is None and average == best_average):
                best, best_average = alternative, average
        return best

    def get_damage_roll(self, character: CharacterView) -> WeaponDamageRolls:
        """The damage die this wielder rolls: the weapon's own, or a better
        alternative die the wielder brings (see _alternative_damage_die)."""
        alternative = self._alternative_damage_die(character)
        return alternative[0] if alternative is not None else self.damage_roll

    def get_damage_roll_breakdown(self, character: CharacterView) -> list[BonusPart]:
        """Each part of the flat bonus added to the damage die: ability
        modifier, then every flat bonus. A fixed override is its single
        part. Sums to calculate_damage_bonus_int."""
        if self._damage_bonus_override is not None:
            return [BonusPart(self._damage_bonus_override, "fixed")]
        alternative = self._alternative_damage_die(character)
        if alternative is not None:
            ability = alternative[1]
            parts = [
                BonusPart(
                    character.get_ability_modifier(ability),
                    f"{ability.short_name.title()} Mod",
                    from_stats=True,
                )
            ]
        else:
            parts = [self._ability_modifier_part(character)]
        parts += [
            BonusPart(bonus, self._bonus_source(bonus, label))
            for bonus, label in self.get_damage_roll_bonuses(character)
        ]
        return parts

    def calculate_total_attack_roll_bonus_int(self, character: CharacterView) -> int:
        return sum(part.value for part in self.get_attack_roll_breakdown(character))

    def calculate_damage_bonus_int(self, character: CharacterView) -> int:
        """Flat bonus added to the damage die (ability modifier by default,
        or a fixed override), plus any additive damage-roll bonuses."""
        return sum(part.value for part in self.get_damage_roll_breakdown(character))

    def get_description(self, character: CharacterView) -> Optional[str]:
        # Weapons render as weapon cards (sheets/weapon_cards.py), not
        # as feature cards.
        return None

    def calculate_hit_probabilities(
        self,
        character: CharacterView,
        condition: odds.DiceRollCondition = odds.DiceRollCondition.NEUTRAL,
    ) -> list[tuple[int, float]]:
        """Return hit probability for each AC in HIT_TABLE_ACS."""
        return hit_probabilities(
            self.calculate_total_attack_roll_bonus_int(character), condition
        )


def _average_roll(damage_roll: WeaponDamageRolls) -> float:
    return damage_roll.value.average


def is_proficient_with(
    weapon: AbstractWeapon,
    proficiencies: Iterable[WeaponProficiency],
) -> bool:
    traits = weapon.traits
    return any(weapon_matches_proficiency(traits, p) for p in proficiencies)
