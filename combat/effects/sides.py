"""Which side of a fight a combatant is on: the party's, or the other.
Qt-free."""

# Marks a party ally in an encounter log's combatants.
PARTY_ALLY_KEY = "party_ally"
# Marks an encounter's own ally (EncounterSpec.allies, such as Greypaw in a
# goblin fight) in its log's combatants: on the party's side for that fight,
# but not tracked from fight to fight as a party ally is.
ENCOUNTER_ALLY_KEY = "encounter_ally"
SUMMON_OF_KEY = "summon_of"


def is_party_ally(char: dict) -> bool:
    return bool(char.get(PARTY_ALLY_KEY))


def is_encounter_ally(char: dict) -> bool:
    return bool(char.get(ENCOUNTER_ALLY_KEY))


def owner_name(char: dict) -> str | None:
    """The character name of the player whose summon `char` is, if any."""
    return char.get(SUMMON_OF_KEY)


def on_party_side(char: dict) -> bool:
    """Whether char fights on the party's side: a player, a party ally, an
    ally of this encounter, or a player's summon."""
    return bool(
        char.get("_is_player")
        or is_party_ally(char)
        or is_encounter_ally(char)
        or owner_name(char) is not None
    )
