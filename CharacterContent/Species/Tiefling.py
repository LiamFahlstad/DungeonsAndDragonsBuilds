from enum import Enum

from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import TieflingFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants
from CharacterContent.Spells import SpellClasses as Spells


class FiendishLineage(str, Enum):
    ABYSSAL = "Abyssal"
    CHTHONIC = "Chthonic"
    Infernal = "Infernal"


class TieflingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        fiendish_lineage: FiendishLineage,
    ):
        self.fiendish_lineage = fiendish_lineage
        super().__init__(
            name="Tiefling",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = TieflingFeatures.SPEED  # Given by your species
        data.size = TieflingFeatures.SIZE  # Given by your species

        data.add_feature(TieflingFeatures.Darkvision(60))
        data.add_feature(TieflingFeatures.OtherworldlyPresence())
        data.add_cantrip(Spells.Thaumaturgy, data.spell_casting_ability)

        spell_1 = None
        spell_2 = None

        if self.fiendish_lineage == FiendishLineage.ABYSSAL:
            cantrip = Spells.PoisonSpray
            data.add_feature(TieflingFeatures.FiendishResistance("Poison"))
            if data.character_level >= 3:
                spell_1 = Spells.RayOfSickness
            if data.character_level >= 5:
                spell_2 = Spells.HoldPerson

        elif self.fiendish_lineage == FiendishLineage.CHTHONIC:
            cantrip = Spells.ChillTouch
            data.add_feature(TieflingFeatures.FiendishResistance("Necrotic"))
            if data.character_level >= 3:
                spell_1 = Spells.FalseLife
            if data.character_level >= 5:
                spell_2 = Spells.RayOfEnfeeblement

        elif self.fiendish_lineage == FiendishLineage.Infernal:
            cantrip = Spells.FireBolt
            data.add_feature(TieflingFeatures.FiendishResistance("Fire"))
            if data.character_level >= 3:
                spell_1 = Spells.HellishRebuke
            if data.character_level >= 5:
                spell_2 = Spells.Darkness

        else:
            raise ValueError(f"Invalid fiendish lineage: {self.fiendish_lineage}")

        data.add_cantrip(cantrip, data.spell_casting_ability)
        if spell_1 is not None:
            data.add_spell(spell_1, data.spell_casting_ability)
        if spell_2 is not None:
            data.add_spell(spell_2, data.spell_casting_ability)
        data.add_feature(
            TieflingFeatures.FiendishLegacy(
                cantrip=cantrip, spell_1=spell_1, spell_2=spell_2
            )
        )
