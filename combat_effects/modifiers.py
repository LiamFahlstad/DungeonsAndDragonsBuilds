"""What something a creature has does to the rolls made by or against it, its
Armor Class and the damage it takes, while it has it: the vocabulary of lasting
effects (Notes/active/combat-effects-plan/, Phase 3). The rules conditions are
written in it (combat_effects/rules_conditions.py); spells and features will be
too. The combat simulator reads it (combat/lasting_effects/), so content never imports
Combat. A badge's triggers (AtTurnStart, AtTurnEnd: what it does as a turn
starts or ends) are in the same list, as they are what it does too.

Each modifier is what one sentence of the rules says. One the simulator can't
decide by itself has a `when`, said as what follows "if": it is shown to the
GM next to the roll, not counted. Whether one of an attack's two creatures
sees the other isn't a `when` but a field (`sight`: Invisible's "the
attacker can't see it"), which the battle map's sight settles when it knows
(combat/lasting_effects/roll_plans.py) and which is said to the GM otherwise. How
far the attacker is isn't a `when` either but fields (`within_ft`,
`farther_than_ft`: Prone's "if the attacker is within 5 feet of it"),
which the battle map's distance settles when both creatures are on it
(combat/lasting_effects/modifiers.py, settled_by_distance), and which are said to
the GM otherwise (attacker_distance_text). Anything
that changes no roll, AC, Hit Point maximum, Speed, size or damage is a Note.

modifier_to_dict() and modifier_from_dict() are a modifier as plain data, the
way a fight's log keeps the ones a lasting effect gives (Bless's D20Bonus):
its type's name and the fields not at their default, enums as their values,

    {"type": "D20Bonus", "tests": ["attack roll", "saving throw"], "amount": "1d4"}
"""

from enum import Enum, StrEnum
from typing import Any, NoReturn

import attr

from rules.abilities import Ability
from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.dice import Dice
from combat_effects.standard_action import StandardAction


class D20Test(StrEnum):
    """The d20 rolls a modifier changes. Initiative is a Dexterity check, but
    the rules name it on its own (Incapacitated, Invisible)."""

    ATTACK_ROLL = "attack roll"
    SAVING_THROW = "saving throw"
    ABILITY_CHECK = "ability check"
    INITIATIVE = "initiative"


# Every D20 Test, which is what the rules mean by "D20 Tests" (Exhaustion).
D20_TESTS = (D20Test.ATTACK_ROLL, D20Test.SAVING_THROW, D20Test.ABILITY_CHECK)


class RollMode(StrEnum):
    """Two d20s, the higher or the lower counting. The same text as the
    combat UI's roll modes, so they compare equal."""

    ADVANTAGE = "Advantage"
    DISADVANTAGE = "Disadvantage"


class SightGate(StrEnum):
    """What a modifier on attack rolls asks of sight, as what follows "if":
    whether the attacker sees "it", or the target does. "It" is the
    modifier's bearer: the target, for its AttacksAgainst (Faerie Fire's
    "the attacker can see it"), and the attacker, for its own D20Mode
    (Invisible's "the target can't see it")."""

    ATTACKER_SEES = "the attacker can see it"
    ATTACKER_DOESNT_SEE = "the attacker can't see it"
    TARGET_SEES = "the target can see it"
    TARGET_DOESNT_SEE = "the target can't see it"

    @property
    def attackers(self) -> bool:
        """Whether it asks of the attacker's sight (else of the target's)."""
        return self in (SightGate.ATTACKER_SEES, SightGate.ATTACKER_DOESNT_SEE)

    @property
    def sees(self) -> bool:
        """Whether it holds when that one sees (else when it doesn't)."""
        return self in (SightGate.ATTACKER_SEES, SightGate.TARGET_SEES)


def _check_sight(modifier: "D20Mode | AttacksAgainst") -> None:
    if modifier.sight is not None and not isinstance(modifier.sight, SightGate):
        raise ValueError(f"sight is a SightGate or None, got {modifier.sight!r}")


def _check_tests(tests: tuple[D20Test, ...], abilities: tuple[Ability, ...]):
    if not tests:
        raise ValueError("A modifier on d20 rolls needs at least one D20Test")
    if abilities and not set(tests) <= {
        D20Test.SAVING_THROW,
        D20Test.ABILITY_CHECK,
    }:
        raise ValueError("Only saving throws and ability checks have abilities")


def _check_once(modifier):
    if not isinstance(modifier.once, bool):
        raise ValueError(f"once is True or False, got {modifier.once!r}")


def _check_feet(feet: Any, what: str) -> None:
    """ValueError unless `feet` is None or a distance above 0."""
    if feet is not None and (
        not isinstance(feet, int) or isinstance(feet, bool) or feet <= 0
    ):
        raise ValueError(f"{what} is feet above 0 or None, got {feet!r}")


def _check_attacker_distance(modifier) -> None:
    name = type(modifier).__name__
    _check_feet(modifier.within_ft, f"A {name}'s within_ft")
    _check_feet(modifier.farther_than_ft, f"A {name}'s farther_than_ft")
    if modifier.within_ft is not None and modifier.farther_than_ft is not None:
        raise ValueError(f"A {name} has within_ft or farther_than_ft, not both")


def attacker_distance_text(modifier: "AttackerDistance") -> str:
    """What a modifier asks of the attacker's distance, as what follows "if"
    ("the attacker is within 5 feet of it", "the attacker is farther than 5
    feet"), with its `when` after it; its `when` alone for one that asks
    no distance."""
    parts = []
    within = modifier.within_ft
    farther = modifier.farther_than_ft
    if within is not None:
        parts.append(f"the attacker is within {within} feet of it")
    if farther is not None:
        parts.append(f"the attacker is farther than {farther} feet")
    if modifier.when:
        parts.append(modifier.when)
    return " and ".join(parts)


@attr.frozen
class D20Mode:
    """Its own `tests` have Advantage or Disadvantage: of these `abilities`
    only, if any are given ("Disadvantage on Dexterity saving throws").
    `once`: only its next attack roll ("Disadvantage on the next attack roll
    it makes": Sap, Vicious Mockery); the badge ends once that roll is made.

    What a saving throw is against, which the simulator knows where it rolls
    one (combat/lasting_effects/always_on.py, SaveAgainst), and which settles these
    as a distance settles AttacksAgainst's: `against_spells` (Magic
    Resistance: "saving throws against spells and other magical effects"),
    `against_conditions` ("saving throws you make to avoid or end the
    Frightened condition": Brave), `concentration` ("Constitution saving
    throws that you make to maintain Concentration": War Caster). Where it
    isn't known it's said to the GM, as a `when` is. `unless_conditions`:
    not while its bearer has one of them (Danger Sense: "unless you have the
    Incapacitated condition"). `sight`: only if the target sees its bearer,
    or doesn't (Invisible's Advantage), which the battle map's sight
    settles."""

    tests: tuple[D20Test, ...]
    mode: RollMode
    abilities: tuple[Ability, ...] = ()
    when: str = ""
    once: bool = False
    against_spells: bool = False
    against_conditions: tuple[Condition, ...] = ()
    concentration: bool = False
    unless_conditions: tuple[Condition, ...] = ()
    sight: SightGate | None = None

    def __attrs_post_init__(self):
        _check_tests(self.tests, self.abilities)
        _check_once(self)
        _check_sight(self)
        if self.once and self.tests != (D20Test.ATTACK_ROLL,):
            raise ValueError("once is for a D20Mode of attack rolls only")
        gates = self.against_spells or self.against_conditions or self.concentration
        if gates and self.tests != (D20Test.SAVING_THROW,):
            raise ValueError(
                "against_spells, against_conditions and concentration are for"
                " a D20Mode of saving throws only"
            )
        if self.concentration and self.abilities not in ((), (Ability.CONSTITUTION,)):
            raise ValueError("A Concentration save is a Constitution saving throw")


@attr.frozen
class AttacksAgainst:
    """Attack rolls against it have Advantage or Disadvantage. Only by an
    attacker within `within_ft` feet of it, or farther than
    `farther_than_ft` (Prone's "if the attacker is within 5 feet of it.
    Otherwise, ..."), which the battle map's distance settles
    (attacker_distance_text says it to the GM otherwise). `by_caster`:
    only those made by the creature that gave it (Vex: "your next attack
    roll against that creature"). `once`: only the next such attack roll
    (Guiding Bolt, Vex); the badge ends once that roll is made.
    `seen_attacker`: only against an attacker its bearer can see (the Dodge
    action): counted, except against an Invisible attacker or for a Blinded
    bearer, where it's only noted, since sight is the GM's to judge then.
    `by_allies`: only attack rolls by the giver's allies, not by the giver
    (the Help action: "the next attack roll by one of your allies").
    `sight`: only if the attacker sees it, or doesn't (Invisible's
    Disadvantage, Faerie Fire's Advantage), which the battle map's sight
    settles."""

    mode: RollMode
    when: str = ""
    by_caster: bool = False
    once: bool = False
    seen_attacker: bool = False
    by_allies: bool = False
    within_ft: int | None = None
    farther_than_ft: int | None = None
    sight: SightGate | None = None

    def __attrs_post_init__(self):
        _check_once(self)
        _check_attacker_distance(self)
        _check_sight(self)
        if not isinstance(self.by_caster, bool):
            raise ValueError(f"by_caster is True or False, got {self.by_caster!r}")
        if not isinstance(self.by_allies, bool):
            raise ValueError(f"by_allies is True or False, got {self.by_allies!r}")
        if self.by_allies and self.by_caster:
            raise ValueError("by_caster and by_allies can't both be set")
        if not isinstance(self.seen_attacker, bool):
            raise ValueError(
                f"seen_attacker is True or False, got {self.seen_attacker!r}"
            )


@attr.frozen
class AutoFail:
    """It automatically fails its `tests` (of these `abilities`, if given)."""

    tests: tuple[D20Test, ...]
    abilities: tuple[Ability, ...] = ()
    when: str = ""

    def __attrs_post_init__(self):
        _check_tests(self.tests, self.abilities)


@attr.frozen
class D20Bonus:
    """A number or dice added to its `tests`: "1d4" (Bless), "-1d4" (Bane),
    "-2". `per_level`: that much for each level it has (Exhaustion)."""

    tests: tuple[D20Test, ...]
    amount: Dice = attr.field(converter=Dice.coerce)
    abilities: tuple[Ability, ...] = ()
    per_level: bool = False
    when: str = ""

    def __attrs_post_init__(self):
        _check_tests(self.tests, self.abilities)


@attr.frozen
class CriticalHitsAgainst:
    """An attack roll that hits it is a Critical Hit: only one by an
    attacker within `within_ft` feet of it, when given (Paralyzed's "if the
    attacker is within 5 feet of you"), or farther than `farther_than_ft`."""

    when: str = ""
    within_ft: int | None = None
    farther_than_ft: int | None = None

    def __attrs_post_init__(self):
        _check_attacker_distance(self)


@attr.frozen
class ArmorClass:
    """What it adds to its AC (Shield of Faith's 2)."""

    bonus: int


def _check_whole_number(modifier, name: str):
    value = getattr(modifier, name)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(
            f"A {type(modifier).__name__}'s {name} is a whole number, got {value!r}"
        )


@attr.frozen
class ArmorClassBase:
    """Its base AC becomes `base` plus these abilities' modifiers: Mage
    Armor's 13 + Dexterity. It counts only when that beats the AC it has
    (its stat block's or sheet's, which already counts its armor): there is
    one way to work out an AC, and the best one is used. What the target
    must be when it's given ("who isn't wearing armor") is the GM's to check
    then."""

    base: int
    abilities: tuple[Ability, ...] = ()

    def __attrs_post_init__(self):
        _check_whole_number(self, "base")


@attr.frozen
class ArmorClassMinimum:
    """Its AC is at least `value`, whatever adds to it: Barkskin's "an Armor
    Class of 17 if its AC is lower than that". Cover still adds to it."""

    value: int

    def __attrs_post_init__(self):
        _check_whole_number(self, "value")


def _at_least_one(amount: Dice) -> bool:
    """Whether every roll of `amount` is 1 or more: "1d6", "2", not "0",
    "-1d6" or "1d6 - 2"."""
    return amount.minimum >= 1


@attr.frozen
class HitPointMaximum:
    """Its Hit Point maximum changes by `amount` while it has this, and its
    current Hit Points by the same when it's given: Aid's "Hit Point maximum
    and current Hit Points increase by 5", "and 5 more per slot level above
    2" (`upcast`); Heroes' Feast's 2d10. Dice are rolled once, as it's
    given, and the badge keeps the number. When it ends, its current Hit
    Points are no more than its maximum."""

    amount: Dice = attr.field(converter=Dice.coerce)
    upcast: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)

    def __attrs_post_init__(self):
        # All up or all down, so the upcast goes the same way.
        if not (_at_least_one(self.amount) or _at_least_one(-self.amount)):
            raise ValueError(
                f"A HitPointMaximum needs an amount like '5', '2d10' or '-5',"
                f" got {str(self.amount)!r}"
            )
        if self.upcast is not None and not _at_least_one(self.upcast):
            raise ValueError(
                f"A HitPointMaximum's upcast is like '5' or '1d8', got"
                f" {str(self.upcast)!r}"
            )

    @property
    def rolled(self) -> bool:
        """Whether it's a number already: what a badge keeps."""
        return self.amount.is_flat and self.upcast is None


@attr.frozen
class Speed:
    """What it does to its Speed, and so to every special speed it has (Rules
    Glossary, Speed: "any special speed you have increases or decreases by an
    equal amount", "if your Speed is halved ... your Fly Speed is also
    halved"): `bonus` feet more or less (Longstrider's 10, Ray of Frost's
    -10), then times `multiplier` (Haste's 2, a halving's 0.5), or `set_to`
    that many feet whatever else changes it (a Speed of 0). Shown, not
    counted: the simulator moves nothing."""

    bonus: int = 0
    multiplier: int | float = 1
    set_to: int | None = None

    def __attrs_post_init__(self):
        _check_whole_number(self, "bonus")
        if (
            not isinstance(self.multiplier, (int, float))
            or isinstance(self.multiplier, bool)
            or self.multiplier <= 0
        ):
            raise ValueError(
                f"A Speed's multiplier is a number above 0 (2, 0.5), got"
                f" {self.multiplier!r}"
            )
        if self.set_to is not None:
            _check_whole_number(self, "set_to")
            if self.set_to < 0:
                raise ValueError(f"A Speed can't be set below 0, got {self.set_to}")
            if self.bonus or self.multiplier != 1:
                raise ValueError("A Speed set_to a number takes no bonus or multiplier")
        elif not self.bonus and self.multiplier == 1:
            raise ValueError("A Speed needs a bonus, a multiplier or a set_to")


@attr.frozen
class Size:
    """What it does to its size: `steps` categories larger (Enlarge's 1) or
    smaller (Reduce's -1), never past Tiny or Gargantuan, or it `becomes` a
    size (Large Form's Large), before any steps."""

    steps: int = 0
    becomes: CreatureSize | None = None

    def __attrs_post_init__(self):
        _check_whole_number(self, "steps")
        if self.becomes is not None:
            try:
                object.__setattr__(self, "becomes", CreatureSize(self.becomes))
            except ValueError:
                raise ValueError(
                    f"A Size becomes a CreatureSize, got {self.becomes!r}"
                ) from None
        elif not self.steps:
            raise ValueError("A Size needs steps or a size it becomes")


# The actions a Movement's `after` can name: taken on its turn, they turn it
# on for the rest of that turn.
MOVEMENT_AFTER = (StandardAction.DASH, StandardAction.DISENGAGE)


@attr.frozen
class Movement:
    """How it moves among other creatures and over the ground, which the
    combat UI's battle map counts (combat/arena/arena.py); each field is one
    rule, and several Movements add up:

    - `past_larger`: it can move through the space of any creature larger
      than it (Halfling Nimbleness);
    - `through_creatures`: through any creature's space (Incorporeal
      Movement: "move through other creatures ... as if they were Difficult
      Terrain"; an enemy's space is Difficult Terrain anyway);
    - `through_objects`: through walls and objects that block movement, each
      Difficult Terrain to it, and it can end a move inside one (Incorporeal
      Movement: "if it ends its turn inside an object");
    - `shares_space`: it can end a move in another creature's space, and
      others in its (Swarm: "can occupy another creature's space and vice
      versa");
    - `ignores_difficult`: Difficult Terrain costs it no extra movement
      (Freedom of Movement), or only for the rest of a turn it took the
      action `after` names (Speedy: "When you take the Dash action on your
      turn");
    - `climbs`: climbing costs it no extra movement, as a Climb Speed equal
      to its Speed (Athlete, Spider Climb);
    - `stands_up_ft`: righting itself from Prone costs this many feet of
      movement, not half its Speed (Athlete's Hop Up: 5);
    - `fly_ft`, `swim_ft`: it has a Fly Speed or a Swim Speed of that many
      feet (Fly: "a Fly Speed of 60 feet"), and `flies`, `swims` one equal
      to its Speed (a species' wings); the battle map lets it move by it
      (combat/arena/speeds.py);
    - `hovers`: it can hover, so it doesn't fall while flying when it's
      Prone, Incapacitated or its Fly Speed is 0 (Rules Glossary, Flying;
      Fly: "can hover")."""

    past_larger: bool = False
    through_creatures: bool = False
    through_objects: bool = False
    shares_space: bool = False
    ignores_difficult: bool = False
    after: StandardAction | None = None
    climbs: bool = False
    stands_up_ft: int | None = None
    fly_ft: int | None = None
    flies: bool = False
    swim_ft: int | None = None
    swims: bool = False
    hovers: bool = False

    def __attrs_post_init__(self):
        if self.after is not None and self.after not in MOVEMENT_AFTER:
            raise ValueError(
                f"A Movement's after is one of {MOVEMENT_AFTER}, got {self.after!r}"
            )
        if self.after is not None and not self.ignores_difficult:
            raise ValueError("A Movement's after is when it ignores_difficult")
        if self.stands_up_ft is not None:
            _check_whole_number(self, "stands_up_ft")
            if self.stands_up_ft < 0:
                raise ValueError(
                    f"A Movement's stands_up_ft is 0 or more, got {self.stands_up_ft}"
                )
        for name in ("fly_ft", "swim_ft"):
            if getattr(self, name) is not None:
                _check_whole_number(self, name)
                if getattr(self, name) <= 0:
                    raise ValueError(
                        f"A Movement's {name} is above 0, got {getattr(self, name)}"
                    )
        if not any(
            getattr(self, field.name) != field.default
            for field in attr.fields(type(self))
        ):
            raise ValueError("A Movement needs at least one rule")


@attr.frozen
class Vision:
    """What it sees by, or how it's seen, which the combat UI's battle map
    counts (combat/arena/senses.py); each field is one rule:

    - `darkvision_ft`, `blindsight_ft`, `truesight_ft`: it has that sense
      out to that many feet (Darkvision: "Darkvision with a range of 150
      feet"), on top of its own (the longest counts);
    - `sees_invisible`: it sees creatures that have the Invisible condition
      (See Invisibility: "as if they were visible");
    - `outlined`: it can't benefit from the Invisible condition (Faerie
      Fire)."""

    darkvision_ft: int | None = None
    blindsight_ft: int | None = None
    truesight_ft: int | None = None
    sees_invisible: bool = False
    outlined: bool = False

    def ranges(self) -> dict[Sense, int]:
        """The senses it gives, each's range in feet ({DARKVISION: 150} for
        the Darkvision spell); none for the ones it doesn't give."""
        given = {
            Sense.DARKVISION: self.darkvision_ft,
            Sense.BLINDSIGHT: self.blindsight_ft,
            Sense.TRUESIGHT: self.truesight_ft,
        }
        return {sense: feet for sense, feet in given.items() if feet is not None}

    def __attrs_post_init__(self):
        for name in ("darkvision_ft", "blindsight_ft", "truesight_ft"):
            if getattr(self, name) is not None:
                _check_whole_number(self, name)
                if getattr(self, name) <= 0:
                    raise ValueError(
                        f"A Vision's {name} is above 0, got {getattr(self, name)}"
                    )
        if not any(
            getattr(self, field.name) != field.default
            for field in attr.fields(type(self))
        ):
            raise ValueError("A Vision needs at least one rule")


@attr.frozen
class Resistance:
    """Resistance to damage of these types; to all damage if none are given."""

    damage_types: tuple[DamageType, ...] = ()


@attr.frozen
class DamageImmunity:
    """Immunity to damage of these types (it takes none); to all damage if
    none are given. No 2024 spell gives one for a while; a monster's or a
    homebrew effect can."""

    damage_types: tuple[DamageType, ...] = ()


@attr.frozen
class Vulnerability:
    """Vulnerability to damage of these types (it takes double, after any
    Resistance); to all damage if none are given."""

    damage_types: tuple[DamageType, ...] = ()


class AttackKind(StrEnum):
    """The attacks something comes with: any attack roll's (Hunter's Mark,
    Hex), or only a weapon attack's, "an attack roll made with a weapon"
    (Divine Favor), which an Unarmed Strike or a spell attack isn't. A
    trigger (combat_triggers.py) can also ask for a melee or a ranged attack,
    an Unarmed Strike or a spell attack; extra damage takes ANY and WEAPON
    only, which is all hit_plan reads."""

    ANY = "attack roll"
    WEAPON = "weapon attack"
    MELEE = "melee attack"
    RANGED = "ranged attack"
    UNARMED = "unarmed strike"
    SPELL = "spell attack"


# What extra damage can come with: hit_plan reads no other kind.
EXTRA_DAMAGE_ATTACKS = (AttackKind.ANY, AttackKind.WEAPON)


def _check_extra_damage(modifier):
    name = type(modifier).__name__
    if not _at_least_one(modifier.amount):
        raise ValueError(
            f"A {name} needs an amount like '1d6' or '2', got"
            f" {str(modifier.amount)!r}"
        )
    if not isinstance(modifier.damage_type, DamageType):
        raise ValueError(
            f"A {name} needs a DamageType, like DamageType.FORCE,"
            f" got {modifier.damage_type!r}"
        )
    if not isinstance(modifier.attacks, AttackKind):
        raise ValueError(
            f"A {name}'s attacks is an AttackKind, got {modifier.attacks!r}"
        )
    if modifier.attacks not in EXTRA_DAMAGE_ATTACKS:
        raise ValueError(
            f"A {name}'s attacks is {AttackKind.ANY.name} or"
            f" {AttackKind.WEAPON.name}, got {modifier.attacks.name}"
        )


@attr.frozen
class ExtraDamageFrom:
    """On the target: hits on it by whoever gave it the effect this is on
    (its caster) deal `amount` more `damage_type` damage, with `attacks` of
    that kind: Hunter's Mark's 1d6 Force, Hex's 1d6 Necrotic. Its dice are
    doubled on a Critical Hit, as the attack's own are."""

    amount: Dice = attr.field(converter=Dice.coerce)
    damage_type: DamageType
    attacks: AttackKind = AttackKind.ANY
    when: str = ""

    def __attrs_post_init__(self):
        _check_extra_damage(self)


@attr.frozen
class ExtraDamageOnHit:
    """On the attacker: its hits deal `amount` more `damage_type` damage,
    with `attacks` of that kind: Divine Favor's 1d4 Radiant with weapons.
    Its dice are doubled on a Critical Hit, as the attack's own are."""

    amount: Dice = attr.field(converter=Dice.coerce)
    damage_type: DamageType
    attacks: AttackKind = AttackKind.ANY
    when: str = ""

    def __attrs_post_init__(self):
        _check_extra_damage(self)


@attr.frozen
class ConditionImmunity:
    """It can't be given these conditions while it has this."""

    conditions: tuple[Condition, ...]


@attr.frozen
class HasConditions:
    """It has these conditions too, with all they do ("You have the
    Incapacitated condition")."""

    conditions: tuple[Condition, ...]


@attr.frozen
class Note:
    """What it does that the simulator doesn't work out: shown, not counted."""

    text: str


class WhoseTurn(StrEnum):
    """The turns a trigger comes with: those of whoever has the badge
    (Heroism's target), or those of each creature not on its side (Spirit
    Guardians, on its caster, for the creatures around it)."""

    BEARER = "bearer"
    ENEMY = "enemy"


def _check_trigger(trigger):
    name = type(trigger).__name__
    if not isinstance(trigger.effect, str) or not trigger.effect.strip():
        raise ValueError(f"An {name} needs the name of the effect it uses")
    if not isinstance(trigger.whose, WhoseTurn):
        raise ValueError(f"An {name}'s whose is a WhoseTurn, got {trigger.whose!r}")


@attr.frozen
class AtTurnStart:
    """As each turn of `whose` starts, the badge's caster uses `effect` (the
    name of another of its source's combat effects, one that spends no use)
    on whoever's turn it is: Heroism's Temporary Hit Points. The simulator
    gives Hit Points itself; an effect that rolls or deals damage, or one with
    a `when` (said as what follows "if": "it starts its turn in the
    Emanation"), is a prompt in the turn column, which opens the Custom
    Effect dialog with it picked."""

    effect: str
    whose: WhoseTurn = WhoseTurn.BEARER
    when: str = ""

    def __attrs_post_init__(self):
        _check_trigger(self)


@attr.frozen
class AtTurnEnd:
    """The same as a turn of `whose` ends: Spirit Guardians' save for a
    creature that "ends its turn there"."""

    effect: str
    whose: WhoseTurn = WhoseTurn.BEARER
    when: str = ""

    def __attrs_post_init__(self):
        _check_trigger(self)


@attr.frozen
class WhenHit:
    """As a creature hits its bearer with an attack roll of the `attacks`
        kind, once the hit's damage is dealt, the bearer uses `effect` (the name
        of another of the badge's source's combat effects, one that spends no
        use) on that creature: Armor of Agathys' "If a creature hits you with a
        melee attack roll ..., the creature takes 5 Cold damage", Fire Shield's
        2d8. Applied by itself when the attack is surely of that kind and there's
        no `when`, and the attacker within `within_ft` feet of its bearer, when
    given (Fire Shield's "within 5 feet of you"), as the battle map's distance
    settles; otherwise the GM is asked.
        `levels_up` is kept as the badge is given: the slot levels the spell was
        cast with above its own, which the effect's upcast counts (Armor of
        Agathys' 5 more Cold damage per level)."""

    effect: str
    attacks: AttackKind = AttackKind.MELEE
    when: str = ""
    levels_up: int = 0
    within_ft: int | None = None

    def __attrs_post_init__(self):
        if not isinstance(self.effect, str) or not self.effect.strip():
            raise ValueError("A WhenHit needs the name of the effect it uses")
        _check_feet(self.within_ft, "A WhenHit's within_ft")
        if not isinstance(self.attacks, AttackKind):
            raise ValueError(
                f"A WhenHit's attacks is an AttackKind, got {self.attacks!r}"
            )
        if (
            isinstance(self.levels_up, bool)
            or not isinstance(self.levels_up, int)
            or self.levels_up < 0
        ):
            raise ValueError(
                f"A WhenHit's levels_up is 0 or more, got {self.levels_up!r}"
            )


Trigger = AtTurnStart | AtTurnEnd
TRIGGER_CLASSES = (AtTurnStart, AtTurnEnd)


class EndEvent(StrEnum):
    """What happens to a badge's bearer that ends the badge early, each as
    the fight sees it (combat/fight/cascade.py, end_when; plan step 9.6)."""

    TAKES_DAMAGE = "takes damage"
    DEALS_DAMAGE = "deals damage"
    ATTACKS = "makes an attack roll"
    CASTS_SPELL = "casts a spell"
    INCAPACITATED = "has the Incapacitated condition"
    NO_TEMP_HP = "has no Temporary Hit Points left"


@attr.frozen
class EndsWhen:
    """The badge ends early as its bearer does one of `events`
    (Invisibility: "The spell ends early immediately after the target makes
    an attack roll, deals damage, or casts a spell"; Sleep: it wakes as it
    takes damage), in the same undo step as what ended it."""

    events: tuple[EndEvent, ...]

    def __attrs_post_init__(self):
        if not self.events or not all(isinstance(e, EndEvent) for e in self.events):
            raise ValueError(f"EndsWhen needs EndEvents, got {self.events!r}")


@attr.frozen
class Evasion:
    """On a saving throw of `ability` against an effect that deals only half
    damage on a success: no damage on a success, half on a failure (the
    Rogue's and Monk's Evasion: "you instead take no damage if you succeed
    on the saving throw and only half damage if you fail"). Not while its
    bearer has one of `unless_conditions` ("You can't use this feature if
    you have the Incapacitated condition")."""

    ability: Ability = Ability.DEXTERITY
    unless_conditions: tuple[Condition, ...] = (Condition.INCAPACITATED,)


Modifier = (
    D20Mode
    | AttacksAgainst
    | AutoFail
    | D20Bonus
    | CriticalHitsAgainst
    | ArmorClass
    | ArmorClassBase
    | ArmorClassMinimum
    | HitPointMaximum
    | Speed
    | Size
    | Movement
    | Vision
    | Resistance
    | DamageImmunity
    | Vulnerability
    | ExtraDamageFrom
    | ExtraDamageOnHit
    | ConditionImmunity
    | HasConditions
    | Note
    | AtTurnStart
    | AtTurnEnd
    | WhenHit
    | Evasion
    | EndsWhen
)

# What some modifiers share, by field (Notes/active/getattr-cleanup-plan.md, step
# 2.1). Check one with isinstance, which the type checker narrows on, not
# with getattr. tests/combat/lasting_effects/test_combat_modifiers.py holds each to the members of
# Modifier that have the field.
# Asks how far the attacker is (Prone's within_ft, ...). WhenHit's within_ft
# is a trigger's distance, so it isn't one.
DISTANCE_MODIFIERS = (AttacksAgainst, CriticalHitsAgainst)
AttackerDistance = AttacksAgainst | CriticalHitsAgainst
# Gives Advantage or Disadvantage (`mode`).
MODE_MODIFIERS = (D20Mode, AttacksAgainst)
# Counts only if its `when` holds, which the GM judges.
WHEN_MODIFIERS = (
    D20Mode,
    AttacksAgainst,
    AutoFail,
    D20Bonus,
    CriticalHitsAgainst,
    ExtraDamageFrom,
    ExtraDamageOnHit,
    AtTurnStart,
    AtTurnEnd,
    WhenHit,
)
# Gives an `amount` (Dice).
AMOUNT_MODIFIERS = (D20Bonus, HitPointMaximum, ExtraDamageFrom, ExtraDamageOnHit)
# Stops while its bearer has one of `unless_conditions`.
UNLESS_MODIFIERS = (D20Mode, Evasion)


@attr.frozen
class Aura:
    """An Emanation from its owner that gives its owner's allies within
    `radius_ft` feet of it `modifiers`, which the combat simulator counts
    from where each stands on the battle map, and asks about off it
    (combat/fight/auras.py, plan step 9.4): Aura of Protection's bonus to
    saving throws. `owner_too`: whether its owner gets them from the fight
    as well; False where its sheet counts them already (Aura of
    Protection's bonus is in its owner's own saving throw bonuses)."""

    radius_ft: int
    modifiers: tuple[Modifier, ...]
    owner_too: bool = True

    def __attrs_post_init__(self):
        _check_feet(self.radius_ft, "An Aura's radius_ft")
        if not self.modifiers:
            raise ValueError("An Aura gives at least one modifier")


MODIFIER_TYPES: dict[str, type] = {
    cls.__name__: cls
    for cls in (
        D20Mode,
        AttacksAgainst,
        AutoFail,
        D20Bonus,
        CriticalHitsAgainst,
        ArmorClass,
        ArmorClassBase,
        ArmorClassMinimum,
        HitPointMaximum,
        Speed,
        Size,
        Movement,
        Vision,
        Resistance,
        DamageImmunity,
        Vulnerability,
        ExtraDamageFrom,
        ExtraDamageOnHit,
        ConditionImmunity,
        HasConditions,
        Note,
        AtTurnStart,
        AtTurnEnd,
        WhenHit,
        Evasion,
        EndsWhen,
    )
}
MODIFIER_CLASSES = tuple(MODIFIER_TYPES.values())

# How each field is read back: a list of an enum's values, one value, or
# plain text, a number or a flag. A bool isn't a number here.
_ENUM_LISTS: dict[str, type[Enum]] = {
    "tests": D20Test,
    "abilities": Ability,
    "damage_types": DamageType,
    "conditions": Condition,
    "against_conditions": Condition,
    "unless_conditions": Condition,
    "events": EndEvent,
}
_ENUMS: dict[str, type[Enum]] = {
    "mode": RollMode,
    "damage_type": DamageType,
    "attacks": AttackKind,
    "whose": WhoseTurn,
    "becomes": CreatureSize,
    "ability": Ability,
    "sight": SightGate,
    "after": StandardAction,
}
_PLAIN: dict[str, type | tuple[type, ...]] = {
    "when": str,
    "amount": str,
    "text": str,
    "effect": str,
    "per_level": bool,
    "once": bool,
    "by_caster": bool,
    "seen_attacker": bool,
    "by_allies": bool,
    "against_spells": bool,
    "concentration": bool,
    "bonus": int,
    "base": int,
    "value": int,
    "upcast": str,
    "multiplier": (int, float),
    "set_to": int,
    "steps": int,
    "levels_up": int,
    "within_ft": int,
    "farther_than_ft": int,
    "past_larger": bool,
    "through_creatures": bool,
    "through_objects": bool,
    "shares_space": bool,
    "ignores_difficult": bool,
    "climbs": bool,
    "stands_up_ft": int,
    "fly_ft": int,
    "flies": bool,
    "swim_ft": int,
    "swims": bool,
    "hovers": bool,
    "darkvision_ft": int,
    "blindsight_ft": int,
    "truesight_ft": int,
    "sees_invisible": bool,
    "outlined": bool,
}


def modifier_to_dict(modifier: Modifier) -> dict:
    """`modifier` as plain data (see the module docstring)."""
    data: dict[str, Any] = {"type": type(modifier).__name__}
    for field in attr.fields(type(modifier)):
        value = getattr(modifier, field.name)
        if value == field.default:
            continue
        if isinstance(value, Dice):
            data[field.name] = str(value)
        elif isinstance(value, tuple):
            data[field.name] = [item.value for item in value]
        elif isinstance(value, Enum):
            data[field.name] = value.value
        else:
            data[field.name] = value
    return data


def modifier_from_dict(data: Any, where: str = "a modifier") -> Modifier:
    """The modifier `data` says, as modifier_to_dict writes it. ValueError
    naming `where` and the field when anything is unknown, missing or of the
    wrong kind."""

    def fail(problem: str) -> NoReturn:
        raise ValueError(f"Invalid modifier of {where}: {problem}")

    def enum(kind: type[Enum], value: Any, name: str):
        try:
            return kind(value)
        except ValueError:
            fail(f"{name}: {value!r} is not one of {[m.value for m in kind]}")

    if not isinstance(data, dict):
        fail(f"expected an object, got {data!r}")
    cls = MODIFIER_TYPES.get(str(data.get("type")))
    if cls is None:
        fail(f"type {data.get('type')!r} is not one of {list(MODIFIER_TYPES)}")
    when = data.get("when")
    sights = {gate.value for gate in SightGate}
    if cls in MODE_MODIFIERS and isinstance(when, str) and when in sights:
        # Saved before `sight` was a field, when its phrase was the `when`.
        data = {**data, "sight": when}
        del data["when"]
    known = [field.name for field in attr.fields(cls)]
    unknown = sorted(set(data) - {"type", *known})
    if unknown:
        fail(f"unknown key(s) {unknown} for a {cls.__name__}, known: {known}")
    values: dict[str, Any] = {}
    for name in known:
        if name not in data:
            continue
        value = data[name]
        if name in _ENUM_LISTS:
            if not isinstance(value, list):
                fail(f"{name}: expected a list, got {value!r}")
            values[name] = tuple(enum(_ENUM_LISTS[name], v, name) for v in value)
        elif name in _ENUMS:
            values[name] = enum(_ENUMS[name], value, name)
        else:
            kinds = _PLAIN[name]
            kinds = kinds if isinstance(kinds, tuple) else (kinds,)
            if type(value) not in kinds:
                wanted = " or ".join(kind.__name__ for kind in kinds)
                fail(f"{name}: expected {wanted}, got {value!r}")
            values[name] = value
    try:
        return cls(**values)
    except (TypeError, ValueError) as error:
        fail(str(error))
