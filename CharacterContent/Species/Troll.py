from enum import Enum

from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import TrollFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants
from Model.Content.Feature import Feature


class TrollLineage(str, Enum):
    AMANI_TROLL = "Amani Troll"
    DARKSPEAR_TROLL = "Darkspear Troll"
    ZANDALARI_TROLL = "Zandalari Troll"


class TrollSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        troll_lineage: TrollLineage,
    ):
        self.troll_lineage = troll_lineage
        super().__init__(
            name="Troll",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = TrollFeatures.SPEED  # Given by your species
        data.size = TrollFeatures.SIZE  # Given by your species

        data.add_feature(TrollFeatures.BloodiedFrenzy())
        data.add_feature(TrollFeatures.Darkvision())
        data.add_feature(TrollFeatures.TrollHealing())
        data.add_feature(self._lineage_feature())

    def _lineage_feature(self) -> Feature:
        if self.troll_lineage == TrollLineage.AMANI_TROLL:
            return TrollFeatures.AmaniTroll()
        if self.troll_lineage == TrollLineage.DARKSPEAR_TROLL:
            return TrollFeatures.DarkspearTroll()
        if self.troll_lineage == TrollLineage.ZANDALARI_TROLL:
            return TrollFeatures.ZandalariTroll()
        raise ValueError(f"Invalid troll lineage: {self.troll_lineage}")
