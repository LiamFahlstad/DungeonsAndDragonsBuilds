"""The picker's rows for casting a spell: one per way to cast it its
combat effects describe, or for a spell not described, what its text says;
with the caster's spell save DC, attack bonus and modifier, and the
cheapest slot left."""

from functools import lru_cache

from character_content.spells.spell_factory import SpellFactory
from rules.dice import Dice
from engine.features.combat_adjustments import EffectSource, adjusted
from combat_effects.combat_effect import CombatEffect, EffectRoll
from engine.spells.spell import Spell

from ..monster_actions import DamageRoll
from ..saves import (
    EffectOption,
    known_save_dc,
    known_spell_attack_bonus,
    upcast_rolls,
    AmountKind,
    OptionKind,
)
from .costs import casting_time_cost, has_slots, spell_slot_choices
from .described import character_level, described_option, with_modifier
from .effect_text import (
    ANY_UPCAST,
    HitPointGain,
    read_effect_text,
    upcast_dice,
    with_cantrip_level,
)
from .row_line import RollNumbers, roll_summary, unknown_number_notes
from .weapon_rows import fitting_weapons, with_weapon_rows


def _gain_note(gain: HitPointGain, level: int, modifier: int | None) -> str:
    """The Hit Points a spell that also deals damage gives, which the form's
    one amount box can't hold beside the damage."""
    dice = gain.dice
    if gain.add_modifier and modifier is not None:
        dice = with_modifier(DamageRoll(dice, None), modifier).dice
    what = "Temporary Hit Points" if gain.temporary else "Hit Points"
    amount = f"{dice} {what}"
    if gain.add_modifier and modifier is None:
        amount += " plus the spellcasting ability modifier"
    more = ""
    if gain.upcast is not None:
        more = f" ({gain.upcast} more per slot level above {level})"
    verb = "gives" if gain.temporary else "heals"
    return f"It also {verb} {amount}{more}: apply that by hand."


def _spell_save_dc(spell: Spell, char: dict) -> int | None:
    """char's save DC for `spell`, with the ability it casts it with if its
    sheet says; else char's known spell save DC (None if not known)."""
    sheet = char.get("_stat_block")
    if sheet is not None and spell.spell_casting_ability is not None:
        return sheet.calculate_difficulty_class_for_ability(spell.spell_casting_ability)
    return known_save_dc(char)


def _spell_attack_bonus(spell: Spell, char: dict) -> int | None:
    """char's attack bonus for `spell`, with the ability it casts it with if
    its sheet says; else char's known spell attack bonus (None if not
    known)."""
    sheet = char.get("_stat_block")
    if sheet is not None and spell.spell_casting_ability is not None:
        return sheet.calculate_attack_bonus_for_ability(spell.spell_casting_ability)
    return known_spell_attack_bonus(char)


def _spell_modifier(spell: Spell, char: dict) -> int | None:
    """The modifier of the ability char casts `spell` with, if that's known."""
    sheet = char.get("_stat_block")
    if sheet is None:
        return None
    ability = spell.spell_casting_ability or sheet.spell_casting_ability
    return None if ability is None else sheet.get_ability_modifier(ability)


def is_applicable(spell: Spell) -> bool:
    """Whether the spell has anything for the Custom Effect form to apply.
    Only a described spell says it hasn't (Alarm's []); unchecked spells are
    offered."""
    return spell.combat_effects() != []


def spell_options(
    spell: Spell, char: dict | None, cast_at: int | None = None
) -> list[EffectOption]:
    """The picker's rows for casting `spell`, for char (or nobody yet): one
    per way to cast it its combat effects describe (Command's five), one
    that only spends the cast for a spell with nothing to apply (Alarm), or
    for a spell not described, what its text says. A monster's cantrip stays
    at its own level: it has no character level. `cast_at` is the level a
    stat block casts it at, which spends no slot: its amounts are at that
    level."""
    who = char if char is not None else {}
    effects = spell.combat_effects()
    if effects is None:
        return [_text_spell_option(spell, who, cast_at)]
    # Nothing to apply (Alarm): casting it still spends the slot and the
    # action, and holds Concentration.
    return [
        option
        for effect in effects or [CombatEffect()]
        for option in _described_spell_options(spell, who, effect, cast_at)
    ]


def spell_option(spell: Spell, char: dict | None) -> EffectOption:
    """The first of spell_options: what casting `spell` fills in."""
    return spell_options(spell, char)[0]


def _described_spell_options(
    spell: Spell, who: dict, effect: CombatEffect, cast_at: int | None
) -> list[EffectOption]:
    """What one way to cast a spell its combat effects describe fills in (and
    the ways the caster's features add: variants), with the caster's DC,
    attack bonus and modifier, the spell's casting time, duration and
    Concentration, and the cheapest slot left. A way that's part of a cast
    already counted (spends_use=False: Ice Knife's explosion) spends nothing.
    One whose attack is made with a weapon is a row per weapon that fits
    (weapon_rows.py: True Strike)."""
    casts = effect.spends_use
    source = EffectSource(spell.name, spell=spell, with_slot=casts and spell.level > 0)
    dc = _spell_save_dc(spell, who) if effect.roll == EffectRoll.SAVE else None
    bonus = (
        _spell_attack_bonus(spell, who) if effect.roll == EffectRoll.ATTACK else None
    )
    pays = casts and cast_at is None
    slot = spell_slot_choices(who, spell.level)[0].level if pays else None
    no_slot = []
    if pays and spell.level and has_slots(who) and slot is None:
        no_slot.append(f"No slot of level {spell.level} or higher left.")
    modifier = _spell_modifier(spell, who)
    weapons = fitting_weapons(who, effect.weapon) if effect.weapon else []
    options = [
        described_option(
            who,
            row.effect,
            name=spell.name,
            kind=OptionKind.SPELL,
            tooltip=spell.description + row.changed_by,
            default_dc=dc,
            default_bonus=bonus,
            modifier=modifier,
            level=spell.level,
            duration_seconds=spell.duration_seconds,
            action_cost=casting_time_cost(spell) if casts else None,
            concentration=spell.is_concentration and casts,
            spell_name=spell.name,
            lead_notes=no_slot,
            slot_level=slot,
            spell_level=spell.level,
            counts_uses=casts,
            default_area=spell.combat_area,
            cast_at=cast_at,
            bonus_from_weapon=bool(weapons),
        )
        for row in adjusted(who.get("_stat_block"), source, effect).rows
    ]
    if effect.weapon is None:
        return options
    return [
        row
        for option in options
        for row in with_weapon_rows(option, effect.weapon, weapons, who, modifier)
    ]


def _text_spell_option(spell: Spell, who: dict, cast_at: int | None) -> EffectOption:
    """What casting a spell without combat effects fills in, read from its
    text: the GM checks it."""
    text = read_effect_text(spell.description)
    dc = _spell_save_dc(spell, who) if text.ability is not None else None
    bonus = _spell_attack_bonus(spell, who) if text.is_attack else None
    gain = text.gain
    gains_modifier = gain is not None and gain.add_modifier
    modifier = (
        _spell_modifier(spell, who) if text.adds_modifier or gains_modifier else 0
    )
    upcast: tuple[Dice | None, ...] = ()
    rolls = text.damage
    if spell.level == 0:
        rolls = with_cantrip_level(rolls, text.upgrades, character_level(who))
    rolls = tuple(with_modifier(roll, modifier or 0) for roll in rolls)
    if spell.level > 0 and rolls:
        upcast = upcast_dice(rolls, text.upgrades)
    slot = spell_slot_choices(who, spell.level)[0].level if cast_at is None else None
    numbers = RollNumbers(text.is_attack, text.ability, dc, bonus)
    notes = list(text.notes) + unknown_number_notes(numbers)
    if text.adds_modifier and modifier is None:
        notes.append("Add the spellcasting ability modifier to the damage.")
    amount_kind = AmountKind.DAMAGE
    if gain is not None and rolls:
        # One amount box: the damage goes in it, the Hit Points by hand.
        notes.append(_gain_note(gain, spell.level, modifier))
    elif gain is not None:
        amount_kind = AmountKind.TEMP_HP if gain.temporary else AmountKind.HEALING
        roll = DamageRoll(gain.dice, None)
        rolls = (with_modifier(roll, modifier or 0) if gain.add_modifier else roll,)
        upcast = (gain.upcast,) if spell.level > 0 and gain.upcast is not None else ()
        if gain.add_modifier and modifier is None:
            notes.append(
                f"Add the spellcasting ability modifier to the {amount_kind.lower()}."
            )
        if gain.is_the_casters:
            notes.append("They're the caster's: pick the caster as the target.")
    elif rolls and not upcast and any(map(ANY_UPCAST.search, text.upgrades)):
        notes.append("Upcasting won't change the damage: work it out if you do.")
    if cast_at is None and spell.level and has_slots(who) and slot is None:
        notes.append(f"No slot of level {spell.level} or higher left.")
    if cast_at is not None:
        rolls = upcast_rolls(rolls, upcast, max(cast_at - spell.level, 0))
        upcast = ()
    # Like Cast Spell's badge, when there's nothing else to show it happened:
    # not for damage (typed in by hand, it would leave the badge behind), nor
    # healing, nor a spell that's over as soon as it's cast. A described
    # spell says whether it has a badge instead.
    badge = not (
        rolls or text.states_damage or text.heals or spell.duration_seconds == 0
    )
    condition = text.condition or (spell.name if badge else "")
    return EffectOption(
        name=spell.name,
        kind=OptionKind.SPELL,
        summary="  ".join(
            roll_summary(numbers, rolls, amount_kind, text.half_on_save, text.condition)
        ),
        tooltip=spell.description,
        note=" ".join(notes),
        roll=EffectRoll.ATTACK if text.is_attack else EffectRoll.SAVE,
        ability=text.ability,
        dc=dc,
        bonus=bonus,
        half_on_save=text.half_on_save,
        repeat_save=text.repeat_save,
        rolls=rolls,
        condition=condition,
        duration_seconds=spell.duration_seconds,
        until=text.until if text.condition else None,
        slot_level=slot,
        action_cost=casting_time_cost(spell),
        concentration=spell.is_concentration,
        upcast=upcast,
        amount_kind=amount_kind,
        spell_level=spell.level,
        spell_name=spell.name,
        counts_uses=True,
        area=spell.combat_area,
        ignores_cover=text.ignores_cover,
    )


def spell_named(name: str) -> Spell | None:
    """The spell of that name, in any case; None for no such spell."""
    return _spells_by_name().get(name.lower())


@lru_cache(maxsize=1)
def _spells_by_name() -> dict[str, Spell]:
    """Every spell, keyed by its name in lower case; read once."""
    return {spell.name.lower(): spell for spell in SpellFactory.all_spells()}
