from core.definitions import Sourcebook
from model.grants import Grants
from CharacterContent.Features.SpeciesFeatures import OrcFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class OrcSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Orc",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = OrcFeatures.SPEED  # Given by your species
        data.size = OrcFeatures.SIZE  # Given by your species

        data.add_feature(OrcFeatures.Darkvision())
        data.add_feature(OrcFeatures.AdrenalineRush())
        data.add_feature(OrcFeatures.RelentlessEndurance())
