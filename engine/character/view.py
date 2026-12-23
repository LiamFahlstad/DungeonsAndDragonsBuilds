"""CharacterView: everything the Model's parts, formulas and content may read
from a character (Notes/done/engine-simplification-plan.md, section 2b).

Parts and content name this instead of Character, so they never import the
class that holds them. A bonus "equal to your Wisdom modifier" is a Formula,
evaluated against the finished character when it's read (see
engine/ledger/bonuses.py); a feature's description reads its numbers the same way.
Character satisfies it structurally; LedgerWriter - the write-only record
apply() gets - deliberately does not, so a formula can never read a stat in the
middle of evaluation.

Keep CharacterView minimal: answers and sources only, never a part. A new
member is a new thing every formula and description may depend on - add one
only when content reads it. The source reads (base scores, base speed, class
levels, fixed spell slots) are what the parts' resolvers need, since no part
holds a copy of a source.
"""

from typing import Callable, Optional, Protocol, TypeVar

from rules.abilities import Ability, Skill
from rules.armor import ArmorType
from rules.classes import CharacterClass
from rules.weapons import WeaponDamageRolls, WeaponTraits
from engine.character.class_levels import ClassLevels

T = TypeVar("T")


class CharacterView(Protocol):
    # ── Sources ──────────────────────────────────────────────────────────

    @property
    def class_levels(self) -> ClassLevels: ...

    @property
    def fixed_spell_slots(self) -> dict[int, int]: ...

    def get_base_ability_score(self, ability: Ability) -> int: ...

    @property
    def base_speed(self) -> int: ...

    # ── Answers ──────────────────────────────────────────────────────────

    @property
    def character_level(self) -> int: ...

    def get_class_level(self, character_class: CharacterClass) -> int: ...

    def get_proficiency_bonus(self) -> int: ...

    def get_own_ability_score(self, ability: Ability) -> int: ...

    def get_ability_modifier(self, ability: Ability) -> int: ...

    def get_strength_modifier(self) -> int: ...

    def get_dexterity_modifier(self) -> int: ...

    def get_constitution_modifier(self) -> int: ...

    def get_intelligence_modifier(self) -> int: ...

    def get_wisdom_modifier(self) -> int: ...

    def get_charisma_modifier(self) -> int: ...

    def get_saving_throw_modifier(self, ability: Ability) -> int: ...

    def is_proficient_in_skill(self, skill: Skill) -> bool: ...

    def get_skill_ability(self, skill: Skill) -> Ability: ...

    @property
    def is_wearing_armor(self) -> bool: ...

    @property
    def worn_armor_type(self) -> Optional[ArmorType]: ...

    @property
    def is_wielding_shield(self) -> bool: ...

    @property
    def has_shield_training(self) -> bool: ...

    def has_untrained_armor_disadvantage(self, ability: Ability) -> bool: ...

    def has_feature(self, feature_type: type) -> bool: ...

    def get_features_by_type(self, feature_type: type[T]) -> list[T]:
        """The features of `feature_type` granted plainly (not as an
        extension): how a class's feature reads one a subclass grants (Wild
        Shape reads Circle Forms) without importing the subclass."""
        ...

    # ── Weapons ──────────────────────────────────────────────────────────

    def is_proficient_with_weapon(self, weapon: WeaponTraits) -> bool: ...

    def get_weapon_attack_bonuses(
        self, weapon: WeaponTraits
    ) -> list[tuple[int, str]]: ...

    def get_weapon_damage_bonuses(
        self, weapon: WeaponTraits
    ) -> list[tuple[int, str]]: ...

    def get_weapon_damage_dice(
        self, weapon: WeaponTraits
    ) -> list[tuple[WeaponDamageRolls, Ability, str]]: ...

    def unarmed_strike_dc(self) -> Optional[int]: ...

    # ── Spellcasting ─────────────────────────────────────────────────────

    def calculate_difficulty_class(self) -> int: ...

    def calculate_difficulty_class_for_ability(self, ability: Ability) -> int: ...

    def calculate_attack_bonus_for_ability(self, ability: Ability) -> int: ...


# A value that depends on other stats, worked out when it's read.
Formula = Callable[[CharacterView], int]

# A bonus: a flat number, or a Formula worked out when it's read.
Value = int | Formula
