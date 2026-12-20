"""How an encounter log says where a non-player combatant comes from, so a
reopened fight builds it again (combat/fight/rebuild.py): the key it's under
and the kinds of definition. Part of the log's format, so the fight, the
encounters and the logs all read it from here."""

from enum import StrEnum

# How a non-player combatant is built again when its fight is reopened: a
# dict with its DefinitionKind ("kind") and what that kind needs (see
# combat/fight/rebuild.py), and, under "start", what it started the fight
# with when that isn't its definition's (Hit Points carried over from an
# earlier fight, or set on the initiative screen).
FROM_KEY = "from"
# FROM_KEY's part for what it started the fight with.
START_KEY = "start"


class DefinitionKind(StrEnum):
    """Where a non-player combatant's definition is: one for each way one
    joins a fight (FROM_KEY's "kind")."""

    # The encounter's own monsters and allies (its EncounterSpec), by name.
    ENCOUNTER = "encounter"
    # The party's allies (PartySpec.allies), by name.
    PARTY_ALLY = "party ally"
    # A player's summon: their sheet's feature and SummonSpec, with the
    # choice and slot level it was summoned with.
    SUMMON = "summon"
    # One the GM added by hand: its name, Hit Points and AC are all it is.
    AD_HOC = "ad hoc"
