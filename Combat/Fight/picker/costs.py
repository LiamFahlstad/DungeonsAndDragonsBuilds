"""What a picker row costs: the spell slots and Pact Magic slots a spell
can be paid with, and the action a spell or feature takes, as the turn
column counts them."""

from Combat.Definitions import ActionCost

# The action types a feature's activation names, as the UI calls them.
FEATURE_ACTION_COSTS = {
    "action": ActionCost.ACTION,
    "bonus_action": ActionCost.BONUS_ACTION,
    "reaction": ActionCost.REACTION,
}


# The action economy the UI counts.
ACTION_COSTS = tuple(ActionCost)


class PactSlot(int):
    """A slot level paid with a Pact Magic slot (char["pact_slots"]) instead
    of a spell slot: a Warlock's own pool, which a Short Rest restores. As an
    int it is the slot's level, so upcasting reads it like any other slot."""

    def __repr__(self) -> str:
        return f"PactSlot({int(self)})"


def has_slots(char: dict) -> bool:
    """Whether char's spell slots or Pact Magic slots are tracked."""
    return bool(char.get("spell_slots") or char.get("pact_slots"))


def spell_slot_choices(char: dict, spell_level: int) -> list[tuple[str, int | None]]:
    """What char can pay for a spell of spell_level with, as (label, slot
    level), cheapest first: its spell slots and Pact Magic slots (a PactSlot)
    of that level or higher that have any left, a spell slot before a Pact
    Magic slot of the same level, then casting without one (a ritual, an
    item, a feature). A cantrip needs no slot, and neither does a caster
    whose slots aren't tracked."""
    if spell_level == 0:
        return [("Cantrip: no slot", None)]
    if not has_slots(char):
        return [("No slots tracked", None)]
    paid: list[tuple[str, int | None]] = [
        (f"Level {level} slot ({count} left)", level)
        for level, count in (char.get("spell_slots") or {}).items()
        if level >= spell_level and count > 0
    ]
    paid += [
        (f"Level {level} Pact Magic slot ({count} left)", PactSlot(level))
        for level, count in (char.get("pact_slots") or {}).items()
        if level >= spell_level and count > 0
    ]
    paid.sort(key=lambda choice: (choice[1], isinstance(choice[1], PactSlot)))
    return paid + [("No slot (ritual, item or feature)", None)]


def casting_time_cost(spell) -> str | None:
    """The action a spell takes, if it's one the UI counts."""
    try:
        cost = spell.casting_time_type.value
    except ValueError:
        return None  # a casting time the spell's data doesn't say plainly
    return cost if cost in ACTION_COSTS else None


def feature_action_cost(feature) -> str | None:
    """The action a feature takes, if it's one the UI counts."""
    action_type = feature.activation.action_type if feature.activation else None
    return None if action_type is None else FEATURE_ACTION_COSTS.get(action_type.value)
