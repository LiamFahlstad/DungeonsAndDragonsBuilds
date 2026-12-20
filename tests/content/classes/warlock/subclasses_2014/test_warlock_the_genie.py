"""Features and level builders of the 2014 subclass in
content/classes/warlock/subclasses_2014/warlock_the_genie.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

import pytest
from engine.character.character import Character
from content.classes.warlock.subclasses_2014 import warlock_the_genie
from rules.classes import WarlockGenieKind
from rules.damage import DamageType


class TestPromisedPassiveBenefits:
    """Always-on benefits in the feature text that used to be description-only."""

    @pytest.mark.parametrize(
        "kind, damage_type",
        [
            (WarlockGenieKind.DAO, DamageType.BLUDGEONING),
            (WarlockGenieKind.DJINNI, DamageType.THUNDER),
            (WarlockGenieKind.EFREETI, DamageType.FIRE),
            (WarlockGenieKind.MARID, DamageType.COLD),
        ],
    )
    def test_elemental_gift_resistance_by_patron_kind(
        self, make_sources, kind, damage_type
    ):
        # "...resistance to a damage type determined by your patron's kind:
        # bludgeoning (Dao), thunder (Djinni), fire (Efreeti), or cold (Marid)."
        sources = make_sources()
        sources.add_effect(warlock_the_genie.ElementalGift(kind))
        character = Character(sources)
        assert list(character.damage_resistances()) == [damage_type]
