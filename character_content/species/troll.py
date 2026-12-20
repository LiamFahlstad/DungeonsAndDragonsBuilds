from enum import Enum

from rules.sourcebooks import Sourcebook
from character_content.features.species_features import troll_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from engine.features.feature import Feature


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
        data.base_speed = troll_features.SPEED  # Given by your species
        data.size = troll_features.SIZE  # Given by your species

        data.add_feature(troll_features.BloodiedFrenzy())
        data.add_feature(troll_features.Darkvision())
        data.add_feature(troll_features.TrollHealing())
        data.add_feature(self._lineage_feature())

    def _lineage_feature(self) -> Feature:
        if self.troll_lineage == TrollLineage.AMANI_TROLL:
            return troll_features.AmaniTroll()
        if self.troll_lineage == TrollLineage.DARKSPEAR_TROLL:
            return troll_features.DarkspearTroll()
        if self.troll_lineage == TrollLineage.ZANDALARI_TROLL:
            return troll_features.ZandalariTroll()
        raise ValueError(f"Invalid troll lineage: {self.troll_lineage}")
