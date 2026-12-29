"""What one use of a spell, a feature or a monster's ability does in a fight,
so the combat simulator doesn't have to read it from the rules text. One
model for all three (Notes/active/combat-effects-plan/):

- a feature says it in Python (Feature.combat_effects);
- a spell says it in Python, in its class in content/spells/
  SpellClasses (Spell.combat_effects);
- a monster's ability has it written on it (MonsterAbility.combat_effects).

to_dict() and from_dict() are what a fight's log keeps. The combat UI's Custom Effect picker fills its
form from these (combat/fight/picker/).

What depends on who uses it is left blank and worked out then: the DC (a
feature's calculate_dc(), a spell's caster), the attack bonus, the
spellcasting modifier (`add_modifier`), the dice at the user's level
(`cantrip`) and at the slot cast with (`upcast`). A feature knows its
character, so it often works its numbers out itself; a spell can't. Whatever
else is left unset falls back to what the source says - a feature's
FeatureActivation and FeatureUses, a spell's casting time, duration and
Concentration, a monster ability's stat-block section and recharge. Most
effects only say what they roll and do:

    CombatEffect(
        name="Jolt to Life",
        roll=EffectRoll.SAVE,
        save_ability=Ability.DEXTERITY,
        half_on_success=True,
        damage=(CombatDamage("2d4", DamageType.LIGHTNING),),
        notes=("...",),
    )

Its conditions are what land on a target: on a failed save, on a hit, or on
every target when there's no roll. Each is a rules condition (Prone) or a
badge naming what the target has (Bardic Inspiration, Bless), which the
target's card can be clicked on to read. Nothing is put on a target unless
the effect says so.

Several uses (Command's options, Divine Spark's healing or harm) are several
effects, one picker row each. Several attacks or darts from one use
(Scorching Ray) are its `instances`. Damage only some targets take (Divine
Smite's extra 1d8 against a Fiend or an Undead) has a `when`.

A row used when something happens in the fight (Hill's Tumble, as its owner
hits) says so in its `trigger` (combat_effects/triggers.py); the row
stays in the picker for use by hand.
"""

from enum import Enum, StrEnum
from typing import Any

import attr

from rules.abilities import Ability
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.dice import Dice, coerce_steps
from combat_effects.action_type import ActionType
from combat_effects.standard_action import StandardAction
from combat_effects.area import CombatArea
from combat_effects.gates import CombatGates
from combat_effects.modifiers import (
    MODIFIER_CLASSES,
    AttackKind,
    HasConditions,
    Modifier,
    RollMode,
    modifier_from_dict,
    modifier_to_dict,
)
from combat_effects.triggers import (
    OWN_ATTACK_EVENTS,
    TRIGGER_KEYS,
    CombatTrigger,
    TriggerAim,
    TriggerEvent,
)
from combat_effects.rules_conditions import rules_condition

# The character levels a cantrip's dice grow at.
CANTRIP_LEVELS = (5, 11, 17)


def attack_kind_of(reach_ft: int | None, range_ft: int | None) -> AttackKind | None:
    """An attack's kind from how far it goes: MELEE with only a reach,
    RANGED with only a range; None with both (it can be either: "Melee or
    Ranged Attack Roll") or neither."""
    if reach_ft is not None and range_ft is None:
        return AttackKind.MELEE
    if range_ft is not None and reach_ft is None:
        return AttackKind.RANGED
    return None


class EffectRoll(StrEnum):
    """What one use rolls. A StrEnum, so it's its text ("save") in JSON, in
    logs and wherever it's compared with text."""

    SAVE = "save"  # each target saves
    ATTACK = "attack"  # the user rolls against each target's AC
    NONE = "none"  # it just happens, to every target


class TurnEdge(StrEnum):
    """Which edge of a turn a condition lasts until."""

    START = "start"
    END = "end"


class TurnOf(StrEnum):
    """Whose next turn a condition lasts until: the one who used it, or the
    target it landed on. CURRENT is the turn it's given on, not a next one:
    (TurnEdge.END, TurnOf.CURRENT) is "until the end of the current turn"
    (Steady Aim's and Sentinel's Halt's Speed 0), and only goes with END."""

    SOURCE = "source"
    TARGET = "target"
    CURRENT = "current"


class HalfDamage(Enum):
    """A damage_reduction that halves the hit's damage, rounded down, before
    Resistance (Uncanny Dodge). Not a StrEnum: damage_reduction holds a Dice
    or this marker, and a marker that is text could be mistaken for dice
    text. Its str() is "half", for logs and notes."""

    HALF = "half"

    def __str__(self) -> str:
        return self.value


HALF_DAMAGE = HalfDamage.HALF


def _reduction(value: Dice | HalfDamage | str | None) -> Dice | HalfDamage | None:
    """A damage_reduction as it's held: dice, HALF_DAMAGE, or None for none.
    Text is read as either ("1d10 + 8", "half"), and "" is none."""
    if isinstance(value, HalfDamage):
        return value
    if isinstance(value, str) and value.strip() == HALF_DAMAGE.value:
        return HALF_DAMAGE
    try:
        return Dice.coerce_optional(value)
    except ValueError:
        raise ValueError(
            f"{value!r} is not dice like '1d10 + 8', or {HALF_DAMAGE.value!r}"
        ) from None


@attr.frozen
class CombatDamage:
    """Damage one use deals: dice and a type, or None with the types the user
    chooses from. A spell's damage can also grow: `upcast` per slot level
    above the spell's, `cantrip` from each of CANTRIP_LEVELS on, and
    `add_modifier` adds the caster's spellcasting ability modifier. Dice
    "0" with `add_modifier` is the modifier alone (Green-Flame Blade's
    fire "equal to your spellcasting ability modifier", before its
    cantrip dice). Dice are written as text ("2d6 + 3") or a Dice; they
    read back as a Dice."""

    dice: Dice = attr.field(converter=Dice.coerce)
    damage_type: DamageType | None
    choices: tuple[DamageType, ...] = ()
    # Dice, or a number (Armor of Agathys' 5 more Cold damage per level).
    upcast: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)
    # ((5, "2d8"), (11, "3d8"), (17, "4d8")): the dice once the user reaches
    # each character level.
    cantrip: tuple[tuple[int, Dice], ...] = attr.field(
        default=(), converter=coerce_steps
    )
    add_modifier: bool = False
    # Taken only by a target this is true of, as the user judges, said as
    # what follows "if": "the target is a Fiend or an Undead". "" is every
    # target the damage hits.
    when: str = ""

    def __attrs_post_init__(self):
        if self.damage_type is None and len(self.choices) < 2:
            raise ValueError("A damage type to choose needs two or more choices")
        if self.damage_type is not None and self.choices:
            raise ValueError("Choices are only for a damage type of None")
        _check_cantrip(self.cantrip)


@attr.frozen
class CombatHitPoints:
    """Hit Points each target regains, or Temporary Hit Points it gains:
    dice ("1d10 + 3", "5"), or None for an amount the user types (Lay on Hands
    spends what it likes from a pool). `upcast` and `add_modifier` as for
    CombatDamage; Temporary Hit Points can upcast by a number. No dice with
    `add_modifier` is the modifier alone (Heroism's "Temporary Hit Points
    equal to your spellcasting ability modifier")."""

    # Text ("1d10 + 3") or a Dice, read back as a Dice; "" is None.
    dice: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)
    upcast: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)
    add_modifier: bool = False


@attr.frozen
class CombatCondition:
    """What lands on a target, and for how long: `until` a turn's start or
    end, or `duration_seconds` (None: the source's own duration). "Until the
    end of its next turn" is until=(TurnEdge.END, TurnOf.TARGET).

    A badge (Bless, Shield of Faith) can say what it does to the target's
    rolls, AC and damage while it has it, in `modifiers`
    (combat_effects/modifiers.py): Bless's D20Bonus, Shield of Faith's
    ArmorClass. A rules condition has its rules already
    (combat_effects/rules_conditions.py), so it takes none."""

    name: str
    until: tuple[TurnEdge, TurnOf] | None = None
    duration_seconds: int | None = None
    modifiers: tuple[Modifier, ...] = ()

    def __attrs_post_init__(self):
        # A rules condition can be given as itself (Condition.PRONE); it's
        # kept as its name, as a badge's is, so logs and the dialog see text.
        if isinstance(self.name, (Condition, StandardAction)):
            object.__setattr__(self, "name", self.name.value)
        if not self.name.strip():
            raise ValueError("A condition needs a name")
        if not isinstance(self.modifiers, tuple) or not all(
            isinstance(m, MODIFIER_CLASSES) for m in self.modifiers
        ):
            raise ValueError(
                f"modifiers is a tuple of modifiers, like (ArmorClass(2),),"
                f" not {self.modifiers!r}"
            )
        if self.modifiers and rules_condition(self.name) is not None:
            raise ValueError(
                f"{self.name} is a rules condition: its modifiers are the rules'"
            )
        if any(isinstance(m, HasConditions) for m in self.modifiers):
            raise ValueError(
                "A badge gives a condition through `conditions`, not HasConditions"
            )
        if self.until is not None:
            # Text ("end", "target") is taken too, as JSON and logs have it.
            edge, whose = self.until
            if edge not in set(TurnEdge) or whose not in set(TurnOf):
                raise ValueError(
                    f"until must be ({'|'.join(TurnEdge)}, {'|'.join(TurnOf)}),"
                    f" got {self.until!r}"
                )
            object.__setattr__(self, "until", (TurnEdge(edge), TurnOf(whose)))
            if self.until == (TurnEdge.START, TurnOf.CURRENT):
                raise ValueError(
                    "The current turn has already started: until=(end, current)"
                )


@attr.frozen
class CombatInstances:
    """How many times one use rolls and deals its damage: Scorching Ray's
    three rays (one more per slot level above 2), Eldritch Blast's beams
    (two from character level 5, ...), each against one target or several.
    `noun` names one ("ray") for the picker's row."""

    count: int
    upcast: int = 0
    # ((5, 2), (11, 3), (17, 4)): the count once the user reaches each level.
    cantrip: tuple[tuple[int, int], ...] = ()
    noun: str = ""

    def __attrs_post_init__(self):
        if isinstance(self.count, bool) or self.count < 1:
            raise ValueError(f"count must be 1 or more, got {self.count!r}")
        if self.upcast < 0:
            raise ValueError(f"upcast can't be negative, got {self.upcast!r}")
        if self.cantrip and tuple(level for level, _ in self.cantrip) != CANTRIP_LEVELS:
            raise ValueError(
                f"cantrip needs one step at each of levels {CANTRIP_LEVELS}"
            )

    def at(self, char_level: int, levels_up: int) -> int:
        """The count for a user of char_level casting `levels_up` slot levels
        above the spell's."""
        count = self.count
        for level, step in self.cantrip:
            if char_level >= level:
                count = step
        return count + self.upcast * levels_up


@attr.frozen
class CombatRegain:
    """Expended uses of one of its user's features that a use gives back:
    every one (`up_to` None: Uncanny Metabolism's "regain all expended Focus
    Points"), or until `up_to` are left, if fewer are (Superior
    Inspiration's "until you have two"), and no more than `count` (Ever-Ready
    Shot's "regain one expended use"). `feature` is the feature's name, as
    its uses are counted ("Monk's Focus", "Bardic Inspiration")."""

    feature: str
    up_to: int | None = None
    count: int | None = None

    def __attrs_post_init__(self):
        if not isinstance(self.feature, str) or not self.feature.strip():
            raise ValueError(f"feature is a feature's name, not {self.feature!r}")
        for name in ("up_to", "count"):
            value = getattr(self, name)
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, int) or value < 1
            ):
                raise ValueError(f"{name} is 1 or more, or None, got {value!r}")


@attr.frozen
class CombatPush:
    """How far each target its conditions would land on (one that fails the
    save, is hit, or every target with no roll) is moved straight away from
    its user: Thunderwave's `CombatPush(10)`, the Push mastery's
    `CombatPush(10, up_to=True, largest=CreatureSize.LARGE)`, a Shove's 5.
    `toward` pulls it toward its user instead (Thorn Whip, Lightning Lure).
    `up_to`: the user may move it less ("up to 10 feet"), which the battle
    map leaves to the GM (the push goes the whole way, a token moved back
    with Alt). `largest`: a bigger target isn't moved ("if it is Large or
    smaller"). It's a forced move: no movement spent, no Opportunity Attack
    (combat/arena/pushes.py)."""

    feet: int
    up_to: bool = False
    toward: bool = False
    largest: CreatureSize | None = None

    def __attrs_post_init__(self):
        if (
            isinstance(self.feet, bool)
            or not isinstance(self.feet, int)
            or self.feet < 5
            or self.feet % 5
        ):
            raise ValueError(f"feet is 5 or more, in 5s, not {self.feet!r}")
        if self.largest is not None:
            if self.largest not in set(CreatureSize):
                raise ValueError(
                    f"largest {self.largest!r} is not one of {list(CreatureSize)}"
                )
            object.__setattr__(self, "largest", CreatureSize(self.largest))

    @property
    def text(self) -> str:
        """ "pushed 10 ft.", "pushed up to 10 ft.", "pulled 10 ft.", for a
        row and a log line."""
        verb = "pulled" if self.toward else "pushed"
        return f"{verb} {'up to ' if self.up_to else ''}{self.feet} ft."


@attr.frozen
class RepeatSave:
    """How a target repeats the save, beyond the plain `repeat_save=True`'s
    at the end of each of its turns (plan step 9.10, saves at other times).

    `on_damage`: it also repeats the save each time it takes damage, with
    this mode (Tasha's Hideous Laughter: "each time it takes damage ... The
    target has Advantage on the save if the save is triggered by damage").
    `on_fail`: the save is made once, at the end of its next turn, and
    failing it gives these conditions instead of keeping the effect's (Sleep:
    "it must repeat the save. If the target fails the second save, the
    target has the Unconscious condition for the duration"); the badge that
    stood for the effect's conditions stands for them then, so they end with
    it. On a success the effect's conditions end, as a repeat save's do."""

    on_damage: RollMode | None = None
    on_fail: tuple[str, ...] = ()

    def __attrs_post_init__(self):
        if self.on_damage is not None:
            if self.on_damage not in set(RollMode):
                raise ValueError(
                    f"on_damage {self.on_damage!r} is one of {list(RollMode)} or None"
                )
            object.__setattr__(self, "on_damage", RollMode(self.on_damage))
        # A rules condition can be given as itself (Condition.UNCONSCIOUS).
        object.__setattr__(
            self,
            "on_fail",
            tuple(c.value if isinstance(c, Condition) else c for c in self.on_fail),
        )
        if any(not isinstance(c, str) or not c.strip() for c in self.on_fail):
            raise ValueError(f"on_fail are condition names, not {self.on_fail!r}")
        if self.on_damage is None and not self.on_fail:
            raise ValueError(
                "A RepeatSave says on_damage or on_fail; else repeat_save=True"
            )

    def to_dict(self) -> dict:
        data: dict = {}
        if self.on_damage is not None:
            data["on_damage"] = self.on_damage.value
        if self.on_fail:
            data["on_fail"] = list(self.on_fail)
        return data


@attr.frozen
class WeaponAttack:
    """The attack is made with a weapon its user wields, "the weapon used in
    the spell's casting" (plan step 9.11: True Strike, Green-Flame Blade,
    Booming Blade). The picker makes a row of it for each weapon that fits,
    with the weapon's attack bonus and damage, and the effect's own
    `damage` added on a hit (the cantrip's extra dice); its hit is a weapon
    attack with that weapon, for what comes after one (Sneak Attack, the
    weapon's mastery).

    `melee`: a melee weapon only. `proficient`: only one its user is
    proficient with. `spellcasting`: its attack and damage rolls use the
    spellcasting ability instead of Strength or Dexterity. `damage_type`:
    its damage can be this type instead of the weapon's, its user's choice
    (True Strike's Radiant). `unarmed`: an Unarmed Strike will do too
    (Retaliation's "using a weapon or an Unarmed Strike"); its hit isn't a
    weapon attack. `just_used`: the weapon is the one the attack that
    triggers the row was made with (Horde Breaker's "another attack with
    the same weapon"): each weapon's row fires only after an attack with
    that weapon, so its trigger is the owner's own attack (hit, miss, or
    hit or miss) and names no `after` of its own."""

    melee: bool = False
    proficient: bool = False
    spellcasting: bool = False
    damage_type: DamageType | None = None
    unarmed: bool = False
    just_used: bool = False

    def __attrs_post_init__(self):
        for name in ("melee", "proficient", "spellcasting", "unarmed", "just_used"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} is True or False")
        if self.damage_type is not None:
            object.__setattr__(self, "damage_type", DamageType(self.damage_type))
        if self.unarmed and self.just_used:
            raise ValueError("just_used is a weapon's: an Unarmed Strike isn't one")

    @property
    def text(self) -> str:
        """What the attack is, in words, for a row with no weapon to make
        it with."""
        which = "the melee weapon" if self.melee else "the weapon"
        if self.just_used:
            return (
                f"An attack with {which} just used: give its attack bonus and damage."
            )
        if self.unarmed:
            return (
                f"An attack with a {'melee ' if self.melee else ''}weapon or an"
                " Unarmed Strike: give its attack bonus and damage."
            )
        text = f"An attack with {which} used in the casting"
        if self.proficient:
            text += " (one you're proficient with)"
        if self.spellcasting:
            text += ", with your spellcasting ability for its attack and damage rolls"
        return f"{text}: give its attack bonus and damage."


@attr.frozen
class CombatTargets:
    """How many creatures one use may target: Bless's three, one more per
    slot level above 1 (`upcast`). The dialog shows it beside the slot box
    and warns when more are targeted; it doesn't refuse them."""

    count: int
    upcast: int = 0

    def __attrs_post_init__(self):
        if isinstance(self.count, bool) or self.count < 1:
            raise ValueError(f"count must be 1 or more, got {self.count!r}")
        if isinstance(self.upcast, bool) or self.upcast < 0:
            raise ValueError(f"upcast can't be negative, got {self.upcast!r}")

    def at(self, levels_up: int) -> int:
        """The count cast `levels_up` slot levels above the spell's."""
        return self.count + self.upcast * levels_up


@attr.frozen
class CombatEffect:
    """One use in a fight: what it rolls, what it does to its targets and
    what it costs. See the module docstring."""

    # The picker's row and the log's name for it; "" is the source's name.
    # A source with several uses (Reanimator's Skill Set's Jolt to Life,
    # Command's options) names each.
    name: str = ""
    # SAVE: each target saves; ATTACK: the user rolls against each target's
    # AC; NONE: it just happens, to every target.
    roll: EffectRoll = EffectRoll.NONE
    save_ability: Ability | None = None
    dc: int | None = None  # None: the source's (a feature's calculate_dc())
    half_on_success: bool = False
    # A target repeats the save at the end of each of its turns, ending the
    # condition on itself. A RepeatSave says more: also as it takes damage
    # (Tasha's Hideous Laughter), or once, failing it giving more (Sleep).
    repeat_save: bool | RepeatSave = False
    attack_bonus: int | None = None  # None: the user's spell attack bonus
    damage: tuple[CombatDamage, ...] = ()
    # Hit Points each target regains, or Temporary Hit Points it gains. Every
    # target gets them, whatever the roll. The form has one amount box, so
    # only one of damage, healing and temp_hp can be set: the rest go in the
    # notes.
    healing: CombatHitPoints | None = None
    temp_hp: CombatHitPoints | None = None
    # Each lands on every target that fails or is hit: Turn Undead's
    # Frightened and Incapacitated. They last the same time and end together.
    conditions: tuple[CombatCondition, ...] = ()
    # The conditions it ends on the same targets (Lay on Hands' Poisoned).
    # "End one of" is a row per condition (Lesser Restoration).
    ends_conditions: tuple[str, ...] = ()
    # The conditions its user must have for it to be used, all of them, by
    # name: a badge an earlier use gave (Frenzy's Rage, the Wrath of the Sea
    # its later sprays need). A trigger doesn't fire without them.
    needs_conditions: tuple[str, ...] = ()
    # It goes on its user, whoever is targeted (Second Wind, Rage, False
    # Life): the dialog applies it to the source alone.
    targets_self: bool = False
    # How many creatures it may target (Bless: 3, one more per slot level
    # above 1); None: as many as the GM picks.
    targets: CombatTargets | None = None
    # Rolls and damage repeated in one use; None is once.
    instances: CombatInstances | None = None
    # None: the source's action (a feature's FeatureActivation, a spell's
    # casting time). Set it when using it takes an action the source doesn't
    # say, like the casting of the spell a feature's use rides on;
    # ActionType.NO_ACTION when it takes none (part of another action).
    action_type: ActionType | None = None
    # None: the source's (its spell's own Concentration). True holds
    # Concentration; False doesn't, even for a Concentration spell (a feature
    # that casts one without it).
    concentration: bool | None = None
    # Whether it spends one of the feature's FeatureUses (if it has any).
    spends_use: bool = True
    # How many of those uses one use spends: Elemental Burst's 2 Focus
    # Points of Monk's Focus, whose extension it is (Q64).
    uses_spent: int = 1
    # Times per Long Rest it can be used, counted under its own name instead
    # of the feature's uses (Fey Touched's free Misty Step and its level 1
    # spell, each once per Long Rest). 0: it isn't counted on its own.
    uses_per_long_rest: int = 0
    # The spell it casts, if any: a condition it gives is that spell's badge,
    # and shows the spell when clicked.
    spell: str | None = None
    # For the user, about what the form can't do (moving, a choice, a rider).
    notes: tuple[str, ...] = ()
    # When it's used, if something in the fight says so (Hill's Tumble: as
    # its owner hits). None: only when the GM picks it.
    trigger: CombatTrigger | None = None
    # Dice it takes off the damage of the hit it answers (Deflect Attacks'
    # "1d10 + 8"): only with a 'hit by' trigger, which rolls it as the hit
    # lands, before the damage is dealt, or a 'would take damage' one, as
    # any damage is about to be dealt (Stone's Endurance).
    damage_reduction: Dice | HalfDamage | None = attr.field(
        default=None, converter=_reduction
    )
    # The Hit Points its user drops to instead of 0 (Relentless Endurance's
    # 1): only with a 'drops to 0' trigger, which asks as damage would drop
    # its user to 0, before it does.
    drops_to: int = 0
    # Expended uses of its user's features it gives back (Uncanny
    # Metabolism's Focus Points): it goes on its user (targets_self).
    regains: tuple[CombatRegain, ...] = ()
    # Rerolls the failed save it answers, adding this to the new roll
    # (Indomitable's Fighter level; 0 adds nothing): only with a 'fails a
    # save' trigger. None: it doesn't.
    reroll_save: int | None = None
    # Each target its conditions would land on is moved straight away from
    # its user (or toward it), on the battle map: Thunderwave's 10 feet.
    push: CombatPush | None = None
    # Its area of effect on the battle map (combat_effects/area.py):
    # a feature's use (Radiance of the Dawn's 30-foot Emanation), or a
    # spell's row whose area isn't its spell's (SpellRules.area). None: its
    # spell's, or none.
    area: CombatArea | None = None
    # What it rolls takes no benefit from Half Cover or Three-Quarters
    # Cover (Sacred Flame); Total Cover still counts.
    ignores_cover: bool = False
    # How far its attack goes, for an 'attack' only: a melee attack's reach
    # ("reach 10 ft."), a ranged one's normal and long range ("range
    # 80/320 ft."; long_range_ft None: nothing past normal), or both for one
    # that can be either ("Melee or Ranged Attack Roll"). Which it is comes
    # from them (attack_kind). None for all: a structured MonsterAbility's
    # own reach_ft and range_ft, or not known. (Notes/active/explicit-attributes-plan.md,
    # Phase 4.5.)
    reach_ft: int | None = None
    range_ft: int | None = None
    long_range_ft: int | None = None
    # Who it works on, and how a target's save goes by what the target is
    # (combat_effects/gates.py, plan step 9.10): Hold Person's
    # Humanoids only, Shatter's Disadvantage for a Construct. None: anyone,
    # as the dialog rolls it.
    gates: CombatGates | None = None
    # The attack is made with a weapon its user wields (WeaponAttack: True
    # Strike, Green-Flame Blade), a picker row for each one that fits; for
    # an 'attack' only. None: its attack is the effect's own.
    weapon: WeaponAttack | None = None

    @property
    def attack_kind(self) -> AttackKind | None:
        """Whether its attack is melee or ranged (attack_kind_of)."""
        return attack_kind_of(self.reach_ft, self.range_ft)

    def __attrs_post_init__(self):
        if self.gates is not None:
            if not isinstance(self.gates, CombatGates):
                raise ValueError(
                    "gates is a CombatGates, like CombatGates(creature_types="
                    f"(CreatureType.HUMANOID,)), not {self.gates!r}"
                )
            if self.gates.saves and self.roll is not EffectRoll.SAVE:
                raise ValueError("Save gates are for a 'save' only")
            if self.targets_self and self.gates.creature_types:
                raise ValueError("A use that goes on its user has no targets to gate")
        if self.area is not None and not isinstance(self.area, CombatArea):
            raise ValueError(
                f"area is a CombatArea, like CombatArea(CombatAreaShape.SPHERE, 20),"
                f" not {self.area!r}"
            )
        if self.push is not None:
            if not isinstance(self.push, CombatPush):
                raise ValueError(
                    f"push is a CombatPush, like CombatPush(10), not {self.push!r}"
                )
            if self.targets_self:
                raise ValueError("A use that goes on its user pushes nobody")
        if self.trigger is not None and not isinstance(self.trigger, CombatTrigger):
            raise ValueError(
                f"trigger is a CombatTrigger, like CombatTrigger(TriggerEvent.HIT),"
                f" not {self.trigger!r}"
            )
        if self.damage_reduction is not None:
            # Dice taken off, or HALF_DAMAGE (Uncanny Dodge: "halve the
            # attack's damage against you"); the field has read them.
            if self.trigger is None or self.trigger.event not in (
                TriggerEvent.HIT_BY,
                TriggerEvent.WOULD_TAKE_DAMAGE,
            ):
                raise ValueError(
                    "damage_reduction comes with a 'hit by' or 'would take damage'"
                    " trigger: it answers a hit, or damage about to be dealt"
                )
        if self.drops_to:
            if isinstance(self.drops_to, bool) or not isinstance(self.drops_to, int):
                raise ValueError(
                    f"drops_to is a number of Hit Points, not {self.drops_to!r}"
                )
            if self.drops_to < 0:
                raise ValueError(f"drops_to can't be negative, got {self.drops_to}")
            if (
                self.trigger is None
                or self.trigger.event is not TriggerEvent.DROPS_TO_ZERO
            ):
                raise ValueError(
                    "drops_to comes with a 'drops to 0' trigger: it's used as its"
                    " user would drop to 0 Hit Points"
                )
        if (
            isinstance(self.uses_spent, bool)
            or not isinstance(self.uses_spent, int)
            or self.uses_spent < 1
        ):
            raise ValueError(
                f"uses_spent is a number of uses, 1 or more, not {self.uses_spent!r}"
            )
        if self.uses_spent != 1 and (not self.spends_use or self.uses_per_long_rest):
            raise ValueError(
                "uses_spent counts the feature's uses: not with spends_use=False"
                " or uses_per_long_rest"
            )
        if self.uses_per_long_rest:
            if (
                isinstance(self.uses_per_long_rest, bool)
                or not isinstance(self.uses_per_long_rest, int)
                or self.uses_per_long_rest < 0
            ):
                raise ValueError(
                    "uses_per_long_rest is a number of uses, not"
                    f" {self.uses_per_long_rest!r}"
                )
            if not self.name:
                raise ValueError(
                    "uses_per_long_rest needs a name: its uses are counted under it"
                )
        if self.reroll_save is not None:
            if (
                isinstance(self.reroll_save, bool)
                or not isinstance(self.reroll_save, int)
                or self.reroll_save < 0
            ):
                raise ValueError(
                    f"reroll_save is a bonus of 0 or more, not {self.reroll_save!r}"
                )
            if (
                self.trigger is None
                or self.trigger.event is not TriggerEvent.FAILS_SAVE
            ):
                raise ValueError(
                    "reroll_save comes with a 'fails a save' trigger: it answers one"
                )
        if self.regains:
            if not all(isinstance(r, CombatRegain) for r in self.regains):
                raise ValueError(
                    'regains are CombatRegain, like CombatRegain("Monk\'s Focus"),'
                    f" not {self.regains!r}"
                )
            if not self.targets_self:
                raise ValueError("regains gives its user's uses back: targets_self")
            names = [r.feature for r in self.regains]
            if len(names) != len(set(names)):
                raise ValueError(f"A feature is regained twice: {names}")
        # Text ("save") is taken too, as JSON and logs have it.
        if self.roll not in set(EffectRoll):
            raise ValueError(f"roll {self.roll!r} is not one of {list(EffectRoll)}")
        object.__setattr__(self, "roll", EffectRoll(self.roll))
        if (self.roll is EffectRoll.SAVE) != (self.save_ability is not None):
            raise ValueError("A save_ability goes with a roll of 'save', and only then")
        if self.roll is not EffectRoll.SAVE and (
            self.half_on_success or self.repeat_save
        ):
            raise ValueError("half_on_success and repeat_save are for a 'save' only")
        if self.roll is not EffectRoll.SAVE and self.dc is not None:
            raise ValueError("A dc is for a 'save' only")
        if self.roll is not EffectRoll.ATTACK and self.attack_bonus is not None:
            raise ValueError("An attack_bonus is for an 'attack' only")
        if self.weapon is not None:
            if not isinstance(self.weapon, WeaponAttack):
                raise ValueError(
                    f"weapon is a WeaponAttack, like WeaponAttack(melee=True),"
                    f" not {self.weapon!r}"
                )
            if self.roll is not EffectRoll.ATTACK or self.attack_bonus is not None:
                raise ValueError(
                    "A weapon is for an 'attack' whose bonus is the weapon's"
                )
            trigger = self.trigger
            if self.weapon.just_used and (
                trigger is None
                or trigger.event not in OWN_ATTACK_EVENTS
                or trigger.after
            ):
                raise ValueError(
                    "A weapon just used comes with a trigger on its owner's own"
                    " attack (hit, miss, or hit or miss) that names no after="
                )
        for name in ("reach_ft", "range_ft", "long_range_ft"):
            feet = getattr(self, name)
            if feet is None:
                continue
            if isinstance(feet, bool) or not isinstance(feet, int) or feet <= 0:
                raise ValueError(f"{name} is a number of feet, not {feet!r}")
            if self.roll is not EffectRoll.ATTACK:
                raise ValueError(f"{name} is for an 'attack' only")
        if self.long_range_ft is not None and (
            self.range_ft is None or self.long_range_ft <= self.range_ft
        ):
            raise ValueError(
                "long_range_ft comes with a shorter range_ft: range 80/320 ft. is"
                " range_ft=80, long_range_ft=320"
            )
        if any(not note.strip() for note in self.notes):
            raise ValueError("A note can't be empty")
        names = [condition.name for condition in self.conditions]
        if len(names) != len(set(names)):
            raise ValueError(f"A condition is named twice: {names}")
        ends = _condition_names("ends_conditions", self.ends_conditions)
        object.__setattr__(self, "ends_conditions", ends)
        needs = _condition_names("needs_conditions", self.needs_conditions)
        object.__setattr__(self, "needs_conditions", needs)
        if len(needs) != len(set(needs)):
            raise ValueError(f"A needed condition is named twice: {list(needs)}")
        if len(ends) != len(set(ends)):
            raise ValueError(f"A condition to end is named twice: {list(ends)}")
        if set(ends) & set(names):
            raise ValueError(
                f"It can't both give and end {sorted(set(ends) & set(names))}"
            )
        for field, points in (("healing", self.healing), ("temp_hp", self.temp_hp)):
            if points is not None and not isinstance(points, CombatHitPoints):
                raise ValueError(
                    f"{field} is a CombatHitPoints, like CombatHitPoints('2d4 + 3'),"
                    f" not {points!r}"
                )
        amounts = [
            bool(self.damage),
            self.healing is not None,
            self.temp_hp is not None,
        ]
        if sum(amounts) > 1:
            raise ValueError(
                "Only one of damage, healing and temp_hp: the rest go in notes"
            )
        if self.targets is not None:
            if not isinstance(self.targets, CombatTargets):
                raise ValueError(
                    f"targets is a CombatTargets, like CombatTargets(3, upcast=1),"
                    f" not {self.targets!r}"
                )
            if self.targets_self:
                raise ValueError("A use that goes on its user has no targets to count")

    def holds_concentration(self, source: bool) -> bool:
        """Whether using it holds Concentration, `source` being whether its
        source's does (its spell's own)."""
        return source if self.concentration is None else self.concentration

    def over(self, base: "CombatEffect") -> "CombatEffect":
        """`base` with whatever this effect sets instead (each field not at
        its default), and both their notes, this one's first: a feature's
        use that casts a spell, over the spell's own effect."""
        changes = {
            field.name: getattr(self, field.name)
            for field in attr.fields(type(self))
            if getattr(self, field.name) != field.default
        }
        changes["notes"] = self.notes + base.notes
        return attr.evolve(base, **changes)

    def to_dict(self) -> dict:
        """The effect as plain data, leaving out what's at its default: what
        a spell's combat effects file holds, and from_dict reads back."""
        return _compact(self)

    @classmethod
    def from_dict(cls, data: Any, where: str = "a combat effect") -> "CombatEffect":
        """The effect `data` describes: what to_dict writes, or what a saved
        fight's log holds (every field written, as combat/fight/encounter_log.py's
        encoder writes a dataclass, dice as their text).
        ValueError naming `where` and the field when anything is unknown,
        missing or of the wrong kind."""
        return _Reader(where).effect(data)


def _condition_names(
    field: str, conditions: tuple[Condition | str, ...]
) -> tuple[str, ...]:
    """`conditions` by name, as the effect's `field` keeps them
    (Condition.POISONED is "Poisoned"). ValueError for anything that isn't
    a name."""
    names = tuple(c.value if isinstance(c, Condition) else c for c in conditions)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError(f"{field} are condition names, not {names!r}")
    return names


def _check_cantrip(steps: tuple[tuple[int, Dice], ...]) -> None:
    if not steps:
        return
    if tuple(level for level, _ in steps) != CANTRIP_LEVELS:
        raise ValueError(f"cantrip needs one step at each of levels {CANTRIP_LEVELS}")
    for _, dice in steps:
        # The dice a cantrip grows to: one group, no flat part ("2d8").
        if len(dice.terms) != 1 or dice.bonus or dice.terms[0][0] < 1:
            raise ValueError(f"cantrip dice {str(dice)!r} is not dice like '2d8'")


def _compact(value: Any) -> Any:
    """`value` as JSON-ready data: a dataclass as a dict without its default
    fields, enums as their values, dice as their text, a cantrip's steps as
    {"5": "2d8", ...}, a modifier as modifier_to_dict writes it."""
    if isinstance(value, (Dice, HalfDamage)):
        return str(value)
    if isinstance(value, (Ability, DamageType, ActionType, CreatureSize, StrEnum)):
        return value.value
    if isinstance(value, MODIFIER_CLASSES):
        return modifier_to_dict(value)
    if isinstance(value, (CombatTrigger, CombatArea, CombatGates, RepeatSave)):
        return value.to_dict()
    if isinstance(
        value,
        (
            CombatEffect,
            CombatDamage,
            CombatHitPoints,
            CombatCondition,
            CombatInstances,
            CombatTargets,
            CombatRegain,
            CombatPush,
            WeaponAttack,
        ),
    ):
        data = {}
        for field in attr.fields(type(value)):
            item = getattr(value, field.name)
            if item == field.default:
                continue
            if field.name == "cantrip":
                data["cantrip"] = {str(level): _compact(step) for level, step in item}
            else:
                data[field.name] = _compact(item)
        return data
    if isinstance(value, tuple):
        return [_compact(item) for item in value]
    return value


_DAMAGE_KEYS = tuple(f.name for f in attr.fields(CombatDamage))
_HIT_POINTS_KEYS = tuple(f.name for f in attr.fields(CombatHitPoints))
_CONDITION_KEYS = tuple(f.name for f in attr.fields(CombatCondition))
_INSTANCES_KEYS = tuple(f.name for f in attr.fields(CombatInstances))
_TARGETS_KEYS = tuple(f.name for f in attr.fields(CombatTargets))
_REGAIN_KEYS = tuple(f.name for f in attr.fields(CombatRegain))
_PUSH_KEYS = tuple(f.name for f in attr.fields(CombatPush))
_WEAPON_KEYS = tuple(f.name for f in attr.fields(WeaponAttack))
# "condition": one condition, as logs before 2026-11-09 have it.
_EFFECT_KEYS = (*(f.name for f in attr.fields(CombatEffect)), "condition")


class _Reader:
    """Reads one effect's data, saying where and which field when it's wrong."""

    def __init__(self, where: str):
        self.where = where

    def fail(self, field: str, problem: str):
        raise ValueError(f"Invalid combat effect of {self.where}, {field}: {problem}")

    def mapping(self, value: Any, field: str, allowed: tuple[str, ...]) -> dict:
        if not isinstance(value, dict):
            self.fail(field, f"expected an object, got {value!r}")
        unknown = sorted(set(value) - set(allowed))
        if unknown:
            self.fail(field, f"unknown key(s) {unknown}, known: {list(allowed)}")
        return value

    def kind(self, value: Any, field: str, types: tuple[type, ...], default=None):
        """`value` if it's one of `types` (None gives `default`). A bool isn't
        an int here."""
        if value is None:
            return default
        if isinstance(value, bool) and bool not in types:
            self.fail(field, f"expected {types[0].__name__}, got {value!r}")
        if not isinstance(value, types):
            self.fail(field, f"expected {types[0].__name__}, got {value!r}")
        return value

    def enum(self, value: Any, field: str, enum_type):
        if value is None:
            return None
        try:
            return enum_type(value)
        except ValueError:
            known = [member.value for member in enum_type]
            self.fail(field, f"{value!r} is not one of {known}")

    def strings(self, value: Any, field: str) -> tuple[str, ...]:
        if value is None:
            return ()
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) for item in value
        ):
            self.fail(field, f"expected a list of text, got {value!r}")
        return tuple(value)

    def build(self, field: str, make, **kwargs):
        """make(**kwargs), with its own checks' ValueError saying where."""
        try:
            return make(**kwargs)
        except (ValueError, TypeError) as error:
            self.fail(field, str(error))

    def cantrip(self, value: Any, field: str, step_type: type = str) -> tuple:
        """{"5": step, "11": step, "17": step}, or a log's [[5, step], ...],
        each step a `step_type` (dice, or a count)."""
        if not value:
            return ()
        if isinstance(value, dict):
            pairs = list(value.items())
        elif isinstance(value, (list, tuple)):
            pairs = [tuple(pair) for pair in value]
        else:
            self.fail(
                field, f"expected {{'5': ..., '11': ..., '17': ...}}, got {value!r}"
            )
        steps = []
        for level, step in pairs:
            if not str(level).isdigit() or type(step) is not step_type:
                self.fail(
                    field, f"expected {{'5': ..., '11': ..., '17': ...}}, got {value!r}"
                )
            steps.append((int(level), step))
        return tuple(sorted(steps))

    def damage(self, value: Any, field: str) -> CombatDamage:
        data = self.mapping(value, field, _DAMAGE_KEYS)
        choices = self.strings(data.get("choices"), f"{field}.choices")
        return self.build(
            field,
            CombatDamage,
            dice=self.kind(data.get("dice"), f"{field}.dice", (str,), ""),
            damage_type=self.enum(
                data.get("damage_type"), f"{field}.damage_type", DamageType
            ),
            choices=tuple(
                self.enum(choice, f"{field}.choices", DamageType) for choice in choices
            ),
            upcast=self.kind(data.get("upcast"), f"{field}.upcast", (str,), ""),
            cantrip=self.cantrip(data.get("cantrip"), f"{field}.cantrip"),
            add_modifier=self.kind(
                data.get("add_modifier"), f"{field}.add_modifier", (bool,), False
            ),
            when=self.kind(data.get("when"), f"{field}.when", (str,), ""),
        )

    def hit_points(self, value: Any, field: str) -> CombatHitPoints | None:
        if value is None:
            return None
        if isinstance(value, str):  # how logs before 2026-11-08 kept it
            return self.build(field, CombatHitPoints, dice=value)
        data = self.mapping(value, field, _HIT_POINTS_KEYS)
        return self.build(
            field,
            CombatHitPoints,
            dice=self.kind(data.get("dice"), f"{field}.dice", (str,), ""),
            upcast=self.kind(data.get("upcast"), f"{field}.upcast", (str,), ""),
            add_modifier=self.kind(
                data.get("add_modifier"), f"{field}.add_modifier", (bool,), False
            ),
        )

    def condition(self, value: Any, field: str) -> CombatCondition:
        data = self.mapping(value, field, _CONDITION_KEYS)
        until = data.get("until")
        if until is not None:
            if not isinstance(until, (list, tuple)) or len(until) != 2:
                self.fail(f"{field}.until", f"expected [edge, whose], got {until!r}")
            until = (until[0], until[1])
        return self.build(
            field,
            CombatCondition,
            name=self.kind(data.get("name"), f"{field}.name", (str,), ""),
            until=until,
            duration_seconds=self.kind(
                data.get("duration_seconds"), f"{field}.duration_seconds", (int,)
            ),
            modifiers=self.modifiers(data.get("modifiers"), f"{field}.modifiers"),
        )

    def modifiers(self, value: Any, field: str) -> tuple[Modifier, ...]:
        """A condition's modifiers; none in data from before they existed."""
        if value is None:
            return ()
        if not isinstance(value, (list, tuple)):
            self.fail(field, f"expected a list, got {value!r}")
        return tuple(
            modifier_from_dict(item, f"{self.where}, {field}[{index}]")
            for index, item in enumerate(value)
        )

    def conditions(self, data: dict) -> tuple[CombatCondition, ...]:
        """Its "conditions", or the one "condition" an older log has."""
        if data.get("condition") is not None:
            if data.get("conditions"):
                self.fail("condition", "give 'conditions' or 'condition', not both")
            return (self.condition(data["condition"], "condition"),)
        value = data.get("conditions") or []
        if not isinstance(value, (list, tuple)):
            self.fail("conditions", f"expected a list, got {value!r}")
        return tuple(
            self.condition(item, f"conditions[{index}]")
            for index, item in enumerate(value)
        )

    def trigger(self, value: Any) -> CombatTrigger | None:
        """Its trigger; none in data from before triggers existed."""
        if value is None:
            return None
        data = self.mapping(value, "trigger", TRIGGER_KEYS)
        if "event" not in data:
            self.fail("trigger", "needs an event")
        flags = {
            name: self.kind(data.get(name), f"trigger.{name}", (bool,), default)
            for name, default in (
                ("optional", True),
                ("needs_damage", False),
                ("critical_only", False),
                ("once_per_turn", False),
                ("reaction", False),
                ("enemy_only", False),
                ("sees", False),
            )
        }
        return self.build(
            "trigger",
            CombatTrigger,
            event=self.enum(data["event"], "trigger.event", TriggerEvent),
            after=self.kind(data.get("after"), "trigger.after", (str,), ""),
            attacks=self.enum(data.get("attacks"), "trigger.attacks", AttackKind)
            or AttackKind.ANY,
            largest_target=self.enum(
                data.get("largest_target"), "trigger.largest_target", CreatureSize
            ),
            when=self.kind(data.get("when"), "trigger.when", (str,), ""),
            aim=self.enum(data.get("aim"), "trigger.aim", TriggerAim)
            or TriggerAim.TARGET,
            others_within_ft=self.kind(
                data.get("others_within_ft"), "trigger.others_within_ft", (int,), None
            ),
            within_ft=self.kind(
                data.get("within_ft"), "trigger.within_ft", (int,), None
            ),
            damage_types=tuple(
                self.enum(kind, "trigger.damage_types", DamageType)
                for kind in self.strings(
                    data.get("damage_types"), "trigger.damage_types"
                )
            ),
            **flags,
        )

    def instances(self, value: Any) -> CombatInstances | None:
        if value is None:
            return None
        data = self.mapping(value, "instances", _INSTANCES_KEYS)
        return self.build(
            "instances",
            CombatInstances,
            count=self.kind(data.get("count"), "instances.count", (int,), 0),
            upcast=self.kind(data.get("upcast"), "instances.upcast", (int,), 0),
            cantrip=self.cantrip(data.get("cantrip"), "instances.cantrip", int),
            noun=self.kind(data.get("noun"), "instances.noun", (str,), ""),
        )

    def regains(self, value: Any) -> tuple[CombatRegain, ...]:
        """The feature uses it gives back; none in data from before."""
        if value is None:
            return ()
        if not isinstance(value, (list, tuple)):
            self.fail("regains", f"expected a list, got {value!r}")
        regains = []
        for index, item in enumerate(value):
            where = f"regains[{index}]"
            data = self.mapping(item, where, _REGAIN_KEYS)
            regains.append(
                self.build(
                    where,
                    CombatRegain,
                    feature=self.kind(
                        data.get("feature"), f"{where}.feature", (str,), ""
                    ),
                    up_to=self.kind(data.get("up_to"), f"{where}.up_to", (int,)),
                    count=self.kind(data.get("count"), f"{where}.count", (int,)),
                )
            )
        return tuple(regains)

    def push(self, value: Any) -> CombatPush | None:
        """How far it moves its targets; none in data from before."""
        if value is None:
            return None
        data = self.mapping(value, "push", _PUSH_KEYS)
        return self.build(
            "push",
            CombatPush,
            feet=self.kind(data.get("feet"), "push.feet", (int,), 0),
            up_to=self.kind(data.get("up_to"), "push.up_to", (bool,), False),
            toward=self.kind(data.get("toward"), "push.toward", (bool,), False),
            largest=self.enum(data.get("largest"), "push.largest", CreatureSize),
        )

    def targets(self, value: Any) -> CombatTargets | None:
        if value is None:
            return None
        data = self.mapping(value, "targets", _TARGETS_KEYS)
        return self.build(
            "targets",
            CombatTargets,
            count=self.kind(data.get("count"), "targets.count", (int,), 0),
            upcast=self.kind(data.get("upcast"), "targets.upcast", (int,), 0),
        )

    def effect(self, value: Any) -> CombatEffect:
        data = self.mapping(value, "effect", _EFFECT_KEYS)
        damage = data.get("damage") or []
        if not isinstance(damage, (list, tuple)):
            self.fail("damage", f"expected a list, got {damage!r}")
        return self.build(
            "effect",
            CombatEffect,
            name=self.kind(data.get("name"), "name", (str,), ""),
            roll=self.enum(data.get("roll"), "roll", EffectRoll) or EffectRoll.NONE,
            save_ability=self.enum(data.get("save_ability"), "save_ability", Ability),
            dc=self.kind(data.get("dc"), "dc", (int,)),
            half_on_success=self.kind(
                data.get("half_on_success"), "half_on_success", (bool,), False
            ),
            repeat_save=self.repeat_save(data.get("repeat_save")),
            attack_bonus=self.kind(data.get("attack_bonus"), "attack_bonus", (int,)),
            damage=tuple(
                self.damage(part, f"damage[{index}]")
                for index, part in enumerate(damage)
            ),
            healing=self.hit_points(data.get("healing"), "healing"),
            temp_hp=self.hit_points(data.get("temp_hp"), "temp_hp"),
            conditions=self.conditions(data),
            ends_conditions=self.strings(
                data.get("ends_conditions"), "ends_conditions"
            ),
            needs_conditions=self.strings(
                data.get("needs_conditions"), "needs_conditions"
            ),
            targets_self=self.kind(
                data.get("targets_self"), "targets_self", (bool,), False
            ),
            targets=self.targets(data.get("targets")),
            instances=self.instances(data.get("instances")),
            action_type=self.enum(data.get("action_type"), "action_type", ActionType),
            concentration=self.kind(
                data.get("concentration"), "concentration", (bool,)
            ),
            spends_use=self.kind(data.get("spends_use"), "spends_use", (bool,), True),
            uses_spent=self.kind(data.get("uses_spent"), "uses_spent", (int,), 1),
            uses_per_long_rest=self.kind(
                data.get("uses_per_long_rest"), "uses_per_long_rest", (int,), 0
            ),
            spell=self.kind(data.get("spell"), "spell", (str,)),
            notes=self.strings(data.get("notes"), "notes"),
            trigger=self.trigger(data.get("trigger")),
            damage_reduction=self.kind(
                data.get("damage_reduction"), "damage_reduction", (str,)
            ),
            drops_to=self.kind(data.get("drops_to"), "drops_to", (int,), 0),
            regains=self.regains(data.get("regains")),
            reroll_save=self.kind(data.get("reroll_save"), "reroll_save", (int,)),
            push=self.push(data.get("push")),
            area=self.area(data.get("area")),
            ignores_cover=self.kind(
                data.get("ignores_cover"), "ignores_cover", (bool,), False
            ),
            reach_ft=self.kind(data.get("reach_ft"), "reach_ft", (int,)),
            range_ft=self.kind(data.get("range_ft"), "range_ft", (int,)),
            long_range_ft=self.kind(data.get("long_range_ft"), "long_range_ft", (int,)),
            gates=self.gates(data.get("gates")),
            weapon=self.weapon(data.get("weapon")),
        )

    def weapon(self, value: Any) -> WeaponAttack | None:
        """The weapon its attack is made with; none in data from before."""
        if value is None:
            return None
        data = self.mapping(value, "weapon", _WEAPON_KEYS)
        flags = {
            name: self.kind(data.get(name), f"weapon.{name}", (bool,), False)
            for name in ("melee", "proficient", "spellcasting", "unarmed", "just_used")
        }
        return self.build(
            "weapon",
            WeaponAttack,
            damage_type=self.enum(
                data.get("damage_type"), "weapon.damage_type", DamageType
            ),
            **flags,
        )

    def repeat_save(self, value: Any) -> bool | RepeatSave:
        """True, False, or a RepeatSave's dict (to_dict, or asdict's)."""
        if value is None or isinstance(value, bool):
            return bool(value)
        data = self.mapping(value, "repeat_save", ("on_damage", "on_fail"))
        return self.build(
            "repeat_save",
            RepeatSave,
            on_damage=self.enum(
                data.get("on_damage"), "repeat_save.on_damage", RollMode
            ),
            on_fail=self.strings(data.get("on_fail"), "repeat_save.on_fail"),
        )

    def gates(self, value: Any) -> CombatGates | None:
        """Who it works on and its save gates; none in data from before."""
        if value is None:
            return None
        try:
            return CombatGates.from_dict(value, self.where)
        except ValueError as error:
            self.fail("gates", str(error))

    def area(self, value: Any) -> CombatArea | None:
        """Its area of effect; none in data from before."""
        if value is None:
            return None
        try:
            return CombatArea.from_dict(value, self.where)
        except ValueError as error:
            self.fail("area", str(error))
