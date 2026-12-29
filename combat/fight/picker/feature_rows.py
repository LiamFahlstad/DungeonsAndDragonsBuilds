"""The picker's rows for a character's features: one per use a feature's
combat effects describe (and its extensions'), or for one not described,
what its text says; with the uses left of what each spends."""

from combat.lasting_effects.firings import Uses
from engine.features.combat_adjustments import EffectSource, adjusted
from combat_effects.combat_effect import CombatEffect, EffectRoll
from engine.character.character import Character
from engine.features.feature import Feature
from engine.items.item import Item
from sheets.creature_stat_blocks import feature_description

from ..saves import EffectOption, known_save_dc, known_spell_attack_bonus, OptionKind
from .costs import casting_time_cost, feature_action_cost
from .described import described_option
from .effect_text import read_effect_text
from .row_line import RollNumbers, roll_summary, unknown_number_notes
from .spell_rows import spell_named
from .weapon_rows import fitting_weapons, with_weapon_rows


def _casting_modifier(char: dict) -> int | None:
    """The modifier of char's spellcasting ability, if that's known."""
    sheet = char.get("_stat_block")
    if sheet is None or sheet.spell_casting_ability is None:
        return None
    return sheet.get_ability_modifier(sheet.spell_casting_ability)


def feature_uses(char: dict, feature: Feature, sheet: Character | None) -> Uses | None:
    """The uses left and at most of a limited feature, counted as
    badge_text.py's feature_uses_text counts them."""
    if feature.uses is None:
        return None
    most = feature.number_of_uses(sheet) if sheet is not None else feature.uses.max_uses
    return counted_uses(char, feature.name, most)


def counted_uses(char: dict, name: str, most: int) -> Uses:
    """The uses left of `most` that char counts as `name` (a feature, or a
    row that counts its own), from its char["feature_uses_used"]."""
    used = char.get("feature_uses_used", {}).get(name, 0)
    return Uses(max(most - used, 0), most)


def item_uses(char: dict, name: str) -> Uses | None:
    """How many of the consumable `name` char has left, of those its sheet
    says it carries, less those used up in this fight (its "items_used");
    None when it carries none."""
    sheet = char.get("_stat_block")
    if sheet is None:
        return None
    carried = sum(quantity for item, quantity in sheet.items if item.name == name)
    if carried == 0:
        return None
    used = (char.get("items_used") or {}).get(name, 0)
    return Uses(max(carried - used, 0), carried)


def row_uses_most(char: dict, name: str) -> int | None:
    """How many times per Long Rest char can use its feature row `name` that
    counts its uses on its own (CombatEffect.uses_per_long_rest: "Misty Step
    (Fey Touched)"), or None when no row of its features does. Its uses
    spent are char["feature_uses_used"][name]; replaying since the last Long
    Rest (PlayerLog.since_long_rest) is what gives them back."""
    sheet = char.get("_stat_block")
    if sheet is None:
        return None
    for feature in sheet.iter_features_with_extensions():
        for effect in feature.combat_effects(sheet) or ():
            if effect.uses_per_long_rest and effect.name == name:
                return effect.uses_per_long_rest
    return None


def _feature_duration(feature: Feature) -> int | None:
    """How long using `feature` lasts, in seconds; None when its activation
    says no duration, or one that isn't a number of seconds."""
    seconds = feature.activation.duration_to_seconds() if feature.activation else None
    return seconds if isinstance(seconds, int) else None


def _feature_option(char: dict, feature: Feature) -> EffectOption:
    """What using a feature fills in. Most have no numbers to find, so it's
    their name and what they cost."""
    sheet = char.get("_stat_block")
    description = (
        feature_description(feature, sheet) if sheet is not None else None
    ) or ""
    text = read_effect_text(description)
    dc = feature.calculate_dc(sheet) if sheet is not None else None
    if dc is None and (text.ability is not None or "spell save DC" in description):
        dc = known_save_dc(char)
    bonus = known_spell_attack_bonus(char) if text.is_attack else None
    uses = feature_uses(char, feature, sheet)
    numbers = RollNumbers(text.is_attack, text.ability, dc, bonus)
    notes = list(text.notes) + unknown_number_notes(numbers)
    parts = roll_summary(
        numbers, text.damage, half_on_save=text.half_on_save, condition=text.condition
    )
    if uses is not None:
        parts.insert(0, f"{uses.left}/{uses.most}")
        if uses.left == 0:
            notes.append("No uses left.")
    return EffectOption(
        name=feature.name,
        kind=OptionKind.FEATURE,
        summary="  ".join(parts),
        tooltip=description,
        note=" ".join(notes),
        roll=EffectRoll.ATTACK if text.is_attack else EffectRoll.SAVE,
        ability=text.ability,
        dc=dc,
        bonus=bonus,
        half_on_save=text.half_on_save,
        repeat_save=text.repeat_save,
        rolls=text.damage,
        condition=text.condition,
        duration_seconds=_feature_duration(feature),
        until=text.until if text.condition else None,
        action_cost=feature_action_cost(feature),
        counts_uses=feature.uses is not None,
        ignores_cover=text.ignores_cover,
    )


def feature_options(char: dict, feature: Feature) -> list[EffectOption]:
    """The picker's rows for a feature: one per use its combat_effects()
    describes, or, for one it doesn't describe, what its text says. A passive
    feature it doesn't describe only changes the stat block, so it has none."""
    sheet = char.get("_stat_block")
    effects = feature.combat_effects(sheet) if sheet is not None else None
    if effects is None:
        rows = [] if feature.passive else [_feature_option(char, feature)]
    else:
        rows = [r for e in effects for r in described_feature_options(char, feature, e)]
    return rows + _extension_options(char, feature)


def _extension_options(char: dict, parent: Feature) -> list[EffectOption]:
    """The rows of the features granted as extensions of `parent`: more ways
    to use it (Radiance of the Dawn, a use of Channel Divinity). One that
    only changes the parent's own effect (Combat Inspiration) says so with
    combat_adjustments and has none. An extension not described has none
    either: they never had rows of their own."""
    sheet = char.get("_stat_block")
    if sheet is None:
        return []
    rows = []
    for extension in sheet.extensions_of(parent):
        for effect in extension.combat_effects(sheet) or []:
            rows += described_feature_options(char, extension, effect, parent)
        rows += _extension_options(char, extension)
    return rows


def described_feature_options(
    char: dict,
    feature: Feature,
    effect: CombatEffect,
    parent: Feature | None = None,
) -> list[EffectOption]:
    """What one use a feature describes fills in (and the ways the character's
    features add: variants, engine/features/combat_adjustments.py). What it leaves unset is the
    feature's own: its DC, action, duration and uses, or for an extension
    without them, its parent's (Radiance of the Dawn spends a use of Channel
    Divinity). A use that casts a spell takes that spell's effect under its
    own, and where the feature doesn't say them, the spell's casting time
    and duration; and its Concentration (Wild Companion's Magic action casts
    Find Familiar, whose casting time is an hour)."""
    sheet = char.get("_stat_block")
    description = (
        feature_description(feature, sheet) if sheet is not None else None
    ) or ""
    owner = parent if parent is not None and feature.uses is None else feature
    duration = _feature_duration(feature)
    action_cost = feature_action_cost(feature)
    dc = feature.calculate_dc(sheet) if sheet is not None else None
    if parent is not None:
        duration = duration if duration is not None else _feature_duration(parent)
        if effect.spends_use:
            # A use of the parent takes its action too (Radiance of the
            # Dawn, Channel Divinity's Magic action); a row that spends none
            # of it (Frenzy, Relentless Rage) costs only its own.
            action_cost = action_cost or feature_action_cost(parent)
        if dc is None and sheet is not None:
            dc = parent.calculate_dc(sheet)
    concentration = False
    spell = spell_named(effect.spell) if effect.spell else None
    if spell is not None:
        described = spell.combat_effects()  # its own first one, under this
        effect = effect.over(described[0]) if described else effect
        if duration is None:
            duration = spell.duration_seconds
        if action_cost is None:
            action_cost = casting_time_cost(spell)
        concentration = spell.is_concentration
    counted_as = owner.name
    if effect.uses_per_long_rest:
        # Its own count, not the feature's (Fey Touched's free castings).
        counted_as, counts_uses = effect.name, True
        uses = counted_uses(char, counted_as, effect.uses_per_long_rest)
    else:
        counts_uses = owner.uses is not None and effect.spends_use
        uses = feature_uses(char, owner, sheet) if counts_uses else None
    item_name = ""
    if isinstance(feature, Item) and feature.is_consumable:
        item_name = feature.name
        uses = item_uses(char, item_name)
    spent = effect.uses_spent if counts_uses else 1
    lead, lead_notes = [], []
    if uses is not None:
        lead.append(
            f"{uses.left}/{uses.most}" + (f", {spent} a use" if spent > 1 else "")
        )
        if uses.left < spent:
            lead_notes.append(
                "No uses left."
                if uses.left == 0
                else f"{spent} needed, {uses.left} left."
            )
    source = EffectSource(feature.name, feature=feature, spell=spell)
    weapons = fitting_weapons(char, effect.weapon) if effect.weapon else []
    options = [
        described_option(
            char,
            row.effect,
            name=feature.name,
            kind=OptionKind.FEATURE,
            tooltip=description + row.changed_by,
            default_dc=dc,
            modifier=_casting_modifier(char),
            duration_seconds=duration,
            action_cost=action_cost,
            concentration=concentration,
            lead=lead,
            lead_notes=lead_notes,
            counts_uses=counts_uses,
            uses_spent=spent,
            feature_name=counted_as,
            item_name=item_name,
            default_area=spell.combat_area if spell is not None else None,
            bonus_from_weapon=bool(weapons),
        )
        for row in adjusted(sheet, source, effect).rows
    ]
    if effect.weapon is None:
        return options
    # An attack with one of its owner's weapons (Horde Breaker, Retaliation):
    # a row per weapon that fits, as a spell's (weapon_rows.py).
    return [
        row
        for option in options
        for row in with_weapon_rows(option, effect.weapon, weapons, char, None)
    ]
