"""A creature's stat-block abilities (traits, actions, reactions, ...): the
free-form MonsterAbility and the structured subclasses that build the
standard 5e stat-block sentence from fields (MeleeAttack, SavingThrowEffect,
...). Shared by the monster catalog (Combat/Monsters), companions and wild
shapes (CharacterContent) and the combat engine."""

import dataclasses
import typing
from dataclasses import dataclass as dataclass_decorator
from dataclasses import field
from enum import Enum
from typing import Any, Optional

from Core.Definitions import Ability, DamageType, Die
from Core.Dice import Dice
from Model.Content.CombatArea import CombatArea
from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    RepeatSave,
)


@dataclass_decorator
class MonsterAbility:
    """A single ability (trait, action, etc.) from a monster's stat block.

    `combat_effects` says what using it does in a fight, for the combat UI's
    Custom Effect picker and the turn column's buttons: one CombatEffect
    (Model/Content/CombatEffect.py) per way to use it, each a row of its own,
    the first its attack or save, then any applied as it hits (a condition
    its hit gives in a sentence of its own, a save its hit forces). The fight
    never reads the description (Notes/explicit-attributes-plan.md, Phase
    4.3): empty means nothing to apply (Multiattack). generate_monsters.py
    writes them from the standard stat-block sentences ("Melee Attack Roll:
    +5 ... Hit: 7 (1d8 + 3) Slashing damage";
    Combat/Fight/monster_effect_text.py). A hand-written stat block or a
    structured subclass below sets them by hand, also where the text says
    more than the reader would (an old-style "must succeed on a DC 11 Wisdom
    saving throw or ...", healing from a pool, a badge, a condition the text
    only gives sometimes) or for an ability with several uses (a cleric's
    Life Domain Magic: Cure Wounds, Bless, ...). An attack's effect says
    its reach and range (CombatEffect.reach_ft, range_ft, long_range_ft),
    which a structured attack below has as fields of its own instead.
    tests/test_monster_effect_text.py fails for an ability whose text has a
    roll and no effects, or an attack whose reach and range aren't its
    text's.

    The fields after it are what the combat UI acts on, so it never reads
    them back out of the text (Notes/explicit-attributes-plan.md, Phase 4.2).
    generate_monsters.py fills them from the text
    (Model/Creatures/MonsterAbilityText.py); a hand-written stat block sets
    them by hand. The name keeps its "(Recharge 5-6)" or "(2/Day)" for
    display:
    - `recharge`: the lowest d6 that brings it back (5 for "Recharge 5-6");
    - `per_day`: its uses per day ("2/Day");
    - `legendary_cost`: the legendary actions it costs ("Costs 2 Actions");
    - `at_turn_start`: a trait's sentence saying what it does at the start
      of the monster's turn, which the turn column reminds of;
    - `casts`: the spells it casts (MonsterCast), each a picker row;
    - `uses_ability`: the name of the other ability it makes or uses, when
      that is its whole point ("The dragon makes one Rend attack"), without that
      ability's "(Recharge ...)"; `moves_first` if it moves before."""

    name: str
    description: str
    combat_effects: tuple[CombatEffect, ...] = field(default=(), kw_only=True)
    recharge: Optional[int] = field(default=None, kw_only=True)
    per_day: Optional[int] = field(default=None, kw_only=True)
    legendary_cost: int = field(default=1, kw_only=True)
    at_turn_start: str = field(default="", kw_only=True)
    casts: tuple["MonsterCast", ...] = field(default=(), kw_only=True)
    uses_ability: str = field(default="", kw_only=True)
    moves_first: bool = field(default=False, kw_only=True)

    def to_dict(self) -> dict[str, Any]:
        """The ability as a saved combat log writes it: `type`, its class's
        name, which from_dict reads it back as; its fields, but those every
        ability has for the combat UI (recharge, per_day, ...) only where
        they aren't at their defaults, so a log reads as it did before they
        were fields; its combat effects by CombatEffect.to_dict, left out
        when it has none or builds them from its fields (AttackAbility)."""
        data: dict[str, Any] = {"type": type(self).__name__}
        for f in dataclasses.fields(self):
            value = getattr(self, f.name)
            if f.name == "combat_effects":
                continue
            if f.name in _ABILITY_DEFAULTS and value == _ABILITY_DEFAULTS[f.name]:
                continue
            data[f.name] = _plain(value)
        if self.combat_effects and not builds_its_effects(self):
            data["combat_effects"] = [e.to_dict() for e in self.combat_effects]
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MonsterAbility":
        """The ability to_dict wrote, as the class its `type` names. A log
        from before abilities had a `type` gives the one structured class
        whose fields its keys are (a MeleeAttack's attack_bonus, reach_ft,
        ...), else a plain MonsterAbility of its name, description and the
        fields every ability has: what the fight reads of it either way."""
        data = _with_damage(data)
        kind = _logged_type(data)
        hints = typing.get_type_hints(kind)
        return kind(
            **{
                f.name: _decoded(f.name, hints[f.name], data[f.name])
                for f in dataclasses.fields(kind)
                if f.init and f.name in data
            }
        )


def builds_its_effects(ability: MonsterAbility) -> bool:
    """Whether `ability`'s class builds its combat effects from its fields
    (an AttackAbility), so none are passed in or logged."""
    (effects,) = [f for f in dataclasses.fields(ability) if f.name == "combat_effects"]
    return not effects.init


@dataclass_decorator(frozen=True)
class MonsterCast:
    """A spell a MonsterAbility casts: its name as the spell list has it,
    the level it's cast at when the text says ("level 3 version"), and its
    uses per day when its Spellcasting gives them ("2/Day each: ..."); None
    for at will, or as often as the ability is used."""

    spell: str
    level: Optional[int] = None
    per_day: Optional[int] = None


# The fields every ability has for the combat UI, at their defaults: what
# to_dict leaves out.
_ABILITY_DEFAULTS = {
    f.name: f.default
    for f in dataclasses.fields(MonsterAbility)
    if f.name not in ("name", "description", "combat_effects")
}

_BASE_FIELDS = {f.name for f in dataclasses.fields(MonsterAbility)}


def _ability_types() -> dict[str, type[MonsterAbility]]:
    """MonsterAbility and every class under it, by name."""
    found: dict[str, type[MonsterAbility]] = {}
    todo: list[type[MonsterAbility]] = [MonsterAbility]
    while todo:
        kind = todo.pop()
        found[kind.__name__] = kind
        todo += kind.__subclasses__()
    return found


def _logged_type(data: dict[str, Any]) -> type[MonsterAbility]:
    """The class a logged ability is (MonsterAbility.from_dict): the one its
    `type` names, else the one with the fewest own fields that has all its
    keys (a log from before `type`, which wrote every field a structured
    ability had then; a field added since, like an AttackAbility's
    `hit_notes`, isn't in it), else MonsterAbility. Several classes have
    the same fields (only `creature_name`): one of those is read as a plain
    MonsterAbility, its name and description as logged."""
    kinds = _ability_types()
    named = kinds.get(data.get("type", ""))
    if named is not None:
        return named
    keys = data.keys() - _BASE_FIELDS - {"type"}
    holding = [kind for kind in kinds.values() if keys and keys <= _own_fields(kind)]
    if not holding:
        return MonsterAbility
    fewest = min(len(_own_fields(kind)) for kind in holding)
    matches = [kind for kind in holding if len(_own_fields(kind)) == fewest]
    return matches[0] if len(matches) == 1 else MonsterAbility


# An attack's damage as its fields were before `damage` (dice_count,
# dice_type, ...): what a log from then holds.
_OLD_DAMAGE_KEYS = (
    "dice_count",
    "dice_type",
    "damage_bonus",
    "damage_type",
    "secondary_dice_count",
    "secondary_dice_type",
    "secondary_damage_bonus",
    "secondary_damage_type",
)


def _with_damage(data: dict[str, Any]) -> dict[str, Any]:
    """A logged attack's data with its damage as `damage`, the way to_dict
    writes it, when it was logged with the old fields (dice_count, ...).
    Any other data as it is: a SavingThrowEffect's dice_count is its own."""
    if "attack_bonus" not in data or "dice_count" not in data or "damage" in data:
        return data
    damage = [
        {
            "dice": str(
                Dice(data["dice_count"], Die(data["dice_type"]), data["damage_bonus"])
            ),
            "damage_type": data["damage_type"],
        }
    ]
    if data.get("secondary_dice_count") and data.get("secondary_damage_type"):
        secondary = Dice(
            data["secondary_dice_count"],
            Die(data["secondary_dice_type"]),
            data.get("secondary_damage_bonus", 0),
        )
        damage.append(
            {"dice": str(secondary), "damage_type": data["secondary_damage_type"]}
        )
    kept = {k: v for k, v in data.items() if k not in _OLD_DAMAGE_KEYS}
    return {**kept, "damage": damage}


def _own_fields(kind: type[MonsterAbility]) -> set[str]:
    return {f.name for f in dataclasses.fields(kind)} - _BASE_FIELDS


def _plain(value: Any) -> Any:
    """A field's value as JSON holds it: an enum's value, a MonsterCast's
    fields, an effect's or a condition's as CombatEffect.to_dict writes
    them."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, MonsterCast):
        return dataclasses.asdict(value)
    if isinstance(value, CombatEffect):
        return value.to_dict()
    if isinstance(value, CombatCondition):
        return CombatEffect(conditions=(value,)).to_dict()["conditions"][0]
    if isinstance(value, CombatDamage):
        return CombatEffect(damage=(value,)).to_dict()["damage"][0]
    if isinstance(value, (CombatArea, RepeatSave)):
        return value.to_dict()
    if isinstance(value, tuple):
        return [_plain(v) for v in value]
    return value


# A structured ability's fields that hold what a CombatEffect field does, by
# that field's name: read back as CombatEffect.from_dict reads it.
_EFFECT_FIELDS = {
    "hit_conditions": "conditions",
    "failure_conditions": "conditions",
    "damage": "damage",
    "area": "area",
    "repeat_save": "repeat_save",
}


def _decoded(name: str, hint: Any, value: Any) -> Any:
    """A logged field's value as the field holds it (from_dict)."""
    if name in ("combat_effects", "extra_effects"):
        return tuple(CombatEffect.from_dict(e) for e in value)
    if name in _EFFECT_FIELDS:
        effect_field = _EFFECT_FIELDS[name]
        # Only a save's effect can repeat its save.
        save = {"roll": "save", "save_ability": "Strength"}
        context = save if effect_field == "repeat_save" else {}
        effect = CombatEffect.from_dict({**context, effect_field: value})
        return getattr(effect, effect_field)
    if name in ("hit_notes", "save_notes"):
        return tuple(value)
    if name == "casts":
        return tuple(MonsterCast(**cast) for cast in value)
    if value is None:
        return None
    for kind in (hint, *typing.get_args(hint)):
        if isinstance(kind, type) and issubclass(kind, Enum):
            return kind(value)
    return value


def stated_reach_and_range(
    ability: MonsterAbility,
) -> tuple[Optional[int], Optional[int], Optional[int]] | None:
    """(reach_ft, range_ft, long_range_ft) of an ability's attack, a None for
    each it doesn't have: its first attack effect's fields
    (CombatEffect.reach_ft, ...: Notes/explicit-attributes-plan.md, Phase
    4.5; a structured attack's effect has its own fields'). None for one
    that states neither a reach nor a range."""
    for effect in ability.combat_effects:
        if effect.roll != EffectRoll.ATTACK:
            continue
        if effect.reach_ft is not None or effect.range_ft is not None:
            return effect.reach_ft, effect.range_ft, effect.long_range_ft
    return None


@dataclass_decorator
class AttackAbility(MonsterAbility):
    """A structured attack (MeleeAttack, RangedAttack, MeleeOrRangedAttack),
    whose fields state each number once and build both what it says and what
    it does (Notes/monster-ability-effects-plan.md):
    - `description`: the stat-block sentence ("Melee Attack Roll: +5, reach
      5 ft. Hit: 7 (1d8 + 3) Slashing damage."), then `additional_ruling`;
    - `combat_effects`: attack_effect(), its attack row, then
      `extra_effects`.
    Neither is passed in. `damage` is what its hit deals, each with its
    type, as its attack row has it: `(CombatDamage("2d6 + 4",
    DamageType.BLUDGEONING), CombatDamage("1d6", DamageType.FIRE))` is "11
    (2d6 + 4) Bludgeoning damage plus 3 (1d6) Fire damage". What the fields
    can't say is added: `hit_conditions`, a condition its hit gives, on the
    attack row; `hit_notes`, that row's notes (a rider the picker can't
    apply); and `extra_effects`, rows after it (a condition or save its hit
    brings, with its CombatTrigger, or a variant of the attack)."""

    attack_bonus: int = 0
    damage: tuple[CombatDamage, ...] = field(kw_only=True)
    additional_ruling: str = ""
    hit_conditions: tuple[CombatCondition, ...] = field(default=(), kw_only=True)
    hit_notes: tuple[str, ...] = field(default=(), kw_only=True)
    extra_effects: tuple[CombatEffect, ...] = field(default=(), kw_only=True)
    description: str = field(init=False, default="")
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    def __post_init__(self):
        self.damage = tuple(self.damage)
        if not self.damage:
            raise ValueError(f"{self.name}: an attack's hit deals some damage")
        parts = []
        for roll in self.damage:
            if roll.damage_type is None:
                raise ValueError(f"{self.name}: each damage needs its damage_type")
            parts.append(
                f"{_stat_block_dice(roll.dice)} {roll.damage_type.value} damage"
            )
        ruling = f" {self.additional_ruling}" if self.additional_ruling else ""
        self.description = f"{self._roll_text()} Hit: {' plus '.join(parts)}.{ruling}"
        self.combat_effects = (self.attack_effect(), *self.extra_effects)

    def attack_effect(self) -> CombatEffect:
        """Its attack row, all from its fields."""
        reach, normal, far = self._distances()
        return CombatEffect(
            roll=EffectRoll.ATTACK,
            attack_bonus=self.attack_bonus,
            damage=self.damage,
            conditions=self.hit_conditions,
            notes=self.hit_notes,
            reach_ft=reach,
            range_ft=normal,
            long_range_ft=far,
        )

    def _roll_text(self) -> str:
        """The sentence's start, up to "Hit:" ("Melee Attack Roll: +5, reach
        5 ft.")."""
        raise NotImplementedError

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        """(reach_ft, range_ft, long_range_ft), a None for each it lacks."""
        raise NotImplementedError


def _stat_block_dice(dice: Dice) -> str:
    """A damage entry as a stat block writes it, its average rounded down
    and then its dice: "7 (1d10 + 2)"."""
    return f"{dice.stat_block_average} ({dice})"


def _range_text(range_ft: int, long_range_ft: Optional[int]) -> str:
    """ "30 ft." or "80/320 ft." """
    if long_range_ft:
        return f"{range_ft}/{long_range_ft} ft."
    return f"{range_ft} ft."


@dataclass_decorator
class MeleeAttack(AttackAbility):
    """A standard melee attack action (AttackAbility)."""

    reach_ft: int = 5

    def _roll_text(self) -> str:
        return f"Melee Attack Roll: +{self.attack_bonus}, reach {self.reach_ft} ft."

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, None, None


@dataclass_decorator
class RangedAttack(AttackAbility):
    """A standard ranged attack action (AttackAbility): thrown weapons, bows,
    ranged spell-like attacks."""

    range_ft: int = 30
    long_range_ft: Optional[int] = None

    def _roll_text(self) -> str:
        return (
            f"Ranged Attack Roll: +{self.attack_bonus}, range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return None, self.range_ft, self.long_range_ft


@dataclass_decorator
class SavingThrowEffect(MonsterAbility):
    """A saving-throw-based effect (breath weapons, gazes, other area
    effects) whose fields state each number once and build both what it
    says and what it does (Notes/monster-ability-effects-plan.md, Q2), as
    an AttackAbility does:
    - `description`: the stat-block sentence "<Ability> Saving Throw: DC N,
      <target>. Failure: ... Success: ...";
    - `combat_effects`: save_effect(), its one row.
    Neither is passed in.

    `damage` is what a failure deals, each with its type ("10 (3d6) Fire
    damage"), then `failure_effect`'s text after a comma; with no damage,
    `failure_effect` is the whole Failure text. `half_on_success` writes
    "Success: Half damage." ("Half damage only." when the failure says more
    than its damage); any other success is `success_effect`'s text. `dc` is
    prose instead of a number when the stat block doesn't fix one, e.g. a
    summon's "equals your spell save DC": its row then takes its source's.
    What the fields can't say is added: `failure_conditions` (the
    conditions a failure gives), `save_notes` (the row's notes), `area` and
    `repeat_save` (as CombatEffect has them)."""

    ability: Ability = Ability.DEXTERITY
    dc: int | str = 10
    target: str = ""
    damage: tuple[CombatDamage, ...] = field(default=(), kw_only=True)
    half_on_success: bool = field(default=False, kw_only=True)
    failure_effect: str = ""
    success_effect: str = ""
    extra_ruling: str = ""
    failure_conditions: tuple[CombatCondition, ...] = field(default=(), kw_only=True)
    save_notes: tuple[str, ...] = field(default=(), kw_only=True)
    area: Optional[CombatArea] = field(default=None, kw_only=True)
    repeat_save: bool | RepeatSave = field(default=False, kw_only=True)
    description: str = field(init=False, default="")
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    def __post_init__(self):
        self.damage = tuple(self.damage)
        if self.half_on_success and (self.success_effect or not self.damage):
            raise ValueError(
                f"{self.name}: half_on_success writes its Success text, of its damage"
            )
        sentences = [f"{self.ability.value} Saving Throw: DC {self.dc}, {self.target}."]
        if self.damage:
            failure_text = " plus ".join(
                f"{_stat_block_dice(roll.dice)} {_damage_type(self.name, roll).value} damage"
                for roll in self.damage
            )
            if self.failure_effect:
                failure_text += f", {self.failure_effect}"
            failure_text += "."
        else:
            failure_text = self.failure_effect
        sentences.append(f"Failure: {failure_text}")
        if self.half_on_success:
            only = " only" if self.failure_effect else ""
            sentences.append(f"Success: Half damage{only}.")
        elif self.success_effect:
            sentences.append(f"Success: {self.success_effect}")
        if self.extra_ruling:
            sentences.append(self.extra_ruling)
        self.description = " ".join(sentences)
        self.combat_effects = (self.save_effect(),)

    def save_effect(self) -> CombatEffect:
        """Its save row, all from its fields."""
        return CombatEffect(
            roll=EffectRoll.SAVE,
            save_ability=self.ability,
            dc=self.dc if isinstance(self.dc, int) else None,
            half_on_success=self.half_on_success,
            repeat_save=self.repeat_save,
            damage=self.damage,
            conditions=self.failure_conditions,
            notes=self.save_notes,
            area=self.area,
        )


def _damage_type(name: str, roll: CombatDamage) -> DamageType:
    """The type a stat block's damage entry names; a ValueError naming the
    ability when it has none."""
    if roll.damage_type is None:
        raise ValueError(f"{name}: each damage needs its damage_type")
    return roll.damage_type


@dataclass_decorator
class MagicResistance(MonsterAbility):
    """A trait for the standard "Advantage on saving throws against spells
    and other magical effects" text. `creature_name` is the monster's
    lowercase self-reference (e.g. "sphinx"), matching stat-block convention."""

    name: str = field(init=False, default="")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.name = "Magic Resistance"
        self.description = (
            f"The {self.creature_name} has Advantage on saving throws "
            f"against spells and other magical effects."
        )


@dataclass_decorator
class LegendaryResistance(MonsterAbility):
    """A trait for the standard Legendary Resistance text, with the
    "(N/Day, or M/Day in Lair)" name suffix built from `uses`/`lair_uses`."""

    name: str = field(init=False, default="")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    uses: int = 1
    lair_uses: Optional[int] = None
    flavor_note: str = ""

    def __post_init__(self):
        lair_note = f", or {self.lair_uses}/Day in Lair" if self.lair_uses else ""
        self.name = f"Legendary Resistance ({self.uses}/Day{lair_note})"
        tail = f", {self.flavor_note}" if self.flavor_note else ""
        self.description = (
            f"If the {self.creature_name} fails a saving throw, "
            f"it can choose to succeed instead{tail}."
        )


@dataclass_decorator
class Regeneration(MonsterAbility):
    """A trait for the standard "regains N Hit Points at the start of each
    of its turns" text. `exception_note` covers riders like "If the troll
    takes Acid or Fire damage, this trait doesn't function on the troll's
    next turn." `name_suffix` covers qualifiers like "(Slaad Only)"."""

    name: str = field(init=False, default="")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    hp: int = 5
    exception_note: str = ""
    name_suffix: str = ""

    def __post_init__(self):
        self.name = (
            f"Regeneration ({self.name_suffix})" if self.name_suffix else "Regeneration"
        )
        exception = f" {self.exception_note}" if self.exception_note else ""
        self.description = (
            f"The {self.creature_name} regains {self.hp} Hit Points at the "
            f"start of each of its turns if it has at least 1 Hit Point.{exception}"
        )
        # The turn column's reminder as its turn starts, as a generated stat
        # block's Regeneration has (plan step 9.5).
        if not self.at_turn_start:
            self.at_turn_start = self.description


@dataclass_decorator
class PackTactics(MonsterAbility):
    """A trait for the standard Pack Tactics text (Advantage on an attack
    roll if an ally is adjacent to the target). `name_suffix` covers
    qualifiers like "(Land and Water Only)"."""

    name: str = field(init=False, default="")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    name_suffix: str = ""

    def __post_init__(self):
        self.name = (
            f"Pack Tactics ({self.name_suffix})" if self.name_suffix else "Pack Tactics"
        )
        self.description = (
            f"The {self.creature_name} has Advantage on an attack roll against a "
            f"creature if at least one of the {self.creature_name}'s allies is "
            f"within 5 feet of the creature and the ally doesn't have the "
            f"Incapacitated condition."
        )


@dataclass_decorator
class Amphibious(MonsterAbility):
    """A trait for the standard "can breathe air and water" text."""

    name: str = field(init=False, default="Amphibious")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = f"The {self.creature_name} can breathe air and water."


@dataclass_decorator
class SunlightSensitivity(MonsterAbility):
    """A trait for the standard Sunlight Sensitivity text (Disadvantage on
    ability checks and attack rolls while in sunlight)."""

    name: str = field(init=False, default="Sunlight Sensitivity")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = (
            f"While in sunlight, the {self.creature_name} has Disadvantage "
            f"on ability checks and attack rolls."
        )


@dataclass_decorator
class Rampage(MonsterAbility):
    """A bonus action for the standard Rampage text (a free move + extra
    attack after bloodying a creature). Set `uses_per_day` for a limited
    variant (e.g. `1` -> "Rampage (1/Day)"); leave None for an at-will one."""

    name: str = field(init=False, default="")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    attack_name: str = "Bite"
    uses_per_day: Optional[int] = None

    def __post_init__(self):
        self.name = (
            f"Rampage ({self.uses_per_day}/Day)" if self.uses_per_day else "Rampage"
        )
        self.description = (
            f"Immediately after dealing damage to a creature that is "
            f"already Bloodied, the {self.creature_name} moves up to half "
            f"its Speed, and it makes one {self.attack_name} attack."
        )


@dataclass_decorator
class NimbleEscape(MonsterAbility):
    """A bonus action for the standard Nimble Escape text (Disengage or
    Hide as a bonus action)."""

    name: str = field(init=False, default="Nimble Escape")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} takes the Disengage or Hide action."
        )


@dataclass_decorator
class Multiattack(MonsterAbility):
    """An action for the standard Multiattack text. `attacks_text` is the
    free-text clause that follows "The <creature> makes " (e.g. "two Rend
    attacks" or "two attacks, using Scimitar and Pistol in any
    combination"); the wide variety of real stat-block phrasing here doesn't
    template further without becoming lossy. `extra_ruling` covers a
    trailing rider sentence like "It can replace one attack with a Bite
    attack." Only fits monsters whose Multiattack sentence actually starts
    with "The <creature> makes ..." -- ones phrased around a different verb
    (e.g. "The zombie uses Eye Rays twice.") should stay a plain
    MonsterAbility instead of being forced into this shape. Set
    `use_article=False` for a proper-name monster whose stat block omits
    "The" (e.g. "Garron makes two Surgeon's Maul attacks." rather than
    "The Garron makes...") -- pass the exact display name as `creature_name`
    in that case."""

    name: str = field(init=False, default="Multiattack")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    attacks_text: str = ""
    extra_ruling: str = ""
    use_article: bool = True

    def __post_init__(self):
        article = "The " if self.use_article else ""
        ruling = f" {self.extra_ruling}" if self.extra_ruling else ""
        self.description = (
            f"{article}{self.creature_name} makes {self.attacks_text}.{ruling}"
        )


@dataclass_decorator
class SpiderClimb(MonsterAbility):
    """A trait for the standard Spider Climb text (climbing difficult
    surfaces, including ceilings, without an ability check)."""

    name: str = field(init=False, default="Spider Climb")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} can climb difficult surfaces, "
            f"including along ceilings, without needing to make an ability check."
        )


@dataclass_decorator
class Illumination(MonsterAbility):
    """A trait for the standard Illumination text (shedding Bright/Dim
    Light in a radius). `dim_radius_ft` is the extra Dim Light distance
    beyond `radius_ft`, matching the "an additional N feet" stat-block
    phrasing."""

    name: str = field(init=False, default="Illumination")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    radius_ft: int = 10
    dim_radius_ft: int = 10

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} sheds Bright Light in a {self.radius_ft}-foot "
            f"radius and Dim Light for an additional {self.dim_radius_ft} feet."
        )


@dataclass_decorator
class SiegeMonster(MonsterAbility):
    """A trait for the standard Siege Monster text (double damage to
    objects and structures)."""

    name: str = field(init=False, default="Siege Monster")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} deals double damage to objects and structures."
        )


@dataclass_decorator
class Pounce(MonsterAbility):
    """A legendary action for the standard Pounce text (a free half-Speed
    move plus one attack, with no Bloodied trigger -- unlike Rampage).
    `attack_name` defaults to "Rend", matching every stat block that uses
    this trait in the current corpus."""

    name: str = field(init=False, default="Pounce")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    attack_name: str = "Rend"

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} moves up to half its Speed, and it "
            f"makes one {self.attack_name} attack."
        )


@dataclass_decorator
class WebWalker(MonsterAbility):
    """A trait for the standard Web Walker text (ignoring web movement
    restrictions). Set `knows_location=False` for the shorter variant that
    omits the "knows the location of any other creature in contact with the
    same web" clause."""

    name: str = field(init=False, default="Web Walker")
    description: str = field(init=False, default="")
    creature_name: str = "creature"
    knows_location: bool = True

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} ignores movement restrictions caused by webs"
        )
        if self.knows_location:
            self.description += (
                f", and the {self.creature_name} knows the location of any "
                f"other creature in contact with the same web."
            )
        else:
            self.description += "."


@dataclass_decorator
class WaterBreathing(MonsterAbility):
    """A trait for the standard "can breathe only underwater" text."""

    name: str = field(init=False, default="Water Breathing")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = f"The {self.creature_name} can breathe only underwater."


@dataclass_decorator
class PrimalBond(MonsterAbility):
    """A trait for the standard Primal Bond text (add your Proficiency
    Bonus to the beast's ability checks/saving throws). Always phrased
    around "the beast" regardless of the specific creature, matching the
    5e source text verbatim -- no variable fields."""

    name: str = field(init=False, default="Primal Bond")
    description: str = field(
        init=False,
        default="Add your Proficiency Bonus to any ability check or saving throw the beast makes.",
    )


@dataclass_decorator
class Flyby(MonsterAbility):
    """A trait for the standard Flyby text (no Opportunity Attack when
    flying out of an enemy's reach)."""

    name: str = field(init=False, default="Flyby")
    description: str = field(init=False, default="")
    creature_name: str = "creature"

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} doesn't provoke Opportunity Attacks "
            f"when it flies out of an enemy's reach."
        )


@dataclass_decorator
class TinySwarm(MonsterAbility):
    """A trait for the standard tiny-creature Swarm text (occupying another
    creature's space, moving through Tiny-sized openings, and losing the
    ability to regain Hit Points/gain Temporary Hit Points while at reduced
    strength). `creature_type` is the singular Tiny creature named in the
    "opening large enough for a Tiny X" clause (e.g. "bat", "insect",
    "rat", "raven")."""

    name: str = field(init=False, default="Swarm")
    description: str = field(init=False, default="")
    creature_type: str = "creature"

    def __post_init__(self):
        self.description = (
            f"The swarm can occupy another creature's space and vice versa, "
            f"and the swarm can move through any opening large enough for a "
            f"Tiny {self.creature_type}. The swarm can't regain Hit Points "
            f"or gain Temporary Hit Points."
        )


@dataclass_decorator
class MeleeOrRangedAttack(AttackAbility):
    """A combined "Melee or Ranged Attack Roll" action (AttackAbility): a
    weapon usable either way, e.g. a dagger, or a spirit's slam that can
    also lash out at range. `attack_bonus_note` covers a trailing qualifier
    appended directly after the bonus, e.g. " (with Advantage if the target
    is inside the revenant's space)"."""

    attack_bonus_note: str = ""
    reach_ft: int = 5
    range_ft: int = 30
    long_range_ft: Optional[int] = None

    def _roll_text(self) -> str:
        return (
            f"Melee or Ranged Attack Roll: +{self.attack_bonus}{self.attack_bonus_note},"
            f" reach {self.reach_ft} ft. or range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, self.range_ft, self.long_range_ft


@dataclass_decorator
class CastSpellLegendaryAction(MonsterAbility):
    """A legendary action for the standard "uses Spellcasting to cast X"
    idiom, with the fixed "can't take this action again until the start of
    its next turn" recharge rider."""

    name: str
    creature_name: str = "creature"
    spell: str = ""
    description: str = field(init=False, default="")

    def __post_init__(self):
        self.description = (
            f"The {self.creature_name} uses Spellcasting to cast {self.spell}. "
            f"The {self.creature_name} can't take this action again until "
            f"the start of its next turn."
        )


@dataclass_decorator
class NamedAttackAction(MonsterAbility):
    """An action for the "makes one X attack" idiom under a bespoke action
    name -- unlike Multiattack, whose name is always literally
    "Multiattack", this covers a legendary/bonus action with its own name
    (e.g. "Chain Lash (Costs 1 Action)") whose entire body is "The bell
    saint makes one Chain Lash attack." `use_article` mirrors Multiattack's
    for proper-name monsters that don't take "The" (pass the exact display
    name as `creature_name` in that case)."""

    name: str
    creature_name: str = "creature"
    attack_name: str = ""
    use_article: bool = True
    extra_ruling: str = ""
    description: str = field(init=False, default="")

    def __post_init__(self):
        article = "The " if self.use_article else ""
        ruling = f" {self.extra_ruling}" if self.extra_ruling else ""
        self.description = f"{article}{self.creature_name} makes one {self.attack_name} attack.{ruling}"
        # The attack it makes is the ability it uses: the picker fills its
        # row from that attack (DI-081).
        if not self.uses_ability:
            self.uses_ability = self.attack_name
