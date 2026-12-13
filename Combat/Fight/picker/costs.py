"""What a picker row costs: the spell slots and Pact Magic slots a spell
can be paid with, and the action a spell or feature takes, as the turn
column counts them."""

from dataclasses import dataclass

from Combat.Definitions import ActionCost
from Model.Content.ActionType import ActionType
from Model.Content.Feature import Feature
from Model.Content.SpellEnums import CastingTimeType
from Model.Content.Spell import Spell

# The action a feature's activation (or a CombatEffect's action_type) takes,
# as the fight counts it. No action at all has none.
FEATURE_ACTION_COSTS: dict[ActionType, ActionCost] = {
    ActionType.ACTION: ActionCost.ACTION,
    ActionType.BONUS_ACTION: ActionCost.BONUS_ACTION,
    ActionType.REACTION: ActionCost.REACTION,
}
# The action a spell's casting time takes, as the fight counts it. One of
# minutes or hours takes none.
CASTING_TIME_COSTS: dict[CastingTimeType, ActionCost] = {
    CastingTimeType.ACTION: ActionCost.ACTION,
    CastingTimeType.BONUS_ACTION: ActionCost.BONUS_ACTION,
    CastingTimeType.REACTION: ActionCost.REACTION,
}


class PactSlot(int):
    """A slot level paid with a Pact Magic slot (char["pact_slots"]) instead
    of a spell slot: a Warlock's own pool, which a Short Rest restores. As an
    int it is the slot's level, so upcasting reads it like any other slot."""

    def __repr__(self) -> str:
        return f"PactSlot({int(self)})"


def has_slots(char: dict) -> bool:
    """Whether char's spell slots or Pact Magic slots are tracked."""
    return bool(char.get("spell_slots") or char.get("pact_slots"))


@dataclass(frozen=True)
class SlotChoice:
    """One way to pay for a spell: its label in the dialog, and the slot
    level it spends (a PactSlot for a Pact Magic slot; None for none)."""

    label: str
    level: int | None


def spell_slot_choices(char: dict, spell_level: int) -> list[SlotChoice]:
    """What char can pay for a spell of spell_level with, cheapest first: its spell slots and Pact Magic slots (a PactSlot)
    of that level or higher that have any left, a spell slot before a Pact
    Magic slot of the same level, then casting without one (a ritual, an
    item, a feature). A cantrip needs no slot, and neither does a caster
    whose slots aren't tracked."""
    if spell_level == 0:
        return [SlotChoice("Cantrip: no slot", None)]
    if not has_slots(char):
        return [SlotChoice("No slots tracked", None)]
    paid = [
        SlotChoice(f"Level {level} slot ({count} left)", level)
        for level, count in (char.get("spell_slots") or {}).items()
        if level >= spell_level and count > 0
    ]
    paid += [
        SlotChoice(f"Level {level} Pact Magic slot ({count} left)", PactSlot(level))
        for level, count in (char.get("pact_slots") or {}).items()
        if level >= spell_level and count > 0
    ]
    paid.sort(key=lambda choice: (choice.level, isinstance(choice.level, PactSlot)))
    return paid + [SlotChoice("No slot (ritual, item or feature)", None)]


def casting_time_cost(spell: Spell) -> ActionCost | None:
    """The action a spell takes, if it's one the fight counts."""
    return CASTING_TIME_COSTS.get(spell.casting_time_type)


def feature_action_cost(feature: Feature) -> ActionCost | None:
    """The action a feature takes, if it's one the fight counts."""
    action_type = feature.activation.action_type if feature.activation else None
    if action_type is None:
        return None
    # FeatureActivation makes its text the member as it's built; its type
    # still says either.
    return FEATURE_ACTION_COSTS.get(ActionType(action_type))
