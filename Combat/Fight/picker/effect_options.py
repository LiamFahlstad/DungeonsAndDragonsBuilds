"""What the Custom Effect dialog's picker offers: everything a combatant
can use (stat-block actions, weapons, spells, features, the standard
actions), each as an EffectOption saying what it fills in on the form, in
the picker's categories. Also the row an Opportunity Attack or a kept area
starts with picked. Nothing here is rolled or spent, and nothing imports Qt,
so it can be tested on plain dicts.

Spells, features and monster abilities that say what they do in a fight
(their combat_effects, Model/Content/CombatEffect.py) fill the form from
that, through described.py. The rest have their rules text read
(effect_text.py)."""

from collections.abc import Iterable
from dataclasses import replace

from CharacterContent.Spells.SpellFactory import SpellFactory
from Model.Content.CombatModifiers import AttackKind
from Model.Content.StandardActions import standard_action_effects, standard_action_rules

from ..monster_actions import MonsterAction, monster_actions, parse_action
from ..saves import ATTACK_ROLL, EffectOption, STANDARD_ACTION
from .described import described_option
from .feature_rows import feature_options
from .monster_rows import NAME_ALONE, monster_action_options
from .spell_rows import is_applicable, spell_options
from .weapon_rows import weapon_options, wielded_weapons

# EffectOption, what this module makes, is in saves.py beside CustomEffect,
# which holds the one picked.

ATTACKS = "Attacks"


FEATURES = "Features"


TRAITS = "Traits"  # a monster's, only those with combat effects written on them


STANDARD_ACTIONS = "Standard Actions"  # Dodge, Dash, Help, ...: everyone's


ALL_SPELLS = "All spells"


# The long category, which starts folded away. Features start open: passive
# ones aren't listed, nor those with nothing to apply (Feature.combat_effects).
COLLAPSED_CATEGORIES = (ALL_SPELLS,)


def effect_options(
    char: dict | None, all_spells: Iterable | None = None
) -> list[tuple[str, list[EffectOption]]]:
    """Everything char can use, as (category, options), in the order the
    picker shows them, empty categories left out. `all_spells` is every spell
    in the game, sorted, if the caller has them already."""
    who = char if char is not None else {}
    sheet = who.get("_stat_block")
    if all_spells is None:
        all_spells = sorted(SpellFactory.all_spells(), key=lambda s: (s.level, s.name))
    own_spells = sorted(
        (who.get("_spell_objects") or {}).values(), key=lambda s: (s.level, s.name)
    )
    own_names = {spell.name for spell in own_spells}
    sections = monster_actions(who)
    # A trait is listed only when combat effects say what to apply: most just
    # are (Pack Tactics), but one like Divine Smite is used.
    described_traits = [
        parse_action(trait) for trait in who.get("traits") or [] if trait.combat_effects
    ]
    if described_traits:
        sections.append((TRAITS, described_traits))
    # The first of a name wins: a legendary action named after the attack it
    # makes ("Molten Strike (Costs 3 Actions)") mustn't stand in for that
    # attack, or it finds itself and has nothing to roll (DI-081).
    by_name: dict[str, MonsterAction] = {}
    for _, actions in sections:
        for action in actions:
            by_name.setdefault(NAME_ALONE.sub("", action.name).lower(), action)
    categories = [
        (
            title,
            [
                o
                for action in actions
                for o in monster_action_options(who, action, by_name)
            ],
        )
        for title, actions in sections
    ]
    weapons = wielded_weapons(who)
    features = [*(who.get("_feature_objects") or ()), *(who.get("_item_objects") or ())]
    categories += [
        (
            ATTACKS,
            [o for weapon in weapons for o in weapon_options(who, weapon, sheet)],
        ),
        (
            f"{who.get('name')}'s Spells",
            [o for s in own_spells for o in spell_options(s, who)],
        ),
        (FEATURES, [o for feature in features for o in feature_options(who, feature)]),
        (STANDARD_ACTIONS, standard_action_options(who)),
        # A caster's own spell is listed even with nothing to apply: picking
        # it still spends the slot and the action, and holds Concentration.
        (
            ALL_SPELLS,
            [
                o
                for s in all_spells
                if s.name not in own_names and is_applicable(s)
                for o in spell_options(s, who)
            ],
        ),
    ]
    return [(title, options) for title, options in categories if options]


def standard_action_options(char: dict) -> list[EffectOption]:
    """The actions every creature can take (Model/Content/StandardActions.py),
    each spending an Action: Dash, Disengage, Dodge, Help, Hide, ... One
    that puts nothing on anyone (Search) needs no target and says only its
    own notes."""
    options = []
    for effect in standard_action_effects():
        option = described_option(
            char,
            effect,
            name=effect.name,
            kind=STANDARD_ACTION,
            tooltip=standard_action_rules(effect.name),
        )
        if not effect.conditions:
            option = replace(option, note=" ".join(effect.notes))
        options.append(option)
    return options


def opportunity_attack_row(char: dict) -> str:
    """The picker row an Opportunity Attack by char starts with picked: "one
    melee attack with a weapon or an Unarmed Strike" (Rules Glossary,
    Opportunity Attacks). A player's first melee weapon, else its Unarmed
    Strike; a monster's first melee attack among its Actions (one that can be
    melee or ranged if it has none). "" when it has none: the GM picks."""
    for weapon in wielded_weapons(char):
        if weapon.traits.is_melee and not weapon.is_unarmed_strike:
            return weapon.name
    for weapon in wielded_weapons(char):
        if weapon.is_unarmed_strike:
            return weapon.name
    actions = dict(monster_actions(char)).get("Actions", [])
    by_name = {NAME_ALONE.sub("", a.name).lower(): a for a in actions}
    attacks = [a for a in actions if a.to_hit is not None]
    for action in sorted(attacks, key=lambda a: a.attack_kind is None):
        if action.attack_kind is AttackKind.RANGED:
            continue
        for option in monster_action_options(char, action, by_name):
            if option.roll == ATTACK_ROLL:
                return option.name
    return ""


def area_effect_row(char: dict, pick: str) -> str:
    """The picker row a kept area's prompt starts with picked (arena step
    24): a row of its own pick's that spends nothing and rolls or deals
    something ("Spirit Guardians: damage", the badge's damage row), else
    the pick itself (Moonbeam's one row, its cost left out by the dialog)."""
    if not pick:
        return ""
    own = f"{pick}: "
    for _, options in effect_options(char):
        for option in options:
            if (
                option.name.startswith(own)
                and not option.counts_uses
                and (option.rolls or option.ability or option.roll == ATTACK_ROLL)
            ):
                return option.name
    return pick
