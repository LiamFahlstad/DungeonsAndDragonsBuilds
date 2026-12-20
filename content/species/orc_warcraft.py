from rules.sourcebooks import Sourcebook
from content.species import orc
from content.species.species_builder import SpeciesBuilder, SpeciesGrants


class OrcWarcraftSpeciesBuilder(SpeciesBuilder):
    """World of Warcraft's Orc: its traits read word for word as the Player's
    Handbook Orc's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Orc (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = orc.SPEED  # Given by your species
        data.size = orc.SIZE  # Given by your species

        data.add_feature(orc.Darkvision())
        data.add_feature(orc.AdrenalineRush())
        data.add_feature(orc.RelentlessEndurance())
