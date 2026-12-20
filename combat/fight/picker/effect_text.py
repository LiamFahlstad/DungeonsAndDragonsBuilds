"""What a spell's or feature's rules text says its effect is, for the
picker rows of what has no combat effects written on it: the save or attack
it rolls, the damage a hit or failed save deals, the condition it gives and
for how long, the Hit Points it gives, and what a higher slot or character
level adds. Read as strictly as it can be: a form the GM can correct beats
a wrong number they don't notice, so what's unclear is left out and said in
a note."""

import re
from collections.abc import Iterable
from dataclasses import dataclass, replace
from functools import lru_cache

import attr

from combat.lasting_effects.active_effects import UntilTurn
from rules.abilities import Ability
from rules.conditions import Condition
from rules.dice import Dice
from combat_effects.combat_effect import TurnEdge, TurnOf

from ..monster_actions import DAMAGE, DAMAGE_TYPE_NAMES, DamageRoll, JOINED

_ABILITY_NAMES = "|".join(ability.value for ability in Ability)


_CONDITION_NAMES = "|".join(condition.value for condition in Condition)


# "Using a Higher-Level Spell Slot." and "Cantrip Upgrade.": not what the spell
# does at its own level, so they're read for that alone.
_UPGRADE_PARAGRAPH = re.compile(
    r"\s*(?:Using a Higher-Level Spell Slot|At Higher Levels|Cantrip Upgrade)[.:]"
)


_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")


# Someone rolling a save. Merely mentioning one isn't: "Advantage on Wisdom
# saving throws" has no such verb, and neither has "with a successful ... save".
_SAVE = re.compile(
    r"\b(?P<verb>makes?|making|succeeds? on|succeeding on|fails?|failing|repeats?)"
    r"\s+(?:a|an|another|the)\s+(?:DC\s+\d+\s+)?"
    rf"(?P<ability>{_ABILITY_NAMES})(?:\s+or\s+(?P<other>{_ABILITY_NAMES}))?"
    r"\s+(?:saving throw|save)\b"
)


# Saves in the text that aren't the target's. "You must succeed on a DC 15
# Constitution saving throw" and "make a DC 15 Intelligence saving throw" are the
# caster's; Sanctuary's is whoever attacks the target; "must first" is for what a
# target tries later; "allows it to make" is any effect, not this one.
_NOT_THE_TARGETS_SAVE = re.compile(
    r"(?:(?:^|[.,;:]\s*|\n|\band\s+|\bthen\s+|\b[Ww]hen\s+|\b[Ii]f\s+)"
    r"[Yy]ou\s+(?:must\s+|can\s+|then\s+)?"
    r"|\bwho targets\b[^.]*|\bmust first\s+|\ballows? \w+ to\s+)$"
)


_FOR_CONCENTRATION = re.compile(r"\s+to maintain Concentration", re.IGNORECASE)


_SAID_TO_THE_CASTER = re.compile(r"(?:^|[.,:\n])\s*$")


_ATTACK = re.compile(r"\bmakes?\s+(?:[\w-]+\s+){0,4}?spell attacks?\b", re.IGNORECASE)


_HALF = re.compile(r"half (?:as much|the initial) damage")


# What ties a sentence after the roll to its outcome.
_ON_A_FAILED_SAVE = re.compile(r"\bfail(?:s|ed|ure)?\b|\bor take\b", re.IGNORECASE)


_ON_A_HIT = re.compile(r"\bhits?\b", re.IGNORECASE)


# Damage joined onto the first that waits on something isn't part of the roll's.
# "on a failed save" isn't that here, as the monster text's _CONDITIONAL has it.
_WAITS_ON_SOMETHING = re.compile(r"\s+(?:if|while|when|unless|until|at the)\b")


_ANOTHER_AMOUNT = re.compile(r"\binstead\b[^.]*\d+d\d+|\bor \d+d\d+")


_MODIFIER = r"(?P<modifier>\s+(?:plus|\+)\s+your spellcasting ability modifier)?"


# As well as what a monster's text has: "Force damage equal to 1d8 plus your
# spellcasting ability modifier", and "3d6 Acid, Cold, or Fire damage".
_DAMAGE_ROLL = re.compile(
    f"{DAMAGE.pattern}"
    r"|(?P<named_type>[A-Za-z]+)(?P<named_or>\s+or\s+[A-Za-z]+)?\s+damage"
    rf"(?:\s+\(your choice\))?\s+equal to\s+(?P<equal_dice>\d+d\d+){_MODIFIER}"
    r"|(?P<list_dice>\d+d\d+)\s+(?:[A-Za-z]+,\s+)+(?:or\s+)?[A-Za-z]+\s+damage"
)


_ANY_DAMAGE = re.compile(r"\d+d\d+[^.\n]*?\bdamage\b|\bdamage\b[^.\n]*?\d+d\d+")


REPEATS_THE_SAVE = re.compile(
    r"end of each of (?:its|their|the [\w ]+['’]s) turns", re.IGNORECASE
)


_HAS_CONDITION = re.compile(
    rf"\b(?:has|have|having) the ({_CONDITION_NAMES})"
    rf"(?: or ({_CONDITION_NAMES}))? condition\b"
)


# "If it has the Charmed condition" and "ends early if you ... have the
# Incapacitated condition": what it asks about, not what it inflicts. "If it
# has 150 Hit Points or fewer, it has the Stunned condition" and "when you cast
# the spell must succeed on a ... saving throw or have" do inflict it.
_NOT_INFLICTED = re.compile(
    r"(?:\b(?:if|while|whenever|when|unless|until)\b"
    r"(?![^,]*\b(?:sav(?:e|ing throw)|fails?)\b)[^,]*"
    # "a creature that is possessed by or has the Charmed condition"
    r"|\b(?:that|who|which)\s+(?:is\b[^,]*\bor\s+)?"
    r"|\b(?:you|not|no longer)\s+|n['’]t\s+)$",
    re.IGNORECASE,
)


_UPCAST = re.compile(
    r"(?P<subject>[^.]*?)\s+increases?\s+by\s+(?P<dice>\d+d\d+)\b[^.]*?"
    r"for (?:each|every) (?:spell )?slot(?: level)? above"
)


_ONE_DAMAGE = re.compile(
    r"(?:all |the |this spell['’]s |the spell['’]s )*"
    r"(?:initial |base |extra )?damage(?: \(both initial and later\))?",
    re.IGNORECASE,
)


ANY_UPCAST = re.compile(r"\bdamage\b[^.]*\bslot\b")


CANTRIP_STEP = re.compile(r"\b(5|11|17)(?:th level)?\s*\((\d+d\d+)")


# One option of several, on a line of its own: "Grovel. The target has the
# Prone condition". What it does isn't what the spell always does.
_OPTION_LINE = re.compile(
    r"([A-Z][\w'’-]*(?:\s+(?:[A-Z][\w'’-]*|of|the|and|or|a|to|in|on))*)\.\s"
)


# How long a condition lasts, when that's a turn: "until the end of its next
# turn", "until the start of the lich's next turn".
_UNTIL_A_TURN = re.compile(
    r"until the (start|end) of (your|its|their|the [\w -]+?['’]s) next turn",
    re.IGNORECASE,
)


_THE_TARGETS = re.compile(r"(?:its|their|the (?:target|creature)['’]s)", re.IGNORECASE)


_HEALS = re.compile(r"\bregains?\b[^.]*\bHit Points?\b")


# Hit Points a spell gives each target now: "regains Hit Points equal to 2d4
# plus your spellcasting ability modifier", "regain 2d8 Hit Points", "gain
# 2d4 + 4 Temporary Hit Points". A number other than dice ("regains 1 Hit
# Point", "equal to half the damage") is a rider, not what it does.
_AMOUNT = r"\d+d\d+(?: \+ \d+)?"


# A stat block writes the average first: "regains 13 (2d8 + 4) Hit Points".
_HEAL_AMOUNT = re.compile(
    rf"\bregains?\s+(?:a number of\s+)?Hit Points equal to ({_AMOUNT})"
    r"(\s+plus your spellcasting ability modifier)?"
    rf"|\bregains?\s+({_AMOUNT}) Hit Points\b"
    rf"|\bregains?\s+\d+ \(({_AMOUNT})\) Hit Points\b"
)


_TEMP_HP_AMOUNT = re.compile(
    rf"\bgains?\s+(?:a number of\s+)?Temporary Hit Points equal to ({_AMOUNT})"
    r"(\s+plus your spellcasting ability modifier)?"
    rf"|\bgains?\s+({_AMOUNT}|\d+) Temporary Hit Points\b"
    rf"|\bgains?\s+\d+ \(({_AMOUNT})\) Temporary Hit Points\b"
)


_HEAL_UPCAST = re.compile(r"healing increases by (\d+d\d+)")


# "5 additional Temporary Hit Points", "The Temporary Hit Points and the Cold
# damage both increase by 5", "the number of Temporary Hit Points you gain
# from this spell increases by 5".
_TEMP_HP_UPCAST = re.compile(
    r"(\d+d\d+|\d+) additional Temporary Hit Points"
    r"|Temporary Hit Points[^.,]*?\bincreases? by (\d+d\d+|\d+)"
)


# "You gain 2d4 + 4 Temporary Hit Points": the caster's, not a target's. It's
# what comes before the amount in its sentence.
_JUST_YOU = re.compile(r"\s*You\s*")


# A rules text that takes cover away from what it rolls ("The target gains
# no benefit from Half Cover or Three-Quarters Cover for this save").
_IGNORES_COVER = re.compile(
    r"(?:no benefit from|ignores?) Half Cover (?:or|and) Three-Quarters Cover",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class HitPointGain:
    """Hit Points an effect gives each target: regained, or temporary."""

    dice: Dice
    temporary: bool = False
    add_modifier: bool = False
    upcast: Dice | None = None  # per slot level above the spell's
    # "You gain ...": they're the caster's.
    is_the_casters: bool = False


@dataclass(frozen=True)
class EffectText:
    """What a spell's or feature's rules text says its effect is."""

    ability: Ability | None = None
    is_attack: bool = False
    half_on_save: bool = False
    repeat_save: bool = False
    damage: tuple[DamageRoll, ...] = ()
    condition: str = ""
    notes: tuple[str, ...] = ()
    # Whether the damage adds the caster's spellcasting ability modifier.
    adds_modifier: bool = False
    # Whether it states damage anywhere (filled in or not), and heals anyone.
    states_damage: bool = False
    heals: bool = False
    # The condition's duration, when that's a turn (see EffectOption.until).
    until: UntilTurn | None = None
    # Hit Points it gives each target now, if any.
    gain: HitPointGain | None = None
    # The upcasting and cantrip paragraphs, for working out higher levels.
    upgrades: tuple[str, ...] = ()
    # What it rolls takes no benefit from Half Cover or Three-Quarters Cover
    # (Spellfire Flare's "no benefit from Half Cover or Three-Quarters Cover").
    ignores_cover: bool = False


def _last_sentence(text: str) -> str:
    """The last sentence of `text` (all of it when it has one)."""
    return _SENTENCE_END.split(text)[-1]


def _until_a_turn(text: str) -> UntilTurn | None:
    """UntilTurn(END, TARGET) for "until the end of its next turn" and the
    like at the start of `text`'s first sentence's rest. "Its" is the
    target's; "your" or "the lich's" the source's."""
    sentence = _SENTENCE_END.split(text)[0]
    match = _UNTIL_A_TURN.search(sentence)
    if match is None:
        return None
    whose = TurnOf.TARGET if _THE_TARGETS.fullmatch(match[2]) else TurnOf.SOURCE
    return UntilTurn(TurnEdge(match[1].lower()), whose)


@dataclass(frozen=True)
class InflictedCondition:
    """The rules condition a text puts on someone ("" for none), the one it
    offers instead, how long it lasts if that's a turn, and a note for the
    GM."""

    name: str = ""
    other: str = ""
    until: UntilTurn | None = None
    note: str = ""


def inflicted_condition(text: str) -> InflictedCondition:
    """The first rules condition `text` puts on someone. Only "has the
    Stunned condition" counts: a bare "Stunned" could be anything, like what a
    spell cures. One only in an option ("Grovel. ...") isn't what it always
    does, so it's the note that says it."""
    in_options: dict[str, list[str]] = {}
    for match in _HAS_CONDITION.finditer(text):
        if _NOT_INFLICTED.search(_last_sentence(text[: match.start()])):
            continue
        line = text[text.rfind("\n", 0, match.start()) + 1 :]
        option = _OPTION_LINE.match(line)
        if option is not None:
            in_options.setdefault(match[1], []).append(option[1])
            continue
        return InflictedCondition(
            match[1], match[2] or "", _until_a_turn(text[match.end() :])
        )
    if not in_options:
        return InflictedCondition()
    condition, options = next(iter(in_options.items()))
    names = ", ".join(dict.fromkeys(options))
    return InflictedCondition(
        note=f"{condition} only with one of its options ({names})."
    )


def _targets_save(body: str, save: re.Match[str]) -> bool:
    """Whether this is a save the target rolls."""
    before = body[: save.start()]
    if _NOT_THE_TARGETS_SAVE.search(before):
        return False
    if _FOR_CONCENTRATION.match(body, save.end()):
        return False
    return not (save["verb"] == "make" and _SAID_TO_THE_CASTER.search(before))


@dataclass(frozen=True)
class RollDamage:
    """The damage a roll deals, read from a text: its parts, the text after
    them, and whether they add the spellcasting ability modifier."""

    rolls: tuple[DamageRoll, ...] = ()
    after: str = ""
    adds_modifier: bool = False


def _joined_rolls(text: str) -> RollDamage:
    """The first damage in `text` with any joined straight onto it, what comes
    after, and whether it adds a spellcasting modifier. As
    monster_actions._damage_rolls has it, for a sentence that's already the
    roll's outcome."""
    rolls: list[DamageRoll] = []
    position = 0
    adds_modifier = False
    for match in _DAMAGE_ROLL.finditer(text):
        between = text[position : match.start()]
        if rolls and (
            not JOINED.fullmatch(between)
            or _WAITS_ON_SOMETHING.match(text, match.end())
        ):
            break
        word = match["type"] or match["named_type"]
        chosen = match["or"] or match["named_or"] or match["list_dice"]
        damage_type = DAMAGE_TYPE_NAMES.get(word.lower()) if word else None
        if word and damage_type is None and not chosen:
            break  # "3d6 extra damage": which of its parts isn't said
        groups = ("dice", "bare", "flat", "equal_dice", "list_dice")
        dice = next(filter(None, map(match.group, groups)))
        rolls.append(DamageRoll(Dice.parse(dice), None if chosen else damage_type))
        adds_modifier = adds_modifier or bool(match["modifier"])
        position = match.end()
    return RollDamage(tuple(rolls), text[position:], adds_modifier)


def _damage_of_the_roll(body: str, roll: re.Match[str], is_attack: bool) -> RollDamage:
    """_joined_rolls for the damage a hit or failed save deals, from the roll's
    own sentence or a later one tied to how it went, with the next sentence
    added to what comes after. Damage anywhere else is for something else:
    Web's for the webs burning, Enervation's 2d8 on later turns."""
    tied = _ON_A_HIT if is_attack else _ON_A_FAILED_SAVE
    sentences = [s for s in _SENTENCE_END.split(body[roll.start() :]) if s.strip()]
    for index, sentence in enumerate(sentences):
        if index and not tied.search(sentence):
            continue
        joined = _joined_rolls(sentence)
        if joined.rolls:
            after = " ".join([joined.after, *sentences[index + 1 : index + 2]])
            return replace(joined, after=after)
    return RollDamage()


def _roll_notes(
    saves: list[re.Match[str]],
    attack: re.Match[str] | None,
    rolls: tuple[DamageRoll, ...],
    after: str,
) -> list[str]:
    """What the GM should check about how the roll was read."""
    notes = []
    if saves and attack is not None:
        first, second = "a saving throw", "an attack roll"
        if attack.start() < saves[0].start():
            first, second = second, first
        notes.append(f"It has {second} too: {first} comes first, so it's set.")
    abilities = list(dict.fromkeys(save["ability"] for save in saves))
    if saves and saves[0]["other"]:
        notes.append(f"The target rolls {saves[0]['ability']} or {saves[0]['other']}.")
    elif len(abilities) > 1 and attack is None:
        others = " and ".join(abilities[1:])
        notes.append(f"Also {others} saves in the text: {abilities[0]} is set.")
    if rolls and _ANOTHER_AMOUNT.search(after):
        notes.append("The text gives another amount or type: the first is filled in.")
    if any(roll.damage_type is None for roll in rolls):
        notes.append("Its damage is of a type to choose: give one.")
    return notes


@lru_cache(maxsize=None)
def read_effect_text(text: str) -> EffectText:
    """What an effect's rules text rolls and does. The picker reads every spell
    in the game each time it opens, so this is kept once read."""
    lines = text.splitlines()
    body = "\n".join(line for line in lines if not _UPGRADE_PARAGRAPH.match(line))
    upgrades = tuple(line for line in lines if _UPGRADE_PARAGRAPH.match(line))
    saves = [save for save in _SAVE.finditer(body) if _targets_save(body, save)]
    attack = _ATTACK.search(body)
    is_attack = attack is not None and (not saves or attack.start() < saves[0].start())
    is_save = bool(saves) and not is_attack
    roll = attack if is_attack else saves[0] if saves else None
    damage = RollDamage()
    if roll is not None:
        damage = _damage_of_the_roll(body, roll, is_attack)
    rolls = damage.rolls
    condition = inflicted_condition(body)
    notes = _roll_notes(saves, attack, rolls, damage.after)
    states_damage = bool(_ANY_DAMAGE.search(body))
    if not rolls and states_damage:
        notes.append("Its text states damage that isn't filled in: check it.")
    if condition.other:
        notes.append(f"The condition can be {condition.other} instead.")
    if condition.note:
        notes.append(condition.note)
    if is_save:
        sentence = _last_sentence(body[: saves[0].end()])
        if "unwilling" in sentence.lower():
            notes.append("Only an unwilling target rolls this save.")
    return EffectText(
        ability=Ability(saves[0]["ability"]) if is_save else None,
        is_attack=is_attack,
        half_on_save=is_save and bool(_HALF.search(body)),
        repeat_save=is_save
        and any(
            REPEATS_THE_SAVE.search(sentence)
            and re.search(r"\bsav(?:e|ing throw)\b", sentence)
            for sentence in _SENTENCE_END.split(body)
        ),
        damage=rolls,
        condition=condition.name,
        notes=tuple(notes),
        adds_modifier=damage.adds_modifier,
        states_damage=states_damage,
        heals=bool(_HEALS.search(body)),
        until=condition.until,
        upgrades=upgrades,
        gain=read_gain(body, upgrades),
        ignores_cover=bool(_IGNORES_COVER.search(body)),
    )


def read_gain(body: str, upgrades: tuple[str, ...]) -> HitPointGain | None:
    """The Hit Points the text gives each target, and what more a higher slot
    gives."""
    for pattern, upcast, temporary in (
        (_HEAL_AMOUNT, _HEAL_UPCAST, False),
        (_TEMP_HP_AMOUNT, _TEMP_HP_UPCAST, True),
    ):
        match = pattern.search(body)
        if match is None:
            continue
        more = next((m for m in map(upcast.search, upgrades) if m is not None), None)
        sentence = _SENTENCE_END.split(body[: match.start()])[-1]
        return HitPointGain(
            Dice.parse(match[1] or match[3] or match[4]),
            temporary=temporary,
            add_modifier=bool(match[2]),
            upcast=Dice.parse(next(g for g in more.groups() if g)) if more else None,
            is_the_casters=bool(_JUST_YOU.fullmatch(sentence)),
        )
    return None


def upcast_dice(
    rolls: tuple[DamageRoll, ...], upgrades: Iterable[str]
) -> tuple[Dice | None, ...]:
    """What each of rolls gains per slot level above the spell's (None: it
    doesn't): () when the text doesn't say clearly which of them grows, and
    by how much."""
    for upgrade in upgrades:
        match = _UPCAST.search(_UPGRADE_PARAGRAPH.sub("", upgrade))
        if match is None:
            continue
        subject = match["subject"].split(",")[-1].strip()
        dice = Dice.parse(match["dice"])
        named = [
            type_name
            for type_name in DAMAGE_TYPE_NAMES.values()
            if re.search(rf"\b{type_name}\b", subject, re.IGNORECASE)
        ]
        if named:
            if set(named) - {roll.damage_type for roll in rolls}:
                return ()  # it's for damage that wasn't filled in
            return tuple(dice if roll.damage_type in named else None for roll in rolls)
        if re.match(r"(?:all|both)\b", subject, re.IGNORECASE):
            return tuple(dice for _ in rolls)
        if len(rolls) == 1 and _ONE_DAMAGE.fullmatch(subject):
            return (dice,)
    return ()


def with_cantrip_level(
    rolls: tuple[DamageRoll, ...], upgrades: Iterable[str], level: int
) -> tuple[DamageRoll, ...]:
    """A cantrip's damage at a character's level: "increases by 1d10 when you
    reach levels 5 (2d10), 11 (3d10), and 17 (4d10)". Only for one part of
    damage rolling the same die, as the others don't say which it means."""
    if len(rolls) != 1 or rolls[0].dice.is_flat:
        return rolls
    dice = rolls[0].dice
    for upgrade in upgrades:
        steps = [
            Dice.parse(step)
            for reached, step in CANTRIP_STEP.findall(upgrade)
            if int(reached) <= level
        ]
        if steps and steps[-1].terms[0][1] == dice.terms[0][1]:
            return (attr.evolve(rolls[0], dice=dice.with_first_die(steps[-1])),)
    return rolls
