"""Which side of a fight a combatant is on: the party's, or the other.
Qt-free."""

from Combat.PartyAllies import is_encounter_ally, is_party_ally
from Combat.Summons import owner_name


def on_party_side(char: dict) -> bool:
    """Whether char fights on the party's side: a player, a party ally, an
    ally of this encounter, or a player's summon."""
    return bool(
        char.get("_is_player")
        or is_party_ally(char)
        or is_encounter_ally(char)
        or owner_name(char) is not None
    )
