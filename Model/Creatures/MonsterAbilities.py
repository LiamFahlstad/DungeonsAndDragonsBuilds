"""A creature's stat-block abilities (traits, actions, reactions, ...): the
free-form MonsterAbility and the structured subclasses that build the
standard 5e stat-block sentence from fields (MeleeAttack, SavingThrowEffect,
...). Shared by the monster catalog (Combat/Monsters), companions and wild
shapes (CharacterContent) and the combat engine.

They are plain classes. Each one's `__init__` names the arguments it is
made with and keeps each under its own name (`self.creature_name =
creature_name`); a structured one builds its name, text and combat effects
from them and passes those to MonsterAbility.__init__, with the options
every ability takes (AbilityOptions). ability_arguments() reads those
arguments from the signature: to_dict, from_dict, replace, == and repr
rely on it."""

import dataclasses
import functools
import inspect
import typing
from dataclasses import dataclass as dataclass_decorator
from enum import Enum
from typing import Any, Optional, Self, TypedDict, Unpack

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


@dataclass_decorator(frozen=True)
class MonsterCast:
    """A spell a MonsterAbility casts: its name as the spell list has it,
    the level it's cast at when the text says ("level 3 version"), and its
    uses per day when its Spellcasting gives them ("2/Day each: ..."); None
    for at will, or as often as the ability is used."""

    spell: str
    level: Optional[int] = None
    per_day: Optional[int] = None


class AbilityUse(TypedDict, total=False):
    """How an ability is used, which every MonsterAbility takes as keywords
    (MonsterAbility explains each): what a structured subclass passes on
    with `**use`."""

    recharge: Optional[int]
    per_day: Optional[int]
    legendary_cost: int
    at_turn_start: str
    casts: tuple[MonsterCast, ...]
    uses_ability: str
    moves_first: bool


class AbilityOptions(AbilityUse, total=False):
    """AbilityUse and the ability's combat effects: what a structured
    subclass that doesn't build its effects (a fixed-text trait) passes on
    with `**options`."""

    combat_effects: tuple[CombatEffect, ...]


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

    The arguments after it are what the combat UI acts on, so it never
    reads them back out of the text (Notes/explicit-attributes-plan.md,
    Phase 4.2). generate_monsters.py fills them from the text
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

    def __init__(
        self,
        name: str,
        description: str,
        *,
        combat_effects: tuple[CombatEffect, ...] = (),
        recharge: Optional[int] = None,
        per_day: Optional[int] = None,
        legendary_cost: int = 1,
        at_turn_start: str = "",
        casts: tuple[MonsterCast, ...] = (),
        uses_ability: str = "",
        moves_first: bool = False,
    ):
        self.name = name
        self.description = description
        self.combat_effects = combat_effects
        self.recharge = recharge
        self.per_day = per_day
        self.legendary_cost = legendary_cost
        self.at_turn_start = at_turn_start
        self.casts = casts
        self.uses_ability = uses_ability
        self.moves_first = moves_first

    def arguments(self) -> dict[str, Any]:
        """The arguments it was made with (ability_arguments), as it holds
        them now: what makes the same ability again."""
        return {name: getattr(self, name) for name in ability_arguments(type(self))}

    def replace(self, **changes: Any) -> Self:
        """The same ability made again with `changes` to its arguments, as
        dataclasses.replace does: what a structured one builds from them
        (its text, an attack's effects) is built anew."""
        return type(self)(**{**self.arguments(), **changes})

    def __eq__(self, other: object) -> bool:
        if type(other) is not type(self):
            return NotImplemented
        return vars(self) == vars(other)

    def __repr__(self) -> str:
        """As it would be written: its arguments, but the options every
        ability takes only where they aren't at their defaults."""
        shown = ", ".join(
            f"{k}={v!r}"
            for k, v in self.arguments().items()
            if not (k in _ABILITY_DEFAULTS and v == _ABILITY_DEFAULTS[k])
            and not (k == "combat_effects" and not v)
        )
        return f"{type(self).__name__}({shown})"

    def to_dict(self) -> dict[str, Any]:
        """The ability as a saved combat log writes it: `type`, its class's
        name, which from_dict reads it back as; its name, its description
        and its arguments, but those every ability has for the combat UI
        (recharge, per_day, ...) only where they aren't at their defaults,
        so a log reads as it did before they were fields; its combat effects
        by CombatEffect.to_dict, left out when it has none or builds them
        from its arguments (AttackAbility)."""
        data: dict[str, Any] = {"type": type(self).__name__}
        for name in (
            "name",
            "description",
            *_ABILITY_DEFAULTS,
            *_own_fields(type(self)),
        ):
            value = getattr(self, name)
            if name in _ABILITY_DEFAULTS and value == _ABILITY_DEFAULTS[name]:
                continue
            data[name] = _plain(value)
        if self.combat_effects and not builds_its_effects(self):
            data["combat_effects"] = [e.to_dict() for e in self.combat_effects]
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MonsterAbility":
        """The ability to_dict wrote, as the class its `type` names. A log
        from before abilities had a `type` gives the one structured class
        whose arguments its keys are (a MeleeAttack's attack_bonus, reach_ft,
        ...), else a plain MonsterAbility of its name, description and the
        arguments every ability has: what the fight reads of it either way.
        What the log has that its class isn't made with (a structured
        one's name and description) is left out: the class builds it."""
        data = _with_damage(data)
        kind = _logged_type(data)
        return kind(
            **{
                name: _decoded(name, hint, data[name])
                for name, hint in ability_arguments(kind).items()
                if name in data
            }
        )


@functools.cache
def ability_arguments(kind: type[MonsterAbility]) -> dict[str, Any]:
    """The arguments `kind` is made with, by name, with their types: its
    __init__'s own, then for the `**use` / `**options` it passes on to
    MonsterAbility the keys of that TypedDict (AbilityUse, AbilityOptions).
    An ability keeps each under its own name."""
    init = kind.__init__
    hints = typing.get_type_hints(init)
    found: dict[str, Any] = {}
    for param in inspect.signature(init).parameters.values():
        if param.name == "self":
            continue
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            (options,) = typing.get_args(hints[param.name])
            found.update(typing.get_type_hints(options))
        else:
            found[param.name] = hints.get(param.name, Any)
    return found


def builds_its_effects(ability: MonsterAbility) -> bool:
    """Whether `ability`'s class builds its combat effects from its
    arguments (an AttackAbility), so none are passed in or logged."""
    return "combat_effects" not in ability_arguments(type(ability))


# The arguments every ability has for the combat UI, at their defaults: what
# to_dict leaves out.
_ABILITY_DEFAULTS = {
    param.name: param.default
    for param in inspect.signature(MonsterAbility.__init__).parameters.values()
    if param.kind is inspect.Parameter.KEYWORD_ONLY and param.name != "combat_effects"
}

_BASE_FIELDS = set(ability_arguments(MonsterAbility))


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
    `type` names, else the one with the fewest own arguments that has all
    its keys (a log from before `type`, which wrote every field a structured
    ability had then; an argument added since, like an AttackAbility's
    `hit_notes`, isn't in it), else MonsterAbility. Several classes have
    the same arguments (only `creature_name`): one of those is read as a
    plain MonsterAbility, its name and description as logged."""
    kinds = _ability_types()
    named = kinds.get(data.get("type", ""))
    if named is not None:
        return named
    keys = data.keys() - _BASE_FIELDS - {"type"}
    holding = [
        kind for kind in kinds.values() if keys and keys <= set(_own_fields(kind))
    ]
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


def _own_fields(kind: type[MonsterAbility]) -> list[str]:
    """The arguments `kind` is made with that not every ability is, in
    order: a MeleeAttack's attack_bonus, damage, ..."""
    return [name for name in ability_arguments(kind) if name not in _BASE_FIELDS]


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


class AttackAbility(MonsterAbility):
    """A structured attack (MeleeAttack, RangedAttack, MeleeOrRangedAttack),
    whose arguments state each number once and build both what it says and
    what it does (Notes/monster-ability-effects-plan.md):
    - `description`: the stat-block sentence ("Melee Attack Roll: +5, reach
      5 ft. Hit: 7 (1d8 + 3) Slashing damage."), then `additional_ruling`;
    - `combat_effects`: attack_effect(), its attack row, then
      `extra_effects`.
    Neither is passed in. `damage` is what its hit deals, each with its
    type, as its attack row has it: `(CombatDamage("2d6 + 4",
    DamageType.BLUDGEONING), CombatDamage("1d6", DamageType.FIRE))` is "11
    (2d6 + 4) Bludgeoning damage plus 3 (1d6) Fire damage". What the
    arguments can't say is added: `hit_conditions`, a condition its hit
    gives, on the attack row; `hit_notes`, that row's notes (a rider the
    picker can't apply); and `extra_effects`, rows after it (a condition or
    save its hit brings, with its CombatTrigger, or a variant of the
    attack).

    A subclass keeps its distances (reach_ft, ...) before calling this
    __init__, which writes its sentence with _roll_text()."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        **use: Unpack[AbilityUse],
    ):
        self.attack_bonus = attack_bonus
        self.damage = tuple(damage)
        self.additional_ruling = additional_ruling
        self.hit_conditions = hit_conditions
        self.hit_notes = hit_notes
        self.extra_effects = extra_effects
        if not self.damage:
            raise ValueError(f"{name}: an attack's hit deals some damage")
        parts = []
        for roll in self.damage:
            if roll.damage_type is None:
                raise ValueError(f"{name}: each damage needs its damage_type")
            parts.append(
                f"{_stat_block_dice(roll.dice)} {roll.damage_type.value} damage"
            )
        ruling = f" {additional_ruling}" if additional_ruling else ""
        super().__init__(
            name,
            f"{self._roll_text()} Hit: {' plus '.join(parts)}.{ruling}",
            combat_effects=(self.attack_effect(), *extra_effects),
            **use,
        )

    def attack_effect(self) -> CombatEffect:
        """Its attack row, all from its arguments."""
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


class MeleeAttack(AttackAbility):
    """A standard melee attack action (AttackAbility)."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        reach_ft: int = 5,
        **use: Unpack[AbilityUse],
    ):
        self.reach_ft = reach_ft
        super().__init__(
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return f"Melee Attack Roll: +{self.attack_bonus}, reach {self.reach_ft} ft."

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, None, None


class RangedAttack(AttackAbility):
    """A standard ranged attack action (AttackAbility): thrown weapons, bows,
    ranged spell-like attacks."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        range_ft: int = 30,
        long_range_ft: Optional[int] = None,
        **use: Unpack[AbilityUse],
    ):
        self.range_ft = range_ft
        self.long_range_ft = long_range_ft
        super().__init__(
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return (
            f"Ranged Attack Roll: +{self.attack_bonus}, range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return None, self.range_ft, self.long_range_ft


class MeleeOrRangedAttack(AttackAbility):
    """A combined "Melee or Ranged Attack Roll" action (AttackAbility): a
    weapon usable either way, e.g. a dagger, or a spirit's slam that can
    also lash out at range. `attack_bonus_note` covers a trailing qualifier
    appended directly after the bonus, e.g. " (with Advantage if the target
    is inside the revenant's space)"."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        attack_bonus_note: str = "",
        reach_ft: int = 5,
        range_ft: int = 30,
        long_range_ft: Optional[int] = None,
        **use: Unpack[AbilityUse],
    ):
        self.attack_bonus_note = attack_bonus_note
        self.reach_ft = reach_ft
        self.range_ft = range_ft
        self.long_range_ft = long_range_ft
        super().__init__(
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return (
            f"Melee or Ranged Attack Roll: +{self.attack_bonus}{self.attack_bonus_note},"
            f" reach {self.reach_ft} ft. or range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, self.range_ft, self.long_range_ft


class SavingThrowEffect(MonsterAbility):
    """A saving-throw-based effect (breath weapons, gazes, other area
    effects) whose arguments state each number once and build both what it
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
    What the arguments can't say is added: `failure_conditions` (the
    conditions a failure gives), `save_notes` (the row's notes), `area` and
    `repeat_save` (as CombatEffect has them)."""

    def __init__(
        self,
        *,
        name: str,
        ability: Ability = Ability.DEXTERITY,
        dc: int | str = 10,
        target: str = "",
        damage: tuple[CombatDamage, ...] = (),
        half_on_success: bool = False,
        failure_effect: str = "",
        success_effect: str = "",
        extra_ruling: str = "",
        failure_conditions: tuple[CombatCondition, ...] = (),
        save_notes: tuple[str, ...] = (),
        area: Optional[CombatArea] = None,
        repeat_save: bool | RepeatSave = False,
        **use: Unpack[AbilityUse],
    ):
        self.ability = ability
        self.dc = dc
        self.target = target
        self.damage = tuple(damage)
        self.half_on_success = half_on_success
        self.failure_effect = failure_effect
        self.success_effect = success_effect
        self.extra_ruling = extra_ruling
        self.failure_conditions = failure_conditions
        self.save_notes = save_notes
        self.area = area
        self.repeat_save = repeat_save
        if half_on_success and (success_effect or not self.damage):
            raise ValueError(
                f"{name}: half_on_success writes its Success text, of its damage"
            )
        sentences = [f"{ability.value} Saving Throw: DC {dc}, {target}."]
        if self.damage:
            failure_text = " plus ".join(
                f"{_stat_block_dice(roll.dice)} {_damage_type(name, roll).value} damage"
                for roll in self.damage
            )
            if failure_effect:
                failure_text += f", {failure_effect}"
            failure_text += "."
        else:
            failure_text = failure_effect
        sentences.append(f"Failure: {failure_text}")
        if half_on_success:
            only = " only" if failure_effect else ""
            sentences.append(f"Success: Half damage{only}.")
        elif success_effect:
            sentences.append(f"Success: {success_effect}")
        if extra_ruling:
            sentences.append(extra_ruling)
        super().__init__(
            name,
            " ".join(sentences),
            combat_effects=(self.save_effect(),),
            **use,
        )

    def save_effect(self) -> CombatEffect:
        """Its save row, all from its arguments."""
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
    "(N/Day, or M/Day in Lair)" name suffix built from `uses`/`lair_uses`."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        uses: int = 1,
        lair_uses: Optional[int] = None,
        flavor_note: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.uses = uses
        self.lair_uses = lair_uses
        self.flavor_note = flavor_note
        lair_note = f", or {lair_uses}/Day in Lair" if lair_uses else ""
        tail = f", {flavor_note}" if flavor_note else ""
        super().__init__(
            f"Legendary Resistance ({uses}/Day{lair_note})",
            f"If the {creature_name} fails a saving throw, "
            f"it can choose to succeed instead{tail}.",
            **options,
        )


class Regeneration(MonsterAbility):
    """A trait for the standard "regains N Hit Points at the start of each
    of its turns" text. `exception_note` covers riders like "If the troll
    takes Acid or Fire damage, this trait doesn't function on the troll's
    next turn." `name_suffix` covers qualifiers like "(Slaad Only)"."""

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
        super().__init__(
            f"Regeneration ({name_suffix})" if name_suffix else "Regeneration",
            f"The {creature_name} regains {hp} Hit Points at the "
            f"start of each of its turns if it has at least 1 Hit Point.{exception}",
            **options,
        )
        # The turn column's reminder as its turn starts, as a generated stat
        # block's Regeneration has (plan step 9.5).
        if not self.at_turn_start:
            self.at_turn_start = self.description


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


class Rampage(MonsterAbility):
    """A bonus action for the standard Rampage text (a free move + extra
    attack after bloodying a creature). Set `uses_per_day` for a limited
    variant (e.g. `1` -> "Rampage (1/Day)"); leave None for an at-will one."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attack_name: str = "Bite",
        uses_per_day: Optional[int] = None,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        self.uses_per_day = uses_per_day
        super().__init__(
            f"Rampage ({uses_per_day}/Day)" if uses_per_day else "Rampage",
            f"Immediately after dealing damage to a creature that is "
            f"already Bloodied, the {creature_name} moves up to half "
            f"its Speed, and it makes one {attack_name} attack.",
            **options,
        )


class NimbleEscape(MonsterAbility):
    """A bonus action for the standard Nimble Escape text (Disengage or
    Hide as a bonus action)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Nimble Escape",
            f"The {creature_name} takes the Disengage or Hide action.",
            **options,
        )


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

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attacks_text: str = "",
        extra_ruling: str = "",
        use_article: bool = True,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attacks_text = attacks_text
        self.extra_ruling = extra_ruling
        self.use_article = use_article
        article = "The " if use_article else ""
        ruling = f" {extra_ruling}" if extra_ruling else ""
        super().__init__(
            "Multiattack",
            f"{article}{creature_name} makes {attacks_text}.{ruling}",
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


class Pounce(MonsterAbility):
    """A legendary action for the standard Pounce text (a free half-Speed
    move plus one attack, with no Bloodied trigger -- unlike Rampage).
    `attack_name` defaults to "Rend", matching every stat block that uses
    this trait in the current corpus."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attack_name: str = "Rend",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        super().__init__(
            "Pounce",
            f"The {creature_name} moves up to half its Speed, and it "
            f"makes one {attack_name} attack.",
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


class CastSpellLegendaryAction(MonsterAbility):
    """A legendary action for the standard "uses Spellcasting to cast X"
    idiom, with the fixed "can't take this action again until the start of
    its next turn" recharge rider."""

    def __init__(
        self,
        *,
        name: str,
        creature_name: str = "creature",
        spell: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.spell = spell
        super().__init__(
            name,
            f"The {creature_name} uses Spellcasting to cast {spell}. "
            f"The {creature_name} can't take this action again until "
            f"the start of its next turn.",
            **options,
        )


class NamedAttackAction(MonsterAbility):
    """An action for the "makes one X attack" idiom under a bespoke action
    name -- unlike Multiattack, whose name is always literally
    "Multiattack", this covers a legendary/bonus action with its own name
    (e.g. "Chain Lash (Costs 1 Action)") whose entire body is "The bell
    saint makes one Chain Lash attack." `use_article` mirrors Multiattack's
    for proper-name monsters that don't take "The" (pass the exact display
    name as `creature_name` in that case)."""

    def __init__(
        self,
        *,
        name: str,
        creature_name: str = "creature",
        attack_name: str = "",
        use_article: bool = True,
        extra_ruling: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        self.use_article = use_article
        self.extra_ruling = extra_ruling
        article = "The " if use_article else ""
        ruling = f" {extra_ruling}" if extra_ruling else ""
        super().__init__(
            name,
            f"{article}{creature_name} makes one {attack_name} attack.{ruling}",
            **options,
        )
        # The attack it makes is the ability it uses: the picker fills its
        # row from that attack (DI-081).
        if not self.uses_ability:
            self.uses_ability = attack_name
