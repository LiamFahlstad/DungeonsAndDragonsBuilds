"""Check, compare, draft and add spells' combat effects, and report on
features': what a spell's or feature's combat_effects() returns, which the
combat UI's Custom Effect picker fills its form from. They are written in Python, in the spell's class
(character_content/spells/spell_classes): a list of CombatEffect objects
(model/content/combat_effect.py), one per way to cast the spell, or [] for a
spell with nothing to apply. Every spell is a class; `add` turns a spell
scraped since (a JSON record without a class) into one to give it its
effects (character_content/spells/spell_class_converter.py).

Usage (from the repo root):
    python .claude/skills/combat-effects/combat_effects.py check
        # every class's effects follow the rubric's checks (exit 1 if not)
    python .claude/skills/combat-effects/combat_effects.py todo [--level N] [--class Wizard] [--campaign time_loop_pr] [--name X ...]
        # spells without combat effects, and where each one's go
    python .claude/skills/combat-effects/combat_effects.py draft [filters as todo] --out <scratch>/draft.py
        # a draft per spell without effects, read from its text, as Python, and a review sheet on stdout
    python .claude/skills/combat-effects/combat_effects.py add <scratch>/draft.py [--force]
        # check the reviewed EFFECTS and write each into its spell's class (made from its JSON if need be)
    python .claude/skills/combat-effects/combat_effects.py compare [filters as todo] [--all]
        # where each spell's effects and the text reading disagree (only the disagreements unless --all)
    python .claude/skills/combat-effects/combat_effects.py features --campaign curse_of_the_lich [--member Edmund] [--all]
        # each party member's features still read from their text, and where each one's class is
    python .claude/skills/combat-effects/combat_effects.py coverage
        # one line per campaign: its spells and features described so far, and their triggers
    python .claude/skills/combat-effects/combat_effects.py triggers --campaign curse_of_the_lich [--all]
        # party features whose text has a Trigger fact but no row with a trigger and no reason (Feature.untriggered); exit 1 if any
    python .claude/skills/combat-effects/combat_effects.py notes [--min 3]
        # notes written for three or more spells or features: a field the model may be missing
    python .claude/skills/combat-effects/combat_effects.py stats [--campaign curse_of_the_lich]
        # notes naming AC, a defense, Speed, the Hit Point maximum or size, and whether a modifier counts it

A draft is a starting point, never an entry: the text reading it comes from is
what these effects exist to replace. Review every field against the spell's
description before `add`.
"""

import argparse
import inspect
import re
from collections import defaultdict
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from character_content.spells import spell_class_converter as converter  # noqa: E402
from character_content.spells.spell_factory import (
    ClassSpell,
    DataSpell,
    SpellFactory,
)  # noqa: E402
from combat.fight.picker.effect_text import (  # noqa: E402
    CANTRIP_STEP,
    read_effect_text,
    upcast_dice,
)
from combat.fight.picker.spell_rows import spell_option  # noqa: E402
from rules.abilities import Ability  # noqa: E402
from rules.conditions import Condition  # noqa: E402
from model.content.combat_adjustments import Adjustment  # noqa: E402
from model.content.combat_effect import CombatEffect  # noqa: E402
from model.content.combat_triggers import trigger_problems  # noqa: E402
from model.content.feature_text import Facts, Option  # noqa: E402


def _spell_classes() -> dict:
    """Every spell's class, by its name (ClassSpell.all_classes)."""
    return {
        spell_class.rules.name: spell_class for spell_class in ClassSpell.all_classes()
    }


_CONDITIONS = {condition.value for condition in Condition}
_SHORT_ABILITY = {ability.short_name: ability.value for ability in Ability}
# A monster with known numbers, so options show a DC and a bonus.
CASTER = {
    "name": "Caster",
    "actions": [
        {
            "name": "Spellcasting",
            "description": "It casts a spell (spell save DC 15, +7 to hit with spell attacks).",
        }
    ],
}


# ---------------------------------------------------------------------------
# The rubric's checks


def effect_problems(name: str, effects: list[CombatEffect], spell) -> list[str]:
    """Where a spell's effects break a rubric rule a script can check: a
    condition that's neither a rules condition nor the spell's own badge,
    cantrip dice on a levelled spell, upcast dice on a cantrip, a trigger
    that comes `after` no other row of the spell."""
    problems = list(trigger_problems(name, effects))
    for index, effect in enumerate(effects):
        for condition in effect.conditions:
            if condition.name not in _CONDITIONS | {name}:
                problems.append(
                    f"{name!r}[{index}]: condition {condition.name!r} is neither"
                    " a rules condition nor the spell's own name (its badge)"
                )
        if spell.level > 0 and any(d.cantrip for d in effect.damage):
            problems.append(
                f"{name!r}[{index}]: cantrip steps on a level {spell.level} spell"
            )
        if spell.level == 0 and any(d.upcast for d in effect.damage):
            problems.append(f"{name!r}[{index}]: upcast on a cantrip")
    return problems


# ---------------------------------------------------------------------------
# Picking spells


def campaign_names() -> list[str]:
    """The campaigns that have a party."""
    from combat.encounters.campaigns import CAMPAIGNS

    return sorted(n for n, c in CAMPAIGNS.items() if c.config is not None)


_PARTIES: dict[str, list[dict]] = {}


def campaign_party(campaign_name: str) -> list[dict]:
    """The campaign's party members, as the combat UI's combatants (built
    once per run)."""
    from combat.fight.new_combatant import combatant_from_character
    from combat.encounters.campaigns import CAMPAIGNS

    if campaign_name not in _PARTIES:
        campaign = CAMPAIGNS.get(campaign_name)
        if campaign is None:
            sys.exit(f"No campaign {campaign_name!r}; known: {campaign_names()}")
        _PARTIES[campaign_name] = [
            combatant_from_character(builder().build())
            for builder in campaign.config.party.members
        ]
    return _PARTIES[campaign_name]


def campaign_spells(campaign_name: str) -> set[str]:
    """The spells the campaign's party members have."""
    names: set[str] = set()
    for combatant in campaign_party(campaign_name):
        names.update(combatant["_spell_objects"])
    return names


def chosen_spells(args) -> list:
    """The spells the filters pick, sorted by level and name."""
    wanted = set(args.name or [])
    if args.campaign:
        wanted |= campaign_spells(args.campaign)
    # A name or campaign filter that finds no spells (a campaign without a
    # party yet) picks none, not every spell.
    by_name = bool(args.name or args.campaign)
    picked = []
    for spell in SpellFactory.all_spells():
        if by_name and spell.name not in wanted:
            continue
        if args.level is not None and spell.level != args.level:
            continue
        if args.cls and args.cls not in spell.classes:
            continue
        picked.append(spell)
    unknown = wanted - {spell.name for spell in SpellFactory.all_spells()}
    if unknown:
        sys.exit(f"Unknown spell(s): {sorted(unknown)}")
    return sorted(picked, key=lambda spell: (spell.level, spell.name))


def text_only(spell) -> DataSpell | None:
    """The spell as its scraped record, which has no combat effects: what
    the picker reads from its text. None for a spell only a class has."""
    data = SpellFactory._load_json().get(spell.name)
    if data is None:
        return None
    return DataSpell(data)


def destination(spell) -> str:
    """Where `add` writes the spell's effects."""
    classes = _spell_classes()
    if spell.name in classes:
        module = classes[spell.name].__module__.rsplit(".", 1)[-1]
        return f"class in {module}.py"
    try:
        converter.class_source(spell)
    except converter.CannotConvert as reason:
        return f"nowhere yet: can't be a class ({reason}); fix its record first"
    return f"new class in {converter.module_name(spell.level)}.py"


# ---------------------------------------------------------------------------
# Drafting


def improved_facts(spell) -> list[tuple[str, str]]:
    """Every [label, value] row of the spell's improved description, options
    included: a second reading of the same rules to check a draft against."""
    rows: list[tuple[str, str]] = []

    def walk(blocks):
        for block in blocks or ():
            if isinstance(block, Facts):
                rows.extend((label, value) for label, value in block.rows)
            elif isinstance(block, Option):
                walk(block.blocks)

    walk(spell.improved_description)
    return rows


def improved_reading(spell) -> dict:
    """What the improved description's rows say the roll is."""
    facts = improved_facts(spell)
    labels = {label.lower(): value for label, value in facts}
    reading: dict = {"roll": "none", "save_ability": None, "dice": []}
    if "attack" in labels:
        reading["roll"] = "attack"
    elif "save" in labels:
        reading["roll"] = "save"
        word = re.match(r"\s*([A-Za-z]*)", labels["save"])[1]  # type: ignore[index]
        reading["save_ability"] = _SHORT_ABILITY.get(word, word)
    # Every row with one of these labels, in order: a spell often has two
    # "Damage" rows, what it deals and, later, "+1d6 for each slot level".
    for wanted in ("failed save", "on a hit", "damage"):
        for label, value in facts:
            if label.lower() == wanted and not value.lstrip().startswith("+"):
                reading["dice"] += re.findall(r"\d+d\d+", value)
    return reading


def draft_entry(spell) -> tuple[list, list[str]]:
    """A draft entry (one effect, as to_dict() data) read from the spell's
    text, and what to check about it."""
    text = read_effect_text(spell.description)
    effect: dict = {}
    if text.is_attack:
        effect["roll"] = "attack"
    elif text.ability is not None:
        effect["roll"] = "save"
        effect["save_ability"] = text.ability.value
        if text.half_on_save:
            effect["half_on_success"] = True
        if text.repeat_save:
            effect["repeat_save"] = True
    upcast = upcast_dice(text.damage, text.upgrades) if spell.level else ()
    damage = []
    for index, roll in enumerate(text.damage):
        # to_dict() data: an amount is its text.
        part: dict = {"dice": str(roll.dice), "damage_type": roll.damage_type}
        if roll.damage_type is None:
            part["choices"] = []
        more = upcast[index] if upcast else None
        if more is not None:
            part["upcast"] = str(more)
        if text.adds_modifier:
            part["add_modifier"] = True
        damage.append(part)
    if spell.level == 0 and len(damage) == 1:
        steps = dict(
            (at, dice)
            for upgrade in text.upgrades
            for at, dice in CANTRIP_STEP.findall(upgrade)
        )
        if set(steps) == {"5", "11", "17"}:
            damage[0]["cantrip"] = steps
    if damage:
        effect["damage"] = damage
    gain = text.gain  # the combat UI's own reading of healing
    if gain is not None and not damage:
        key = "temp_hp" if gain.temporary else "healing"
        effect[key] = {"dice": str(gain.dice)}
        if gain.upcast is not None:
            effect[key]["upcast"] = str(gain.upcast)
        if gain.add_modifier:
            effect[key]["add_modifier"] = True
    if text.condition:
        condition: dict = {"name": text.condition}
        if text.until is not None:
            condition["until"] = [text.until.edge.value, text.until.of.value]
        effect["conditions"] = [condition]
    elif not (damage or gain or spell.duration_seconds == 0):
        # What the picker did before entries said so: a spell with nothing
        # else to show puts its own name on its targets. Keep it or drop it.
        effect["conditions"] = [{"name": spell.name}]
    checks = list(text.notes)
    if gain is not None and damage:
        checks.append("It also gives Hit Points: say so in notes.")
    if effect.get("conditions") == [{"name": spell.name}]:
        checks.append("Its own name as a badge: keep it only if it marks the target.")
    improved = improved_reading(spell)
    if improved_facts(spell):
        mismatches = []
        if improved["roll"] != effect.get("roll", "none"):
            mismatches.append(f"roll: improved says {improved['roll']}")
        ability = effect.get("save_ability")
        if improved["save_ability"] and improved["save_ability"] != ability:
            mismatches.append(f"save: improved says {improved['save_ability']}")
        dice = [part["dice"].split()[0] for part in damage]
        if improved["dice"] and dice and improved["dice"][: len(dice)] != dice:
            mismatches.append(f"damage: improved says {improved['dice']}")
        checks.append(
            "Improved description DIFFERS: " + "; ".join(mismatches)
            if mismatches
            else "Improved description agrees on roll, save and damage."
        )
    else:
        checks.append("No improved description to check against.")
    return [effect], checks


def draft_source(entry: list) -> tuple[str, str | None]:
    """A draft entry as Python: CombatEffect calls with enums, as the
    spell's class will say it. One the model refuses (a damage type to
    choose with no choices yet) stays a dict, with the reason, so `add`
    refuses it until it's written out."""
    try:
        effects = [CombatEffect.from_dict(data) for data in entry]
    except ValueError as error:
        return repr(entry), str(error)
    return converter.source_of(effects), None


_DRAFT_HEAD = '''"""Combat effects drafted from each spell's text by combat_effects.py
draft: a starting point, never an entry. Review every effect against the
spell's full description (the review sheet) and the skill's rubric, then
    python .claude/skills/combat-effects/combat_effects.py add <this file>
which writes each spell's list into its class's combat_effects().
"""
'''


def draft_module(drafts: dict[str, tuple[str, list[str]]]) -> str:
    """The draft file: EFFECTS, each spell's draft as Python with its checks
    as comments above it, and the imports that needs."""
    body = ["EFFECTS = {"]
    for name, (source, checks) in drafts.items():
        body += [f"    # {line}" for check in checks for line in check.splitlines()]
        body.append(f"    {name!r}: {source},")
    body.append("}")
    code = "\n".join(body) + "\n"
    imports = converter.effect_import_lines(code)
    return _DRAFT_HEAD + "\n" + "\n".join(imports) + "\n\n" + code


def load_effects(path: str) -> dict:
    """The EFFECTS a reviewed draft file defines."""
    namespace = runpy.run_path(path)
    effects = namespace.get("EFFECTS")
    if not isinstance(effects, dict):
        sys.exit(f"{path} defines no EFFECTS dict")
    return effects


# ---------------------------------------------------------------------------
# Commands


def cmd_check(_args) -> int:
    problems = feature_problems()
    classes = _spell_classes()
    described = 0
    for name, spell_class in sorted(classes.items()):
        where = spell_class.__module__.rsplit(".", 1)[-1] + ".py"
        try:
            spell = spell_class()
            effects = spell.combat_effects()
        except Exception as error:  # a class whose effects don't build
            problems.append(f"{where}: {name!r}: {error!r}")
            continue
        if effects is None:
            continue
        described += 1
        problems += [f"{where}: {p}" for p in effect_problems(name, effects, spell)]
    print(f"spell classes: {described} of {len(classes)} with combat effects")
    print(f"party features: checked for {', '.join(campaign_names())}")
    for problem in problems:
        print("PROBLEM", problem)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_todo(args) -> int:
    missing = [s for s in chosen_spells(args) if s.combat_effects() is None]
    for spell in missing:
        print(f"L{spell.level} {spell.name:32} -> {destination(spell)}")
    print(f"{len(missing)} spell(s) without combat effects")
    return 0


def cmd_draft(args) -> int:
    drafts: dict[str, tuple[str, list[str]]] = {}
    for spell in chosen_spells(args):
        if spell.combat_effects() is not None:
            continue
        entry, checks = draft_entry(spell)
        source, refused = draft_source(entry)
        if refused:
            checks.append(
                f"NOT AN EFFECT YET ({refused}): write it as CombatEffect(...)"
            )
        checks.insert(0, f"{spell.name}: level {spell.level}, -> {destination(spell)}")
        drafts[spell.name] = (source, checks)
        print(f"===== {spell.name} (level {spell.level}, {spell.source})")
        print(f"Casting time: {spell.casting_time} | Duration: {spell.duration}")
        print(spell.description)
        print("Draft:", source)
        for check in checks[1:]:
            print("Check:", check)
        print()
    if args.out:
        Path(args.out).write_text(draft_module(drafts), encoding="utf-8")
        subprocess.run([sys.executable, "-m", "black", "-q", args.out], check=False)
        print(f"{len(drafts)} draft(s) written to {args.out}")
    return 0


def cmd_add(args) -> int:
    new = load_effects(args.file)
    records = SpellFactory._load_json()
    classes = _spell_classes()
    to_set: dict[str, list[CombatEffect]] = {}
    to_convert: dict[str, list[CombatEffect]] = {}
    unchanged = []
    problems = []
    for name, value in new.items():
        if name not in classes and name not in records:
            problems.append(f"{name!r} is not a spell")
            continue
        if not isinstance(value, list) or not all(
            isinstance(effect, CombatEffect) for effect in value
        ):
            problems.append(
                f"{name!r}: expected a list of CombatEffect, got {value!r}"
                " (a draft that didn't build? write it as CombatEffect(...))"
            )
            continue
        spell = SpellFactory.create(name)
        found = effect_problems(name, value, spell)
        if found:
            problems += found
            continue
        old = spell.combat_effects()
        if old == value:
            unchanged.append(name)
            continue
        if old is not None and not args.force:
            problems.append(f"{name!r} already has combat effects (use --force)")
            continue
        if name in classes:
            to_set[name] = value
            continue
        try:
            converter.class_source(DataSpell(records[name]), value)
        except converter.CannotConvert as reason:
            problems.append(
                f"{name!r} can't be a class ({reason}): fix its record first"
            )
            continue
        to_convert[name] = value
    if problems:
        for problem in problems:
            print("PROBLEM", problem)
        print("Nothing written.")
        return 1

    status = 0
    if to_convert:
        result = converter.convert(
            [DataSpell(records[name]) for name in to_convert], to_convert
        )
        status |= _report(result, "converted to a class, with these effects")
    if to_set:
        result = converter.set_combat_effects(to_set)
        status |= _report(result, "combat_effects() written in its class")
    for name in unchanged:
        print(f"{name}: unchanged")
    return status


def _report(result, what: str) -> int:
    if result.problems:
        for problem in result.problems:
            print("PROBLEM", problem)
        print("Nothing kept of that step: its files were put back.")
        return 1
    for name in result.done:
        print(f"{name}: {what}")
    for path in result.written:
        print(f"  wrote {path.relative_to(ROOT).as_posix()}")
    return 0


_COMPARED = (
    ("roll", lambda o: o.roll),
    ("ability", lambda o: o.ability),
    ("half", lambda o: o.half_on_save),
    ("repeat", lambda o: o.repeat_save),
    ("damage", lambda o: o.damage),
    ("upcast", lambda o: o.upcast),
    ("condition", lambda o: o.condition),
    ("until", lambda o: o.until),
)


def cmd_compare(args) -> int:
    for spell in chosen_spells(args):
        if spell.combat_effects() is None:
            continue
        record = text_only(spell)
        if record is None:
            print(f"{spell.name}: no scraped record, no text reading to compare")
            continue
        described = spell_option(spell, CASTER)
        read = spell_option(record, CASTER)
        differences = [
            f"{label}: checked {get(described)!r}, text {get(read)!r}"
            for label, get in _COMPARED
            if get(described) != get(read)
        ]
        if differences or args.all:
            print(f"{spell.name}: {'same' if not differences else ''}")
            for difference in differences:
                print("   ", difference)
    return 0


# ---------------------------------------------------------------------------
# Features (a campaign's party: features are described party by party)

# What a feature's combat_effects() say, for `features` and `coverage`.
DESCRIBED = "described"
NOTHING = "nothing to apply"
FROM_TEXT = "read from its text"
PASSIVE = "passive, no row"
EXTENSION = "extension, no row"


def walk_features(combatant: dict):
    """(feature, parent, effects) for each of the combatant's features and,
    under it, the features granted as its extensions; effects is what its
    combat_effects() returns."""
    sheet = combatant["_stat_block"]

    def walk(feature, parent):
        yield feature, parent, feature.combat_effects(sheet)
        for extension in sheet.extensions_of(feature):
            yield from walk(extension, feature)

    for feature in combatant.get("_feature_objects") or []:
        yield from walk(feature, None)


def feature_state(feature, parent, effects) -> str:
    """What the picker makes of a feature (picker/feature_rows.feature_options):
    its described rows, none, or a row read from its text. An undescribed
    passive feature or extension has no row at all; an extension that is a
    way to use its parent (Radiance of the Dawn) wants combat effects, one
    that only changes it (a rider) wants combat_adjustments or nothing."""
    if effects is None:
        if parent is not None:
            return EXTENSION
        return PASSIVE if feature.passive else FROM_TEXT
    return DESCRIBED if effects else NOTHING


def where_defined(feature) -> str:
    """The feature's class, as path:line from the repo root."""
    cls = type(feature)
    try:
        path = Path(inspect.getsourcefile(cls) or "")
        line = inspect.getsourcelines(cls)[1]
    except (OSError, TypeError):
        return cls.__module__
    try:
        path = path.resolve().relative_to(ROOT)
    except ValueError:
        pass
    return f"{path.as_posix()}:{line}"


def feature_problems() -> list[str]:
    """Every party feature whose combat effects don't build, whose use
    casts a spell there isn't, or whose trigger comes `after` no other row
    of the feature."""
    problems = []
    spells = {spell.name for spell in SpellFactory.all_spells()}
    seen: set[type] = set()
    for campaign in campaign_names():
        for combatant in campaign_party(campaign):
            sheet = combatant["_stat_block"]
            try:
                rows = list(walk_features(combatant))
            except Exception as error:  # a feature whose effects don't build
                problems.append(f"{combatant['name']}'s features: {error!r}")
                continue
            for feature, parent, effects in rows:
                if type(feature) in seen:
                    continue
                seen.add(type(feature))
                problems += [
                    f"{where_defined(feature)}: {problem}"
                    for problem in trigger_problems(feature.name, list(effects or ()))
                ]
                for index, effect in enumerate(effects or ()):
                    if effect.spell and effect.spell not in spells:
                        problems.append(
                            f"{where_defined(feature)}: {feature.name!r}[{index}]:"
                            f" casts {effect.spell!r}, which isn't a spell"
                        )
                problems += [
                    f"{where_defined(feature)}: {feature.name!r}: {problem}"
                    for problem in adjustment_problems(feature, parent, sheet)
                ]
    return problems


def adjustment_problems(feature, parent, sheet) -> list[str]:
    """What's wrong with a feature's combat_adjustments: it fails, returns
    something else than Adjustments, or applies to its parent only while it
    isn't granted as an extension (so it changes nothing)."""
    try:
        adjustments = feature.combat_adjustments(sheet)
    except Exception as error:
        return [f"combat_adjustments fails: {error!r}"]
    if not isinstance(adjustments, tuple) or not all(
        isinstance(a, Adjustment) for a in adjustments
    ):
        return [f"combat_adjustments returns {adjustments!r}, not Adjustments"]
    return [
        "an adjustment applies to its parent, but it isn't granted as an"
        " extension (extends=): it changes nothing"
        for a in adjustments
        if a.applies.parent
        and parent is None
        and not a.applies.features
        and a.applies.spells is None
    ]


def cmd_features(args) -> int:
    shown = {FROM_TEXT, EXTENSION}
    if args.all:
        shown |= {DESCRIBED, NOTHING, PASSIVE}
    left = 0
    for combatant in campaign_party(args.campaign):
        if args.member and args.member.lower() not in combatant["name"].lower():
            continue
        rows = []
        for feature, parent, effects in walk_features(combatant):
            state = feature_state(feature, parent, effects)
            if state not in shown:
                continue
            left += state in (FROM_TEXT, EXTENSION)
            name = feature.name
            if parent is not None:
                name = f"  {name} (of {parent.name})"
            if state == DESCRIBED and effects:
                state = f"{state}: {len(effects)} row(s)"
            rows.append(f"  {name:44} {state:24} {where_defined(feature)}")
        print(f"{combatant['name']}:")
        print("\n".join(rows) if rows else "  (nothing left)")
    print(
        f"{left} feature(s) read from their text, or extensions without combat"
        " effects. An extension that only changes its parent (a rider) needs"
        " none: give it combat_adjustments, or leave it."
    )
    return 0


def trigger_facts(blocks) -> list[tuple[str, str]]:
    """The ("Trigger", ...) facts of a feature's improved description, an
    option's under its name ("Hill's Tumble: Trigger")."""
    found = []
    for block in blocks or ():
        if isinstance(block, Facts):
            found += [
                (key, value)
                for key, value in block.rows
                if key.lower().startswith("trigger")
            ]
        elif isinstance(block, Option):
            found += [
                (f"{block.name}: {key}", value)
                for key, value in trigger_facts(block.blocks)
            ]
    return found


# What a feature with a Trigger fact makes of it, for `triggers`.
TRIGGERED = "triggered"
REASONED = "left to the GM"
UNTRIGGERED = "no trigger, no reason"


def trigger_state(feature, sheet, effects) -> str | None:
    """For a feature whose rules text has a Trigger fact: whether one of
    its rows has a trigger, or it says why not (Feature.untriggered), or
    neither. None for a feature without a Trigger fact."""
    if not trigger_facts(feature.get_improved_description(sheet)):
        return None
    if any(effect.trigger is not None for effect in effects or ()):
        return TRIGGERED
    return REASONED if feature.untriggered else UNTRIGGERED


def party_trigger_rows(campaign: str):
    """(member, feature, state, facts) for each of the party's features
    with a Trigger fact, each feature class once."""
    seen: set[type] = set()
    for combatant in campaign_party(campaign):
        sheet = combatant["_stat_block"]
        for feature, _, effects in walk_features(combatant):
            if type(feature) in seen:
                continue
            seen.add(type(feature))
            state = trigger_state(feature, sheet, effects)
            if state is not None:
                facts = trigger_facts(feature.get_improved_description(sheet))
                yield combatant, feature, state, facts


def cmd_triggers(args) -> int:
    left = 0
    for combatant, feature, state, facts in party_trigger_rows(args.campaign):
        if state != UNTRIGGERED and not args.all:
            continue
        left += state == UNTRIGGERED
        print(
            f"{combatant['name']}: {feature.name}  [{state}]"
            f"  {where_defined(feature)}"
        )
        for key, value in facts:
            print(f"    {key}: {value}")
        if state == REASONED:
            print(f"    untriggered: {feature.untriggered}")
    print(
        f"{left} feature(s) with a Trigger fact and neither a triggered row nor"
        " a reason (Feature.untriggered)."
    )
    return 1 if left else 0


def campaign_coverage(campaign: str) -> str:
    """One line: how much of the campaign's party is described."""
    party = campaign_party(campaign)
    spells = {
        s.name: s for combatant in party for s in combatant["_spell_objects"].values()
    }
    described_spells = sum(s.combat_effects() is not None for s in spells.values())
    counts: dict[str, int] = defaultdict(int)
    triggered_rows = 0
    for combatant in party:
        for feature, parent, effects in walk_features(combatant):
            counts[feature_state(feature, parent, effects)] += 1
            triggered_rows += sum(e.trigger is not None for e in effects or ())
    triggers: dict[str, int] = defaultdict(int)
    for _, _, state, _ in party_trigger_rows(campaign):
        triggers[state] += 1
    return (
        f"{campaign}: spells {described_spells}/{len(spells)} described;"
        f" features {counts[DESCRIBED]} described, {counts[NOTHING]} nothing to"
        f" apply, {counts[FROM_TEXT]} read from text,"
        f" {counts[EXTENSION]} extensions without effects"
        f" ({counts[PASSIVE]} passive); triggers: {triggered_rows} feature"
        f" row(s) with one, Trigger facts {triggers[TRIGGERED]} triggered,"
        f" {triggers[REASONED]} left to the GM, {triggers[UNTRIGGERED]} to do"
    )


def cmd_coverage(_args) -> int:
    for campaign in campaign_names():
        print(campaign_coverage(campaign))
    return 0


# ---------------------------------------------------------------------------
# Notes (principle 7: a repeated note is a missing field)

_NUMBERS = re.compile(r"\d+d\d+|\d+")
_WORD = re.compile(r"[a-z#']+")


def note_key(note: str, words: int) -> str:
    """A note's first `words` words, lowercased, numbers and dice as #: notes
    that start alike usually say the same kind of thing."""
    return " ".join(_WORD.findall(_NUMBERS.sub("#", note.lower()))[:words])


def every_note() -> list[tuple[str, str]]:
    """(where, note) for every note of every spell class and of every party
    member's features (each feature class once)."""
    found = []
    for name, spell_class in sorted(_spell_classes().items()):
        for effect in spell_class().combat_effects() or ():
            found += [(f"spell {name}", note) for note in effect.notes]
    seen: set[type] = set()
    for campaign in campaign_names():
        for combatant in campaign_party(campaign):
            for feature, _, effects in walk_features(combatant):
                if type(feature) in seen:
                    continue
                seen.add(type(feature))
                for effect in effects or ():
                    found += [(f"feature {feature.name}", n) for n in effect.notes]
    return found


def cmd_notes(args) -> int:
    groups: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for where, note in every_note():
        groups[note_key(note, args.words)].append((where, note))
    repeated = sorted(
        (g for g in groups.values() if len({w for w, _ in g}) >= args.min),
        key=lambda g: -len(g),
    )
    for group in repeated:
        print(f'{len(group)} x "{note_key(group[0][1], args.words)} ..."')
        for where, note in group:
            print(f"    {where}: {note}")
    print(
        f"{len(repeated)} kind(s) of note written for {args.min} or more spells"
        " or features: each may be a field the model is missing"
        " (Notes/combat-effects-plan/design.md, principle 7)."
    )
    return 0


# ---------------------------------------------------------------------------
# Stat notes (plan step 7.6: a stat a badge changes is a modifier, not a note)

# What a note says it changes, and the modifiers that count that stat.
STAT_WORDS = {
    "AC": (
        re.compile(r"\bAC\b|Armor Class"),
        ("ArmorClass", "ArmorClassBase", "ArmorClassMinimum"),
    ),
    "defenses": (
        re.compile(r"\b(?:Resistan|Immun|Vulnerab)", re.IGNORECASE),
        ("Resistance", "DamageImmunity", "Vulnerability", "ConditionImmunity"),
    ),
    "Speed": (re.compile(r"\bspeed\b", re.IGNORECASE), ("Speed",)),
    "HP max": (
        re.compile(r"Hit Point maximum|maximum Hit Points", re.IGNORECASE),
        ("HitPointMaximum",),
    ),
    "size": (re.compile(r"\bsize\b", re.IGNORECASE), ("Size",)),
}


def effect_texts(effect: CombatEffect) -> list[str]:
    """A row's notes and the `Note` modifiers on its badges."""
    texts = list(effect.notes)
    for condition in effect.conditions:
        texts += [m.text for m in condition.modifiers if type(m).__name__ == "Note"]
    return texts


def badge_modifiers(effect: CombatEffect) -> set[str]:
    """The kinds of modifier the row's badges carry."""
    return {
        type(m).__name__ for condition in effect.conditions for m in condition.modifiers
    }


def stat_rows(campaign: str | None):
    """(where, row name, stat, counted, text) for every note naming a stat:
    every spell class's, or the campaign's spells, and the party features'
    (each feature class once). `counted` says whether a badge of the row
    already has a modifier for that stat."""
    sources: list[tuple[str, list[CombatEffect]]] = []
    spell_names = campaign_spells(campaign) if campaign else None
    for name, spell_class in sorted(_spell_classes().items()):
        if spell_names is None or name in spell_names:
            sources.append((f"spell {name}", spell_class().combat_effects() or []))
    seen: set[type] = set()
    for camp in [campaign] if campaign else campaign_names():
        for combatant in campaign_party(camp):
            for feature, _, effects in walk_features(combatant):
                if type(feature) not in seen:
                    seen.add(type(feature))
                    sources.append((f"feature {feature.name}", list(effects or ())))
    for where, effects in sources:
        for index, effect in enumerate(effects):
            have = badge_modifiers(effect)
            for text in effect_texts(effect):
                for stat, (pattern, kinds) in STAT_WORDS.items():
                    if pattern.search(text):
                        counted = bool(have & set(kinds))
                        row = effect.name or f"row {index}"
                        yield where, row, stat, counted, text


def cmd_stats(args) -> int:
    rows = list(stat_rows(args.campaign))
    for where, row, stat, counted, text in rows:
        mark = "counted" if counted else "NOTE ONLY"
        print(f"{mark:9} {stat:8} {where} / {row}: {text}")
    left = sum(not counted for *_, counted, _ in rows)
    print(
        f"{len(rows)} note(s) naming a stat, {left} with no modifier for it."
        " Each either becomes a modifier on the row's badge, or says why the"
        " simulator can't count it (a gate it can't see, a stat it doesn't"
        " use, the owner's own trait on the sheet). A 'counted' note should"
        " add what the modifier can't say, not repeat it."
    )
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    for name in ("todo", "draft", "compare"):
        command = commands.add_parser(name)
        command.add_argument("--level", type=int)
        command.add_argument("--class", dest="cls")
        command.add_argument("--campaign")
        command.add_argument("--name", action="append", help="repeatable")
        if name == "draft":
            command.add_argument("--out", help="write the drafts here (scratch dir)")
        if name == "compare":
            command.add_argument("--all", action="store_true")
    features = commands.add_parser("features")
    features.add_argument("--campaign", required=True)
    features.add_argument("--member", help="part of a party member's name")
    features.add_argument("--all", action="store_true", help="every feature")
    commands.add_parser("coverage")
    triggers = commands.add_parser("triggers")
    triggers.add_argument("--campaign", required=True, choices=campaign_names())
    triggers.add_argument(
        "--all", action="store_true", help="also those triggered or left to the GM"
    )
    notes = commands.add_parser("notes")
    notes.add_argument("--min", type=int, default=3, help="sources a note needs")
    notes.add_argument("--words", type=int, default=4, help="words that group notes")
    stats = commands.add_parser("stats")
    stats.add_argument("--campaign", help="only this party's spells and features")
    add = commands.add_parser("add")
    add.add_argument("file", help="a reviewed draft: a .py file defining EFFECTS")
    add.add_argument("--force", action="store_true")
    args = parser.parse_args()
    handler = {
        "check": cmd_check,
        "todo": cmd_todo,
        "draft": cmd_draft,
        "add": cmd_add,
        "compare": cmd_compare,
        "features": cmd_features,
        "coverage": cmd_coverage,
        "triggers": cmd_triggers,
        "notes": cmd_notes,
        "stats": cmd_stats,
    }[args.command]
    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
