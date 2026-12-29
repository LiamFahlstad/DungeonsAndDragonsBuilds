"""Saving throws and attack rolls the combat UI rolls for its targets, for the
Custom dialog's effects: what each target adds, what the rules change about the
roll, and damage typed as dice, which is rolled once for everyone it hits."""

import random
import re
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from enum import StrEnum
from functools import lru_cache

import attr

from combat.arena.lasting import AreaRecord
from combat.turns import ActionCost
from combat.lasting_effects.ability_scores import ability_modifier_of
from combat.lasting_effects.active_effects import (
    ActiveEffect,
    DurationRequest,
    UntilTurn,
)
from combat.lasting_effects.always_on import SaveAgainst
from combat.lasting_effects.defenses import immune_to_condition
from combat.lasting_effects.hits import HitPlan
from combat.lasting_effects.modifiers import modifiers_on
from combat.lasting_effects.roll_modes import (
    ADVANTAGE,
    DISADVANTAGE,
    NEUTRAL,
    saved_mode,
)
from combat.lasting_effects.roll_plans import RollPlan, save_plan
from combat.lasting_effects.sides import on_party_side
from rules.abilities import Ability
from rules.dice import DiceRollCondition, combine_roll_conditions, Dice
from rules.numbers import SAVE_DC_BASE
from combat_effects.area import CombatArea
from combat_effects.combat_effect import (
    CombatPush,
    CombatRegain,
    EffectRoll,
    HalfDamage,
    RepeatSave,
)
from combat_effects.gates import CombatGates
from combat_effects.modifiers import AttackKind, Evasion, Modifier
from combat_effects.triggers import CombatTrigger
from engine.creatures.monster_abilities import AttackDistances

from .amounts import AmountError, parse_damage
from .attack_rolls import AttackRoll, rolled_attack
from .gates import gated_save
from .monster_actions import DamageRoll, MonsterAction, parse_action

DEFAULT_SAVE_DC = 13
DEFAULT_ATTACK_BONUS = 0

_DICE = re.compile(r"\d+d[1-9]\d*")


class AmountKind(StrEnum):
    """What the Custom dialog's amount box holds, and what an EffectOption's
    rolls are. Its text is the box's item text."""

    DAMAGE = "Damage"
    HEALING = "Healing"  # Hit Points regained
    TEMP_HP = "Temp HP"  # Temporary Hit Points given


class OptionKind(StrEnum):
    """What an EffectOption is, which decides what using it counts as."""

    MONSTER_ACTION = "monster action"
    WEAPON = "weapon"
    SPELL = "spell"
    FEATURE = "feature"
    # One of the actions every creature can take
    # (combat_effects/standard_action_effects.py: Dodge, Dash, Help, ...).
    STANDARD_ACTION = "standard action"


# Between the conditions one effect gives, in the Condition box: "Frightened
# + Incapacitated". Each lands on every target, and they end together.
CONDITION_JOINER = " + "


def condition_names(text: str) -> list[str]:
    """The conditions a Condition box's text names, in order."""
    return [name.strip() for name in text.split(CONDITION_JOINER) if name.strip()]


@dataclass
class SaveResult:
    success: bool
    total: int | None  # None for an automatic failure, which rolls nothing
    note: str = ""  # why the roll wasn't a plain one
    # It made no save and takes the effect, though it didn't fail one (a
    # willing target: SaveGateResult.NO_SAVE); nothing answers a failure.
    skipped: bool = False


@dataclass(frozen=True)
class ConditionalRoll:
    """Damage a use deals only to a target it's true of, as the GM judges
    (CombatDamage.when): Divine Smite's 1d8 Radiant more "if the target is a
    Fiend or an Undead". `when` is what follows "if"; `upcast`, what it gains
    per slot level above the spell's (None: nothing)."""

    when: str
    roll: DamageRoll
    upcast: Dice | None = None


@dataclass(frozen=True)
class ConditionalDamage:
    """A ConditionalRoll as the dialog applies it: its text at the slot used
    ("1d8 Radiant"; `damage_type` is its own type, None for one that takes
    the dialog's), the targets the GM ticked it for, by id(), and its dice
    rolled once for all of them (`damage`), twice over for an attack's
    Critical Hit (`critical_damage`). Unrolled until form.roll_conditional."""

    when: str
    text: str
    damage_type: str | None
    target_keys: frozenset[int]
    damage: tuple[tuple[int, str], ...] = ()
    critical_damage: tuple[tuple[int, str], ...] = ()


@dataclass
class CustomEffect:
    """What the Custom dialog applies to every target."""

    name: str = ""  # what the log calls it ("Fireball")
    condition: str = ""
    duration: DurationRequest | None = None  # None: until removed
    notes: str = ""
    # Rolled once, for everyone: (amount, damage type) for each type.
    damage: list[tuple[int, str]] = field(default_factory=list)
    # The same with its dice rolled twice over, for a critical hit.
    critical_damage: list[tuple[int, str]] = field(default_factory=list)
    # Damage only the targets the GM ticked take, on top (Divine Smite's
    # 1d8 more for a Fiend or an Undead), rolled once for them.
    conditional_damage: tuple[ConditionalDamage, ...] = ()
    count_resistances: bool = True
    # Hit Points regained, and Temporary Hit Points given, rolled once for
    # everyone. Every target gets them, whatever the roll.
    healing: int = 0
    temp_hp: int = 0
    # What it costs the source.
    slot_level: int | None = None
    action_cost: ActionCost | None = None
    concentration: bool = False
    # The key of the kept area whose effect this is again, as a creature
    # enters it or a turn starts or ends in it (arena step 24): it costs
    # nothing, and a condition it gives is held by that area's concentration.
    from_area: str = ""
    # The attack roll, if it's one instead of a saving throw: what the source
    # adds, and the rolls made at the table, by the combatant's id().
    attack_bonus: int | None = None
    typed_attacks: dict[int, AttackRoll] = field(default_factory=dict)
    # The saving throw, if there is one. Without one or an attack roll, everyone
    # is affected.
    ability: Ability | None = None
    dc: int = 0
    mode: DiceRollCondition = NEUTRAL  # for the attack roll too
    half_on_save: bool = True
    use_legendary_resistance: bool = False
    # The condition ends on a save at the end of each of the target's turns.
    repeat_save: bool = False
    # Totals rolled at the table, by the combatant's id(); the rest are rolled.
    typed_totals: dict[int, int] = field(default_factory=dict)
    # What it was picked as in the dialog (picker/), if it was: the
    # source uses it up (a spell cast, a feature's use, a monster's recharge)
    # along with the rest. Defined below, as effect_options needs this module.
    pick: "EffectOption | None" = None
    # The picker row it was made with, kept on a Times copy, which drops the
    # pick: what a hit triggers comes `after` a row by name (Tree Club).
    row: str = ""
    # Whether the attack is made with a weapon (EffectOption.weapon_attack),
    # None when that isn't known; and whether its damage is a total rolled at
    # the table, to which a hit's extra damage isn't added (Decision 4).
    weapon_attack: bool | None = None
    typed_damage: bool = False
    # A hit's extra damage rolled at the table (plan principle 13), by the
    # target's id() and then by what gives it ("Gabriel's Hunter's Mark"):
    # added as it is, even to a typed damage total; the rest are rolled.
    typed_extras: dict[int, dict[str, int]] = field(default_factory=dict)
    # A badge's Hit Point maximum rolled at the table (Heroes' Feast's 2d10,
    # its upcast in it), by the target's id(); the rest are rolled (8.6).
    typed_hit_point_maximum: dict[int, int] = field(default_factory=dict)
    # Whether each target with a Shield wields it (the attack rows' Shield
    # box), by its id(): it's set so before the attack, and stays so.
    shields: dict[int, bool] = field(default_factory=dict)
    # An area to keep on the map, held by the source's active spell for it
    # (combat/arena/lasting.py's record): it may be applied with no targets.
    area: AreaRecord | None = None
    # Where an area aimed on the map for it spreads from, when that isn't
    # the source (a Fireball's cell, lasting.record_origin): the map's cover
    # against its saves is counted from there. None: from the source.
    cover_origin: list | None = None
    # How each target its conditions land on is moved on the battle map
    # (EffectOption.push, unless the dialog's Push box was unticked).
    push: CombatPush | None = None

    @property
    def conditions(self) -> list[str]:
        """Each condition it gives: `condition` can name several, joined by
        CONDITION_JOINER ("Frightened + Incapacitated")."""
        return condition_names(self.condition)

    def conditional_on(
        self, target: dict, critical: bool = False
    ) -> list[tuple[int, str]]:
        """The conditional damage the GM ticked for `target`, its dice rolled
        twice over for a Critical Hit."""
        parts: list[tuple[int, str]] = []
        for conditional in self.conditional_damage:
            if id(target) in conditional.target_keys:
                rolled = conditional.critical_damage if critical else ()
                parts += rolled or conditional.damage
        return parts


@dataclass(frozen=True)
class EffectOption:
    """One thing the picker lists, and what picking it fills in. A None dc or
    bonus keeps the dialog's value; anything else empty clears that field."""

    name: str
    kind: OptionKind
    row_name: str = ""  # its name in its row, if that says more
    summary: str = ""  # its numbers, for its row
    tooltip: str = ""  # its rules text
    note: str = ""  # what the GM should check
    roll: EffectRoll = EffectRoll.SAVE
    ability: Ability | None = None
    dc: int | None = None
    bonus: int | None = None
    half_on_save: bool = False
    # True, or a described row's RepeatSave (as it takes damage, Sleep's
    # second save), which the target's repeat save record keeps.
    repeat_save: bool | RepeatSave = False
    rolls: tuple[DamageRoll, ...] = ()
    # The types a roll whose type is left to choose (None) can take, if its
    # effect says them (Divine Fury: Necrotic, Radiant). Empty: any.
    type_choices: tuple[str, ...] = ()
    # Damage only some targets take, as the GM judges (CombatDamage.when:
    # Divine Smite's 1d8 more for a Fiend or an Undead), besides `rolls`.
    conditional: tuple[ConditionalRoll, ...] = ()
    condition: str = ""
    duration_seconds: int | None = None
    # A duration that's a turn instead. It comes first.
    until: UntilTurn | None = None
    slot_level: int | None = None
    action_cost: ActionCost | None = None
    concentration: bool = False
    # A monster's action, which TurnPanelMixin spends, and whether it can't be
    # used now (spent, or more legendary actions than are left).
    monster_action: MonsterAction | None = None
    is_unavailable: bool = False
    # Whether using it counts against the feature's uses.
    counts_uses: bool = False
    # How many of those uses one use spends (Elemental Burst's 2 Focus
    # Points; CombatEffect.uses_spent).
    uses_spent: int = 1
    # The feature whose uses and stats it counts against, when one of its
    # uses has a name of its own (Jolt to Life, of Reanimator's Skill Set).
    feature_name: str = ""
    # The carried consumable one use of it uses up (Potion of Healing).
    item_name: str = ""
    # The spell a feature's use casts (Favored Enemy's Hunter's Mark): its
    # condition is that spell's badge.
    spell_name: str = ""
    # What each of `rolls` gains per slot level above spell_level, None for
    # none: dice, or a flat number (False Life's 5 Temporary Hit Points).
    upcast: tuple[Dice | None, ...] = ()
    # What `rolls` are: damage (with types), or Hit Points regained or
    # Temporary Hit Points given (without).
    amount_kind: AmountKind = AmountKind.DAMAGE
    spell_level: int = 0
    # A spell, feature or monster ability filled in from its combat effects,
    # not read from its text.
    is_described: bool = False
    # How many times one use rolls and deals its damage (Scorching Ray's
    # rays), and how many more per slot level above spell_level.
    instances: int = 1
    instances_upcast: int = 0
    # What the badges it gives do while they're on, by badge: (("Bless",
    # (D20Bonus(...),)),), as its CombatCondition says.
    badge_modifiers: tuple[tuple[str, tuple[Modifier, ...]], ...] = ()
    # Each of its conditions' own turn it lasts until, when it gives several
    # that end at different turns (Patient Defense's Dodge and Disengage):
    # (("Dodge", UntilTurn(START, SOURCE)), ("Disengage", UntilTurn(END,
    # CURRENT))).
    # None for one that lasts until removed beside one that ends with a turn
    # (Shrouding Spells' Hidden beside its Dash). Used while the dialog's
    # duration is still `until`, the first's.
    condition_untils: tuple[tuple[str, UntilTurn | None], ...] = ()
    # The conditions it ends on each target its conditions would land on
    # (CombatEffect.ends_conditions: Lay on Hands' Poisoned).
    ends_conditions: tuple[str, ...] = ()
    # The conditions its user must have for it to be used
    # (CombatEffect.needs_conditions: Frenzy's Rage).
    needs_conditions: tuple[str, ...] = ()
    # It goes on its user alone, whoever is targeted (CombatEffect.targets_self).
    targets_self: bool = False
    # How many creatures it may target, and how many more per slot level
    # above the spell's (CombatEffect.targets); None: not said.
    target_count: int | None = None
    target_upcast: int = 0
    # Whether its attack roll is made with a weapon, for extra damage that
    # only a weapon attack deals (Divine Favor): a weapon's is, an Unarmed
    # Strike's isn't, and None when it can't be told (a spell can grant a
    # weapon attack, a monster's attack doesn't say).
    weapon_attack: bool | None = None
    # Whether the attack is a melee or a ranged one (AttackKind.MELEE or
    # RANGED), None when that can't be told (a Melee weapon with Thrown, a
    # monster's melee or ranged attack): what a trigger's "melee attack"
    # is checked by, from the hit's pick (attack_made_with).
    delivery: AttackKind | None = None
    # The weapon its attack is made with, by name: a weapon's own row, or a
    # spell's with the weapon used in the casting (True Strike, 9.11), for
    # what comes after that weapon's attack (its mastery, Sneak Attack's type).
    weapon: str = ""
    # When it's used, as its CombatEffect says (Hill's Tumble: as its owner
    # hits): combat/lasting_effects/triggers.py offers it then.
    trigger: CombatTrigger | None = None
    # Dice it takes off the damage of the hit it answers (Deflect Attacks),
    # rolled by the window as that hit lands (CombatEffect.damage_reduction).
    damage_reduction: Dice | HalfDamage | None = None
    # The Hit Points its user drops to instead of 0, asked as damage would
    # drop them to 0 (CombatEffect.drops_to: Relentless Endurance's 1).
    drops_to: int = 0
    # Expended uses of its user's features it gives back (CombatEffect.regains:
    # Uncanny Metabolism's Focus Points).
    regains: tuple[CombatRegain, ...] = ()
    # Rerolls the failed save it answers with this bonus (Indomitable's
    # Fighter level); None: it doesn't (CombatEffect.reroll_save).
    reroll_save: int | None = None
    # How far it moves each target its conditions would land on, on the
    # battle map (CombatEffect.push: Thunderwave's 10 feet away).
    push: CombatPush | None = None
    # Its area of effect on the battle map and what that does while it lasts
    # (combat_effects/area.py): its CombatEffect's, else its spell's
    # SpellRules.area. None: it has none, and the area bar starts from the
    # last area used.
    area: CombatArea | None = None
    # What it rolls takes no benefit from Half Cover or Three-Quarters Cover
    # (CombatEffect.ignores_cover: Sacred Flame).
    ignores_cover: bool = False
    # How far its attack goes, as its CombatEffect states
    # (AttackDistances.stated_by); None when that states neither.
    distances: AttackDistances | None = None
    # Who it works on, and how a target's save goes by what the target is
    # (CombatEffect.gates: Hold Person's Humanoids only), settled per target
    # by gates.py.
    gates: CombatGates | None = None

    def duration_for(
        self, condition: str, duration: DurationRequest | None
    ) -> DurationRequest | None:
        """The duration `condition` gets when the dialog gives `duration`:
        its own turn (condition_untils) while `duration` is still this
        pick's own `until`, else `duration` as the GM set it."""
        untils = dict(self.condition_untils)
        if condition not in untils or self.until is None:
            return duration
        if duration != self.until:
            return duration
        return untils[condition]

    def modifiers_for(self, badge: str) -> tuple[Modifier, ...]:
        """What the badge `badge` it gives does while it's on: none for a
        badge named otherwise (one typed over in the dialog)."""
        return next((m for name, m in self.badge_modifiers if name == badge), ())

    def instances_at(self, slot_level: int | None) -> int:
        """The count with a spell cast using a slot of slot_level (None: at its
        own level)."""
        levels_up = max((slot_level or self.spell_level) - self.spell_level, 0)
        return self.instances + self.instances_upcast * levels_up

    def targets_at(self, slot_level: int | None) -> int | None:
        """How many creatures it may target with a spell cast using a slot of
        slot_level (None: at its own level); None when it doesn't say."""
        if self.target_count is None:
            return None
        levels_up = max((slot_level or self.spell_level) - self.spell_level, 0)
        return self.target_count + self.target_upcast * levels_up

    @property
    def row_text(self) -> str:
        name = self.row_name or self.name
        return f"{name}  {self.summary}" if self.summary else name

    @property
    def damage(self) -> str:
        return self.damage_at(self.slot_level)

    def damage_at(self, slot_level: int | None) -> str:
        """The Damage box's text, with a spell cast using a slot of slot_level
        (None: at its own level)."""
        return damage_text(self.rolls_at(slot_level))

    def rolls_at(self, slot_level: int | None) -> tuple[DamageRoll, ...]:
        """`rolls` with a spell cast using a slot of slot_level (None: at its
        own level): each gains its upcast once per slot level above."""
        levels_up = max((slot_level or self.spell_level) - self.spell_level, 0)
        return upcast_rolls(self.rolls, self.upcast, levels_up)

    def conditional_at(self, slot_level: int | None) -> tuple[ConditionalRoll, ...]:
        """`conditional` with a spell cast using a slot of slot_level (None:
        at its own level), each having gained its upcast."""
        levels_up = max((slot_level or self.spell_level) - self.spell_level, 0)
        return tuple(
            replace(
                part,
                roll=upcast_rolls((part.roll,), (part.upcast,), levels_up)[0],
            )
            for part in self.conditional
        )

    @property
    def is_tracked(self) -> bool:
        """Whether using it counts for something, with nothing else to apply."""
        action = self.monster_action
        if action is not None:
            return action.is_limited or bool(action.legendary_cost)
        if self.kind == OptionKind.FEATURE:
            # One used, not one that's always on, like Tough or Darkvision.
            return self.counts_uses or self.action_cost is not None
        # Taking an action spends it, with nothing else (Search).
        return self.kind in (OptionKind.SPELL, OptionKind.STANDARD_ACTION)


def upcast_rolls(
    rolls: tuple[DamageRoll, ...], upcast: tuple[Dice | None, ...], levels_up: int
) -> tuple[DamageRoll, ...]:
    """`rolls` cast `levels_up` slot levels above the spell's: each part
    gains its `upcast` (None: nothing) once per level."""
    if not levels_up or not upcast:
        return rolls
    return tuple(
        roll if more is None else attr.evolve(roll, dice=roll.dice + more * levels_up)
        for roll, more in zip(rolls, upcast)
    )


def damage_text(rolls: Iterable[DamageRoll]) -> str:
    """Rolls as the Damage box reads them: "2d6 + 3 Slashing + 1d4 Fire". A
    type to choose is left off, for the GM to give."""
    return " + ".join(
        f"{roll.dice} {roll.damage_type}" if roll.damage_type else str(roll.dice)
        for roll in rolls
    )


def save_modifier(char: dict, ability: Ability) -> int:
    """What char adds to a saving throw of `ability`: its saving throw if
    the stat block lists one, otherwise its ability modifier. The cards,
    the info panel and the Player Screen show this too."""
    saving_throws = char.get("Saving Throws") or {}
    if ability.short_name in saving_throws:
        return saving_throws[ability.short_name]
    return ability_modifier_of(char, ability.short_name)


def _roll_d20(mode: DiceRollCondition) -> int:
    first, second = random.randint(1, 20), random.randint(1, 20)
    if mode is ADVANTAGE:
        return max(first, second)
    return min(first, second) if mode is DISADVANTAGE else first


def roll_bonuses(plan: RollPlan) -> tuple[int, tuple[str, ...]]:
    """What `plan`'s bonuses add to a roll made here, their dice rolled, and
    the notes saying so: "Bless: +3 (1d4)", "Half Cover: +2"."""
    total = 0
    notes = []
    for bonus in plan.bonuses:
        amount = bonus.amount
        rolled = amount.roll()
        total += rolled
        shown = f"{rolled:+d}" if amount.is_flat else f"{rolled:+d} ({amount})"
        notes.append(f"{bonus.label}: {shown}")
    return total, tuple(notes)


def roll_save(
    char: dict,
    ability: Ability,
    dc: int,
    mode: DiceRollCondition,
    typed: int | None = None,
    *,
    one_die_if_straight: bool = False,
    against: SaveAgainst | None = None,
) -> SaveResult:
    """Char's save against `dc`: `typed` is a total rolled at the table. A
    natural 1 or 20 is nothing special on a saving throw. Its modifiers
    count (combat/lasting_effects): an automatic failure beats any total, and a
    rolled one takes the mode they give and adds their bonuses (Bless's
    1d4, rolled after the d20; cover's +2 to a Dexterity save).
    `one_die_if_straight`: a straight roll throws one d20, not two, as a
    monster's Concentration save always has, so its dice stay as they were.
    `against`: what the save is against (save_against), which settles
    Magic Resistance's, Brave's and War Caster's Advantage, and the
    effect's save gates (gates.gated_save): an automatic success beats
    everything, even a total typed in."""
    gated = gated_save(char, against, _gate_label(against))
    if gated.succeeds:
        return SaveResult(True, None, gated.succeeds)
    if gated.no_save:
        return SaveResult(False, None, gated.no_save, skipped=True)
    typed_in = typed is not None
    plan = save_plan(char, ability, mode, typed_in, against, extra=gated.sources)
    plan = replace(plan, notes=(*plan.notes, *gated.notes))
    if plan.auto_fail:
        return SaveResult(False, None, plan.auto_fail)
    if typed is not None:
        return SaveResult(typed >= dc, typed, ", ".join(plan.notes))
    if one_die_if_straight and plan.mode is NEUTRAL:
        d20 = random.randint(1, 20)
    else:
        d20 = _roll_d20(plan.mode)
    total = d20 + save_modifier(char, ability)
    added, bonus_notes = roll_bonuses(plan)
    total += added
    return SaveResult(total >= dc, total, ", ".join((*plan.notes, *bonus_notes)))


def save_reminder(
    char: dict, ability: Ability, against: SaveAgainst | None = None
) -> RollPlan:
    """What char's modifiers do to its save of `ability`, for the GM to roll
    it that way at the table; `against` as roll_save's. An automatic
    success from the effect's gates is a note, as the roll needn't be made."""
    gated = gated_save(char, against, _gate_label(against))
    if gated.succeeds or gated.no_save:
        return RollPlan(NEUTRAL, notes=(gated.succeeds or gated.no_save,))
    plan = save_plan(char, ability, NEUTRAL, against=against, extra=gated.sources)
    return replace(plan, notes=(*plan.notes, *gated.notes))


def _gate_label(against: SaveAgainst | None) -> str:
    """What a save gate's log line names: the effect's row."""
    return (against.gate_label if against is not None else "") or "the effect"


def save_against(
    pick: "EffectOption | None", condition_text: str, user: dict | None = None
) -> SaveAgainst:
    """What a save against an effect is against: a spell, if its picker
    row is one's or casts one (EffectOption.spell_name), not one if it's
    another row, not known without a row (typed in, or a Times copy); the
    conditions `condition_text` names (CustomEffect.condition); and the
    row's gates (EffectOption.gates), with which side `user` (the effect's
    user, None when not known) fights on."""
    spell = None if pick is None else bool(pick.spell_name)
    return SaveAgainst(
        spell,
        tuple(condition_names(condition_text)),
        gates=pick.gates if pick is not None else None,
        user_on_party_side=None if user is None else on_party_side(user),
        gate_label=pick.name if pick is not None else "",
    )


def ignores_cover(pick: EffectOption | None) -> bool:
    """Whether a pick takes Half and Three-Quarters Cover away
    (EffectOption.ignores_cover: Sacred Flame), so only the map's Total
    Cover is left."""
    return pick is not None and pick.ignores_cover


def evades(char: dict, effect: "CustomEffect") -> bool:
    """Whether char's Evasion changes what `effect`'s save does to it: a save
    of Evasion's ability (Dexterity) against an effect that deals half
    damage on a success, while char can use it (not Incapacitated). Then a
    success takes none, and a failure half (plan step 9.5)."""
    if effect.ability is None or not effect.half_on_save:
        return False
    return any(
        isinstance(m, Evasion) and m.ability == effect.ability
        for _, m in modifiers_on(char)
    )


def roll_effect_save(
    char: dict,
    effect: "CustomEffect",
    typed: int | None = None,
    user: dict | None = None,
) -> SaveResult:
    """Char's save against the Custom dialog's `effect` (its ability, DC and
    mode), against what its row is (save_against, `user` its user):
    roll_save's."""
    assert effect.ability is not None  # the caller checks
    against = save_against(effect.pick, effect.condition, user)
    return roll_save(
        char, effect.ability, effect.dc, effect.mode, typed, against=against
    )


@lru_cache(maxsize=1)
def _spell_names() -> frozenset[str]:
    from content.spells.spell_factory import SpellFactory

    return frozenset(spell.name.lower() for spell in SpellFactory.all_spells())


def is_spell_name(name: str) -> bool:
    """Whether `name` is a spell's (a badge's source: "Hold Person")."""
    return name.lower() in _spell_names()


def roll_repeat_save(
    char: dict,
    effect: ActiveEffect,
    typed: int | None = None,
    *,
    on_damage: bool = False,
) -> SaveResult:
    """Char's save to end the condition of `effect` (a lasting effect with a
    repeat_save): against what gave it, a spell if its source is one's
    name, and to end that condition and those it gave beside it. `on_damage`:
    the save it repeats as it takes damage, with the record's on_damage mode
    beside its own (Tasha's Hideous Laughter's Advantage)."""
    entry = effect["repeat_save"]
    assert entry is not None  # the caller checks
    source = effect.get("source")
    against = SaveAgainst(
        is_spell_name(source) if source else None,
        (effect["name"], *entry.get("also", ())),
    )
    # The record keeps its modes as text (saved_mode reads older ones too);
    # two together cancel out as the rules have it.
    mode = saved_mode(entry["mode"])
    if on_damage:
        both = (mode, saved_mode(entry.get("on_damage")))
        mode = combine_roll_conditions(both)
    ability = Ability.from_short_name(entry["ability"])
    return roll_save(char, ability, entry["dc"], mode, typed, against=against)


def roll_planned_attack(
    bonus: int, plan: RollPlan
) -> tuple[AttackRoll, tuple[str, ...]]:
    """An attack roll for a source that adds `bonus`, made as `plan` says:
    its mode, and its bonuses rolled and added (Bless's 1d4). Also the
    notes on how it was rolled."""
    d20 = _roll_d20(plan.mode)
    added, bonus_notes = roll_bonuses(plan)
    return rolled_attack(d20, bonus + added), (*plan.notes, *bonus_notes)


def roll_extra_damage(
    plan: HitPlan, critical: bool = False
) -> tuple[list[tuple[int, str]], tuple[str, ...]]:
    """What `plan`'s extra damage adds to a hit, its dice rolled (twice over
    for a Critical Hit, as the rules roll all of an attack's damage dice),
    as (amount, damage type) parts, and the lines saying so: "Gabriel's
    Hunter's Mark: +4 Force (1d6)". Nothing is rolled for a plan without
    any, so a fight without them throws the dice it always did. A total
    rolled at the table (`plan.at_table`) is added as it is, critical or
    not: "+4 Force (rolled at the table)"."""
    parts = []
    lines = []
    for extra in plan.extras:
        label, amount = extra.label, extra.amount
        damage_type = extra.damage_type.value
        if label in plan.at_table:
            parts.append((amount.bonus, damage_type))
            lines.append(f"{label}: +{amount} {damage_type} (rolled at the table)")
            continue
        rolled = amount.roll(critical=critical)
        parts.append((rolled, damage_type))
        if amount.is_flat:
            how = ""
        elif critical:
            how = f" ({amount.critical}, critical hit)"
        else:
            how = f" ({amount})"
        lines.append(f"{label}: +{rolled} {damage_type}{how}")
    return parts, tuple(lines)


def with_extra_damage(
    damage: list[tuple[int, str]], extra: list[tuple[int, str]]
) -> list[tuple[int, str]]:
    """A hit's damage with `extra` added: to its part of the same type, so
    Resistance halves that type's damage once, as one instance (Rules
    Glossary, Resistance), or as a part of its own type, last."""
    if not extra:
        return damage
    totals: dict[str, int] = {}
    for amount, damage_type in [*damage, *extra]:
        totals[damage_type] = totals.get(damage_type, 0) + amount
    return [(amount, damage_type) for damage_type, amount in totals.items()]


def is_immune_to(char: dict, condition: str) -> bool:
    """A monster's stat block lists its immunities, and a player's character
    knows theirs. A condition can give one too: Petrified, to Poisoned."""
    if immune_to_condition(char, condition):
        return True
    immunities = list(char.get("condition_immunities") or [])
    sheet = char.get("_stat_block")
    if sheet is not None:
        immunities += sheet.condition_immunities()
    return any(i == condition for i in immunities)


def known_save_dc(char: dict | None) -> int | None:
    """The save DC char's own spells use, if that's known: a player's from
    their character, a monster's from its stat block's `spell_save_dc`."""
    if char is None:
        return None
    sheet = char.get("_stat_block")
    if sheet is not None:
        if sheet.spell_casting_ability is None:
            return None
        return sheet.calculate_difficulty_class()
    return _stated_number(char, "spell_save_dc")


def known_spell_attack_bonus(char: dict | None) -> int | None:
    """What char adds to its spell attacks, if that's known: a player's from
    their character, a monster's from its stat block's
    `spell_attack_bonus`."""
    if char is None:
        return None
    sheet = char.get("_stat_block")
    if sheet is not None:
        if sheet.spell_casting_ability is None:
            return None
        return sheet.calculate_attack_bonus()
    bonus = _stated_number(char, "spell_attack_bonus")
    if bonus is None:
        # Many stat blocks give only the DC. It's 8 + the same modifier and
        # Proficiency Bonus the attack adds, so the attack is the DC - 8.
        dc = _stated_number(char, "spell_save_dc")
        bonus = None if dc is None else dc - SAVE_DC_BASE
    return bonus


def known_attack_bonus(char: dict | None) -> int | None:
    """known_spell_attack_bonus, or else a monster's first attack: it has no
    other to go on."""
    bonus = known_spell_attack_bonus(char)
    if bonus is not None or char is None or char.get("_stat_block") is not None:
        return bonus
    attacks = map(parse_action, char.get("actions") or [])
    return next((a.to_hit for a in attacks if a.to_hit is not None), None)


def _stated_number(char: dict, key: str) -> int | None:
    """A number field of char's stat block, None when it states none."""
    value = char.get(key)
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def rolled_damage(text: str, critical: bool = False) -> list[tuple[int, str | None]]:
    """The damage typed, with any dice rolled ("8d6 fire", "28 fi", "2d6 + 3 fi
    + 1d4 co"), twice over for a critical hit. An effect's damage is rolled
    once, for everyone it hits. Raises AmountError if it can't be read."""
    try:
        rolled = _DICE.sub(
            lambda m: str(Dice.parse(m.group(0)).roll(critical=critical)), text
        )
    except ValueError as error:  # a die there isn't, as "1d3"
        raise AmountError(str(error)) from None
    return parse_damage(rolled, floor_at_zero=True)


def read_damage(
    text: str, chosen_type: str | None = None, critical: bool = False
) -> tuple[list[tuple[int, str]], str]:
    """Damage from the Custom dialog as (parts, what's wrong with it, if
    anything). With no type typed, it takes `chosen_type`, the dropdown's.
    Typing a type sets the dropdown, so a difference means it was changed after,
    and which is meant can't be known."""
    if not text.strip():
        return [], ""
    try:
        parts = rolled_damage(text, critical)
    except AmountError as error:
        return [], f"Damage: {error}."
    named = next((damage_type for _, damage_type in parts if damage_type), None)
    if named and chosen_type and named != chosen_type:
        return [], f"The damage says {named}, the dropdown {chosen_type}."
    typed = [(amount, damage_type or chosen_type) for amount, damage_type in parts]
    complete = [(amount, damage_type) for amount, damage_type in typed if damage_type]
    if len(complete) != len(typed):
        return [], "Damage needs a type: pick one, or type 8d6 fire."
    return complete, ""


def read_hit_points(text: str, kind: AmountKind) -> tuple[int, str]:
    """Hit Points regained or Temporary Hit Points (`kind`, HEALING or
    TEMP_HP) from the Custom dialog, with any dice rolled once, as (amount,
    what's wrong with it, if anything). 0 for nothing typed."""
    if not text.strip():
        return 0, ""
    try:
        parts = rolled_damage(text)
    except AmountError as error:
        return 0, f"{kind}: {error}."
    if any(damage_type for _, damage_type in parts):
        return 0, f"{kind} has no damage type: type 2d8 + 3, or a total."
    return sum(amount for amount, _ in parts), ""
