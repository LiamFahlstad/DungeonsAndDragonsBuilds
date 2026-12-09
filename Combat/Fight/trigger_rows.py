"""The rows Combat/Effects/triggers.py asks about, as the picker builds them
(effect_options.triggered_rows): what one does, in a line for the pop-up,
and which of a spell's castings is asked when a feature's row casts it free.
Moved out of effect_options.py (at its line cap). Nothing here imports Qt."""

from Combat.Effects.firings import TriggerRow

from .row_notes import plus, regain_text
from .saves import FEATURE, HEALING, SPELL, TEMP_HP, EffectOption, condition_names


def free_castings_first(rows: list[TriggerRow]) -> list[TriggerRow]:
    """rows with one of a spell's castings where a feature's row casts it
    too (Magic Initiate's free Shield): while the free one has a use left,
    it's the one asked; once it's spent, the spell's own, with a slot, and
    the spent one isn't said (Q42) since the spell is still offered. The
    picker still has both."""

    def option_of(row: TriggerRow) -> EffectOption | None:
        return row.option if isinstance(row.option, EffectOption) else None

    def key(row: TriggerRow, option: EffectOption):
        return (option.spell_name or option.name, row.trigger.event)

    def uses_left(row: TriggerRow) -> int | None:
        """A free casting's uses left; None for any other row."""
        option = option_of(row)
        if option is None or option.kind != FEATURE or not option.spell_name:
            return None
        return row.uses.left if row.uses is not None else None

    spells, free_left = set(), set()
    for row in rows:
        option = option_of(row)
        if option is not None and option.kind == SPELL:
            spells.add(key(row, option))
        left = uses_left(row)
        if option is not None and left is not None and left > 0:
            free_left.add(key(row, option))
    kept = []
    for row in rows:
        option = option_of(row)
        if option is not None:
            if option.kind == SPELL and key(row, option) in free_left:
                continue
            if uses_left(row) == 0 and key(row, option) in spells:
                continue
        kept.append(row)
    return kept


def trigger_row_what(option: EffectOption) -> str:
    """What a triggered row does, for its line in the pop-up: "Prone",
    "1d10 Fire", "1d6 Cold, Frost's Chill", "8 Temporary Hit Points",
    "Drops to 1 Hit Point instead"."""
    parts = []
    if option.reroll_save is not None:
        parts.append(f"Rerolls the save{plus(option.reroll_save)}")
    if option.drops_to:
        points = "Hit Point" if option.drops_to == 1 else "Hit Points"
        parts.append(f"Drops to {option.drops_to} {points} instead")
    if option.damage:
        kind = {HEALING: " Hit Points", TEMP_HP: " Temporary Hit Points"}
        parts.append(option.damage + kind.get(option.amount_kind, ""))
    parts += condition_names(option.condition)
    parts += [regain_text(regain) for regain in option.regains]
    return ", ".join(parts)
