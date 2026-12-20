"""How far a picked row reaches: its attack roll's range, and the range of
the spell it casts, for the battle map's checks."""

from combat.arena.ranges import (
    AttackRange,
    spell_attack_range,
    stated_range,
    weapon_range,
)
from engine.spells.spell_enums import RangeType
from engine.spells.spell import Spell

from ..monster_actions import monster_action_range
from combat_effects.combat_effect import EffectRoll
from ..saves import EffectOption, OptionKind
from .spell_rows import spell_named

# Touch, as a distance: a target next to the caster.
TOUCH_FT = 5


def spell_range_ft(spell: Spell) -> int | None:
    """How far `spell` reaches, from its Range: its feet ("150 feet", "1
    mile" in feet), 5 for Touch; None for Self, Sight, Unlimited and
    Special, which a point can't be checked against."""
    spec = spell.range_spec
    if spec.kind is RangeType.TOUCH:
        return TOUCH_FT
    return spec.feet


def _pick_spell(option: EffectOption) -> Spell | None:
    """The spell a pick casts (its own row, or a feature's or a monster's
    use of one), or None."""
    name = option.spell_name or (option.name if option.kind == OptionKind.SPELL else "")
    return spell_named(name) if name else None


def pick_attack_range(
    option: EffectOption | None, char: dict | None
) -> AttackRange | None:
    """How far a pick's attack roll reaches (combat/arena/ranges.py): a
    spell's attack by its range, a row's by its effect's reach and range, a
    monster's by its attack's fields (a structured attack's own), an attack
    with char's weapon (a spell's too: True Strike) by the weapon; None for
    a pick that isn't an attack roll, or one whose reach can't be told."""
    if option is None or option.roll != EffectRoll.ATTACK:
        return None
    weapons = (char or {}).get("_weapons_objects") or []
    for weapon in weapons if option.weapon else []:
        if weapon.name == option.weapon:
            return weapon_range(weapon)
    spell = _pick_spell(option)
    if spell is not None:
        text = f"{option.tooltip} {spell.description}"
        return spell_attack_range(spell_range_ft(spell), text, spell.name)
    if option.distances is not None:
        return stated_range(option.distances, option.name)
    if option.monster_action is not None:
        return monster_action_range(option.monster_action, option.name)
    return None


def pick_spell_range_ft(option: EffectOption | None) -> int | None:
    """How far the spell a pick casts reaches ("60 feet", Touch as 5), for a
    target it's aimed at; None for no spell, or one of Self or Sight."""
    spell = _pick_spell(option) if option is not None else None
    return spell_range_ft(spell) if spell is not None else None
