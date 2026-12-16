from Core.Definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import OrcFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class OrcWarcraftSpeciesBuilder(SpeciesBuilder):
    """World of Warcraft's Orc: its traits read word for word as the Player's
    Handbook Orc's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Orc (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = OrcFeatures.SPEED  # Given by your species
        data.size = OrcFeatures.SIZE  # Given by your species

        data.add_feature(OrcFeatures.Darkvision())
        data.add_feature(OrcFeatures.AdrenalineRush())
        data.add_feature(OrcFeatures.RelentlessEndurance())
