from rules.sourcebooks import Sourcebook
from character_content.features.species_features import orc_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class OrcWarcraftSpeciesBuilder(SpeciesBuilder):
    """World of Warcraft's Orc: its traits read word for word as the Player's
    Handbook Orc's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Orc (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = orc_features.SPEED  # Given by your species
        data.size = orc_features.SIZE  # Given by your species

        data.add_feature(orc_features.Darkvision())
        data.add_feature(orc_features.AdrenalineRush())
        data.add_feature(orc_features.RelentlessEndurance())
