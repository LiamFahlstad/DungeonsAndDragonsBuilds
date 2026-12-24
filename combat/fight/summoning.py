"""A player's summons in the combat simulator: the creatures a player's
features create or summon (Feature.summons: a Reanimated Companion, a Drake
Companion) and the spells they cast summon (Spell.summons: a Bestial
Spirit), as combatant dicts. Where one comes from is its Summoner (a
FeatureSummoner or a SpellSummoner). The UI side is
combat/ui/summons_mixin.py.

A summon is made when it's summoned (create), not before: its card is built
from its SummonSpec with the choice made for it (a drake's Draconic Essence),
at full Hit Points, named "<owner>'s <spec name>" (numbered when the owner has
several). Its dict holds its owner's character name (SUMMON_OF_KEY), where it
came from (SOURCE_KEY, to find the spec again) and the spec's rules it follows
(lifetime, turn, what 0 Hit Points does), so a saved log replays without the
sheet. Most summons have no initiative of their own: they take their turn
right after their owner's (place_after_owners); one whose spec says
SummonTurn.OWN_INITIATIVE (follows_owner is False) rolls its own. How many can
be out at once, and what summoning another does then, is make_room; how a
feature's summon can be paid for now (its SummonSpec's costs), cost_options.

One that's out stays out as long as its spec's lifetime says (a Reanimated
Companion until a long rest, a drake until it drops to 0 Hit Points): the next
encounter re-creates it as the last one left it (carried_state, last_seen):
built anew from its owner's sheet as it is now, with the choice and slot it
was summoned with (FROM_KEY).
One that vanishes at 0 Hit Points (vanishes_at_zero_hp: a drake, not a
Reanimated Companion, whose body stays) leaves the fight then. Summoning,
dismissing and vanishing are logged as Action.SUMMON and Action.DISMISS
(summon_event), so one dismissed or vanished in a later encounter isn't
brought back from an earlier one (dismissed).

Older logs name a summon "<owner>'s Companion (<type>)" (old_name) and hold a hidden one for every
companion feature, prepared before anything was summoned: a hidden one isn't
out (is_out). Nothing here imports Qt.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import NotRequired, TypedDict, TypeGuard

from combat.logged_actions import Action
from combat.lasting_effects.active_effects import carried_past_the_fight
from combat.lasting_effects.sides import SUMMON_OF_KEY, owner_name
from combat.logs.combatant_origin import FROM_KEY, DefinitionKind
from combat.fight.new_combatant import combatant_from_stat_block
from combat.fight.saves import CustomEffect, OptionKind
from combat.fight.spells import spell_called
from combat.logs.player_log import round_events
from utils.wording import name_with_note, plural
from engine.character.character import Character
from engine.features.feature import Feature
from engine.spells.spell import Spell
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonSpec,
    SummonTurn,
    WhenFull,
)

# Where a summon comes from (its Summoner's key): "feature:<feature name>"
# or "spell:<spell name>".
SOURCE_KEY = "summon_source"
SPELL_SOURCE_PREFIX = "spell:"
# The SummonSpec's name: a source can have several specs.
SPEC_KEY = "summon_spec"
# The SummonContext it was made with.
CHOICE_KEY = "summon_choice"
SLOT_KEY = "summon_slot"
# Copied from the SummonSpec (their enum values).
LIFETIME_KEY = "summon_lifetime"
TURN_KEY = "summon_turn"
ON_ZERO_HP_KEY = "summon_on_zero_hp"
# An Action.DISMISS event's "reason" for one that vanished at 0 Hit Points.
VANISHED_REASON = "0 hp"
# What a summon keeps from one encounter to the next.
CARRIED_KEYS = ("hp", "temp_hp", "conditions", "hidden_from_players", CHOICE_KEY)


@dataclass(frozen=True)
class SummonOption:
    """One summon a player in the window can have: Add Combatant's "Already
    summoned..." entry for it."""

    label: str  # "Hanna's Drake Companion (Cold)"
    owner: dict  # the player's combatant dict
    feature: Feature
    spec: SummonSpec
    choice: str | None


@dataclass(frozen=True)
class SummonPayment:
    """One way a player can pay for a feature's summon now (cost_options):
    a use of a feature, a spell slot, or nothing (a free summon)."""

    # The feature whose use is spent, and how many of its uses are left (only
    # what the menu says: not part of which way to pay it is).
    feature_use: str | None = None
    uses_left: int = field(default=0, compare=False)
    # Whether that feature is the one that summons (its own use).
    own_use: bool = False
    # The level of the slot spent; a Pact Magic slot's when `pact`.
    slot_level: int | None = None
    pact: bool = False

    @property
    def text(self) -> str:
        """What the card menu says it costs: "1 use left", "a level 2 slot"."""
        if self.feature_use is not None:
            uses = f"{plural(self.uses_left, 'use')} left"
            return uses if self.own_use else f"a {self.feature_use} use, {uses}"
        if self.slot_level is not None:
            kind = "Pact Magic slot" if self.pact else "slot"
            return f"a level {self.slot_level} {kind}"
        return "free"


@dataclass(frozen=True)
class SummonPick:
    """One of the creatures a summon spell can make, with the choice it's
    made with (a Bestial Spirit's Environment), for the GM to pick from
    (Asker.pick_summon)."""

    spec: SummonSpec
    choice: str | None

    @property
    def label(self) -> str:
        """What the pick is called: "Summon Bestial Spirit (Air)"."""
        return name_with_note(summon_label(self.spec), self.choice or "")


def summon_label(spec: SummonSpec) -> str:
    """The verb and name for summoning spec, by what it summons, not the
    feature: "Summon Drake Companion", "Summon Wildfire Spirit" (from
    Summon Wildfire Spirit), "Summon Dancing Item" (from Animating
    Performance). A source with several specs gets one entry for each."""
    return f"Summon {spec.name}"


def cost_options(
    owner: dict, sheet: Character, feature: Feature, spec: SummonSpec
) -> list[SummonPayment]:
    """The ways `owner` (a player's combatant dict, of the character `sheet`)
    can pay for `feature`'s summon `spec` now, cheapest first: each of
    spec.costs in its order, a slot cost as each level of slot they have left
    from its lowest level up (a spell slot before a Pact Magic slot of the
    same level). [] when they can't pay; a free summon (no costs) costs
    nothing (one SummonPayment with nothing in it)."""
    if not spec.costs:
        return [SummonPayment()]
    used = owner.get("feature_uses_used", {})
    features = {f.name: f for f in sheet.iter_features_with_extensions()}
    features[feature.name] = feature
    options: list[SummonPayment] = []
    for cost in spec.costs:
        found: list[SummonPayment] = []
        if cost.spell_slot is not None:
            minimum = cost.spell_slot
            slots = [
                (int(level), pact)
                for pact, pool in ((False, "spell_slots"), (True, "pact_slots"))
                for level, left in owner.get(pool, {}).items()
                if left > 0 and int(level) >= minimum
            ]
            found = [
                SummonPayment(slot_level=level, pact=pact)
                for level, pact in sorted(slots)
            ]
        else:
            name = cost.feature_use or feature.name
            source = features.get(name)
            left = 0
            if source is not None:
                left = source.number_of_uses(sheet) - used.get(name, 0)
            if left > 0:
                found = [
                    SummonPayment(
                        feature_use=name,
                        uses_left=left,
                        own_use=name == feature.name,
                    )
                ]
        options += [option for option in found if option not in options]
    return options


def follows_owner(char: dict) -> bool:
    """Whether the summon `char` takes its turn right after its owner's
    rather than rolling its own initiative (an older log's always does)."""
    return char.get(TURN_KEY) != SummonTurn.OWN_INITIATIVE.value


def vanishes_at_zero_hp(char: dict) -> bool:
    """Whether the summon `char` leaves the fight when it drops to 0 Hit
    Points (OnZeroHp.VANISHES) rather than staying, dead. Read from its dict,
    so a saved log replays without the sheet; an older log's summon without
    the key stays."""
    return char.get(ON_ZERO_HP_KEY) == OnZeroHp.VANISHES.value


class SummonEvent(TypedDict):
    """The value of an Action.SUMMON or Action.DISMISS event, as the log
    keeps it (see summon_event)."""

    source: str | None
    choice: str | None
    slot: int | None
    names: list[str]
    before_combat: NotRequired[bool]
    replaced: NotRequired[bool]
    reason: NotRequired[str]
    initiative: NotRequired[dict[str, int]]


def is_summon_event(value: object) -> TypeGuard[SummonEvent]:
    """Whether a log event's value is a SummonEvent: one with the names of
    the summons it's about."""
    return isinstance(value, dict) and isinstance(value.get("names"), list)


def summon_event(
    summons: list[dict],
    *,
    before_combat: bool = False,
    replaced: bool = False,
    reason: str | None = None,
    initiative: dict[str, int] | None = None,
) -> SummonEvent:
    """The value of an Action.SUMMON or Action.DISMISS event about `summons`
    (all of one source): where they came from, with which choice and slot
    (SummonContext: for a feature's, the slot that paid for it; for a
    spell's, the slot it was cast with), and their
    names; "before_combat" for ones that join already summoned,
    "replaced" for ones another summon replaced, the "reason" one left the
    fight on its own ("0 hp": it vanished), and the "initiative" each one
    that rolls its own rolled, by name."""
    first = summons[0] if summons else {}
    value: SummonEvent = {
        "source": first.get(SOURCE_KEY),
        "choice": choice_of(first),
        "slot": first.get(SLOT_KEY),
        "names": [c["name"] for c in summons],
    }
    if before_combat:
        value["before_combat"] = True
    if replaced:
        value["replaced"] = True
    if reason is not None:
        value["reason"] = reason
    if initiative:
        value["initiative"] = initiative
    return value


def dismissed(data: dict) -> set[str]:
    """The names of the summons the encounter log `data` took out of the
    fight with an Action.DISMISS (dismissed, or replaced by another)."""
    names: set[str] = set()
    for event in round_events(data):
        value = event.get("value")
        if event["action"] == Action.DISMISS and is_summon_event(value):
            names |= set(value["names"])
    return names


def choice_of(char: dict) -> str | None:
    """The choice `char` was summoned with (a drake's Draconic Essence)."""
    return char.get(CHOICE_KEY)


def is_out(char: dict) -> bool:
    """Whether the summon `char` is out: shown to the players and standing.
    A hidden one (an older log's, prepared before it was summoned) isn't."""
    return not char.get("hidden_from_players") and char.get("hp", 0) > 0


def feature_source(feature: Feature) -> str:
    """SOURCE_KEY's value for a summon of `feature`."""
    return f"feature:{feature.name}"


def spell_source(spell_name: str) -> str:
    """SOURCE_KEY's value for a summon of the spell called `spell_name`."""
    return f"{SPELL_SOURCE_PREFIX}{spell_name}"


class Summoner(ABC):
    """Where a summon comes from: one of its owner's features, or a spell
    they cast. Its key is what SOURCE_KEY holds, so a log finds it again
    (source_for)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """The feature's or the spell's name."""

    @property
    @abstractmethod
    def key(self) -> str:
        """SOURCE_KEY's value for its summons."""

    @abstractmethod
    def specs(self, sheet: Character, slot_level: int | None) -> list[SummonSpec]:
        """What it summons for `sheet` (the owner's character), made with a
        slot of `slot_level` (None: no slot was spent)."""


@dataclass(frozen=True)
class FeatureSummoner(Summoner):
    """A feature that summons (Feature.summons)."""

    feature: Feature

    @property
    def name(self) -> str:
        return self.feature.name

    @property
    def key(self) -> str:
        return feature_source(self.feature)

    def specs(self, sheet: Character, slot_level: int | None) -> list[SummonSpec]:
        # A slot that paid for a feature's summon changes only what its
        # SummonContext builds, not which specs it has.
        return self.feature.summons(sheet)


@dataclass(frozen=True)
class SpellSummoner(Summoner):
    """A spell whose casting summons (Spell.summons); the slot it's cast
    with is the summon's (SummonContext.slot_level)."""

    spell: Spell

    @property
    def name(self) -> str:
        return self.spell.name

    @property
    def key(self) -> str:
        return spell_source(self.spell.name)

    def specs(self, sheet: Character, slot_level: int | None) -> list[SummonSpec]:
        level = self.spell.level if slot_level is None else slot_level
        return self.spell.summons(sheet, level)


def spell_summoner(sheet: Character, spell_name: str) -> SpellSummoner | None:
    """The spell called `spell_name` as `sheet`'s character casts it: their
    own copy (with the ability they were granted it with) when they know
    it, else the game's (one cast from the whole list). None when there's no
    such spell."""
    for grant in sheet.spells:
        if grant.name == spell_name:
            return SpellSummoner(grant.spell(grant.ability, grant.ruling))
    spell = spell_called(spell_name)
    return None if spell is None else SpellSummoner(spell)


def summoning_cast(
    caster: dict, spell_name: str, slot_level: int
) -> SpellSummoner | None:
    """The spell `caster` (a combatant dict) casts as `spell_name` with a
    slot of `slot_level`, when that cast summons (its specs at that level
    aren't empty). None for most spells, and for a caster who isn't a
    player: only a player's summons are made."""
    sheet = caster.get("_stat_block")
    if not caster.get("_is_player") or not isinstance(sheet, Character):
        return None
    summoner = spell_summoner(sheet, spell_name)
    if summoner is None or not summoner.specs(sheet, slot_level):
        return None
    return summoner


def cast_level(effect: CustomEffect) -> int:
    """The level the Use / Cast dialog's `effect` casts its spell at: its
    slot's, else the spell's own (0 for anything but a spell)."""
    if effect.slot_level is not None:
        return effect.slot_level
    return effect.pick.spell_level if effect.pick is not None else 0


def effect_summoner(caster: dict | None, effect: CustomEffect) -> SpellSummoner | None:
    """The spell the Use / Cast dialog's `effect` casts, when it's caster's
    cast of a spell that summons (summoning_cast); None for anything else,
    and for a kept area acting again (from_area: its cast summoned already)."""
    pick = effect.pick
    if (
        caster is None
        or effect.from_area
        or pick is None
        or pick.kind != OptionKind.SPELL
        or not pick.counts_uses
    ):
        return None
    return summoning_cast(caster, pick.spell_name or pick.name, cast_level(effect))


@dataclass(frozen=True)
class SummonOrigin:
    """Where a summon comes from: its Summoner, and the SummonSpec of the
    Summoner's that makes it."""

    summoner: Summoner
    spec: SummonSpec

    def is_same(self, summoner: Summoner, spec: SummonSpec) -> bool:
        """Whether this is `summoner`'s `spec`, by their keys and names."""
        return (self.summoner.key, self.spec.name) == (summoner.key, spec.name)


@dataclass(frozen=True)
class SummonSource:
    """A feature that summons, and one of its SummonSpecs: what a player's
    card menu offers to summon."""

    feature: Feature
    spec: SummonSpec

    @property
    def origin(self) -> SummonOrigin:
        return SummonOrigin(FeatureSummoner(self.feature), self.spec)


def feature_summons(sheet: Character) -> list[SummonSource]:
    """Each SummonSpec of `sheet`'s features, with its feature."""
    return [
        SummonSource(feature, spec)
        for feature in sheet.iter_features_with_extensions()
        for spec in feature.summons(sheet)
    ]


def _candidates(sheet: Character, summon: dict) -> list[SummonOrigin]:
    """Where `summon` (one of `sheet`'s character's) could come from: the
    spell its SOURCE_KEY names, at the slot it was made with, or else each
    spec of the character's features (an older log has no source)."""
    source = summon.get(SOURCE_KEY)
    if source is not None and source.startswith(SPELL_SOURCE_PREFIX):
        summoner = spell_summoner(sheet, source.removeprefix(SPELL_SOURCE_PREFIX))
        if summoner is None:
            return []
        slot_level = summon.get(SLOT_KEY)
        return [
            SummonOrigin(summoner, spec) for spec in summoner.specs(sheet, slot_level)
        ]
    return [each.origin for each in feature_summons(sheet)]


def source_for(sheet: Character, summon: dict) -> SummonOrigin | None:
    """Where `summon` comes from, of `sheet`'s (the owner's character):
    the feature or spell that summons it, and its SummonSpec, by SOURCE_KEY
    and SPEC_KEY (a source can have several specs; a spell's are the ones of
    the slot in SLOT_KEY), or in an older log without them by the stat
    block's type."""
    source = summon.get(SOURCE_KEY)
    spec_name = summon.get(SPEC_KEY)
    found = []
    for each in _candidates(sheet, summon):
        if source is not None and each.summoner.key != source:
            continue
        if spec_name is not None and each.spec.name != spec_name:
            continue
        found.append(each)
    if source is not None and len(found) == 1:
        return found[0]
    return next(
        (
            each
            for each in found
            if each.spec.build(sheet, SummonContext()).combatant_type
            == summon.get("combatant_type")
        ),
        None,
    )


def summon_name(owner: str, spec: SummonSpec) -> str:
    """What a summon of `owner`'s is called (before numbering)."""
    return f"{owner}'s {spec.name}"


def old_name(owner: str, combatant_type: str) -> str:
    """What older logs called `owner`'s summon of that type."""
    return f"{owner}'s Companion ({combatant_type})"


def numbered(name: str, taken: set[str]) -> str:
    """`name`, numbered " 2", " 3", ... when it's taken: effects find their
    targets by name."""
    number = 2
    unique = name
    while unique in taken:
        unique = f"{name} {number}"
        number += 1
    return unique


def _card(sheet: Character, spec: SummonSpec, ctx: SummonContext) -> dict:
    """One creature of `spec`, as `sheet`'s features change it."""
    stat_block = spec.build(sheet, ctx)
    for feature in sheet.iter_features_with_extensions():
        feature.modify_summon(sheet, spec, stat_block, ctx)
    return combatant_from_stat_block(stat_block)


def create(
    sheet: Character,
    summoner: Summoner,
    spec: SummonSpec,
    ctx: SummonContext,
    taken: set[str],
) -> list[dict]:
    """The creatures `summoner` (a feature of `sheet`'s character, or a spell
    they cast) summons with `ctx`: spec.count of
    them, out at full Hit Points, each named uniquely among `taken` (the
    names in the fight) and each other."""
    owner = sheet.character_name
    taken = set(taken)
    made = []
    for _ in range(spec.count(sheet, ctx)):
        char = _card(sheet, spec, ctx)
        char["name"] = numbered(summon_name(owner, spec), taken)
        taken.add(char["name"])
        char.pop("hidden_from_players", None)
        char["hp"] = char["max_hp"]
        mark(char, sheet, summoner, spec)
        if ctx.choice is not None:
            char[CHOICE_KEY] = ctx.choice
        if ctx.slot_level is not None:
            char[SLOT_KEY] = ctx.slot_level
        char[FROM_KEY] = {
            "kind": DefinitionKind.SUMMON.value,
            "owner": owner,
            "source": summoner.key,
            "spec": spec.name,
            "choice": ctx.choice,
            "slot": ctx.slot_level,
        }
        made.append(char)
    return made


def mark(char: dict, sheet: Character, summoner: Summoner, spec: SummonSpec):
    """Mark `char` as `sheet`'s character's summon from `summoner`'s `spec`:
    its owner, its source and the spec's rules it follows."""
    char[SUMMON_OF_KEY] = sheet.character_name
    char[SOURCE_KEY] = summoner.key
    char[SPEC_KEY] = spec.name
    char[LIFETIME_KEY] = spec.lifetime.value
    char[TURN_KEY] = spec.turn.value
    char[ON_ZERO_HP_KEY] = spec.on_zero_hp.value


def make_room(existing: list[dict], spec: SummonSpec, new: int) -> list[dict] | None:
    """Room for `new` more summons of `spec` beside `existing` (the ones of
    the same owner and source that are out, oldest first): the ones to
    remove for it ([] when there's room), or None when there's none and the
    spec refuses another (a Reanimated Companion while one is out)."""
    if spec.max_out is None or len(existing) + new <= spec.max_out:
        return []
    if spec.when_full is WhenFull.REFUSED:
        return None
    # The newest of them stay, as many as max_out leaves room for.
    keep = max(spec.max_out - new, 0)
    return existing[: len(existing) - keep]


def carried_state(previous: dict, rested: bool = False) -> dict:
    """What a summon that was `previous` at the end of an earlier encounter
    starts the next one with: its Hit Points and conditions (not ones that
    were ending on a timer or a save, which are fight state), and whether
    it's out. One that died is gone until it's summoned again. `rested`: its
    owner finished a long rest since, and one that lasts past it (its
    SummonSpec's lifetime) is back at full Hit Points with nothing on it."""
    state = carried_past_the_fight(previous, CARRIED_KEYS)
    state.setdefault("hidden_from_players", False)
    if state.get("hp", 1) <= 0:
        state["hidden_from_players"] = True
    elif rested:
        state.update(hp=previous["max_hp"], temp_hp=0, conditions=[])
    return state


@dataclass(frozen=True)
class PlayedLog:
    """An encounter log played, and whether a long rest came after it."""

    data: dict
    rested: bool


@dataclass(frozen=True)
class LastSeen:
    """A combatant as an encounter log left it, and whether a long rest came
    after that log."""

    char: dict
    rested: bool


def last_seen(
    name: str, logs: list[PlayedLog], aliases: tuple[str, ...] = ()
) -> LastSeen | None:
    """The combatant called `name` (or one of `aliases`, the names older logs
    gave it) as the last of the encounter logs `logs` (in the order they were
    played) that has one left it. None when a log after the last that has it
    dismissed it (Action.DISMISS): one taken out of the fight isn't in that
    log's combatants, so an earlier log's would bring it back."""
    names = {name, *aliases}
    found = None
    for played in logs:
        here = None
        for char in played.data.get("combatants", []):
            if char.get("name") in names:
                here = LastSeen(char, played.rested)
        if here is not None:
            found = here
        elif names & dismissed(played.data):
            found = None
    return found


def place_after_owners(order: list[dict], summons: list[dict]) -> list[dict]:
    """`order` with each of `summons` right after its owner (after any
    summon of theirs before it that goes after them too, not one rolling its
    own initiative), or at the end when its owner isn't in it."""
    order = list(order)
    for summon in summons:
        owner = owner_name(summon)
        at = next(
            (i for i, c in enumerate(order) if c["name"] == owner and c is not summon),
            None,
        )
        if at is None:
            order.append(summon)
            continue
        at += 1
        while (
            at < len(order)
            and owner_name(order[at]) == owner
            and follows_owner(order[at])
        ):
            at += 1
        order.insert(at, summon)
    return order
