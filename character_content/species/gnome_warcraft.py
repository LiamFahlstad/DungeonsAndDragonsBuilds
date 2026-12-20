from rules.sourcebooks import Sourcebook
from character_content.features.species_features import (
    gnome_features,
    gnome_warcraft_features,
)
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from character_content.spells import spell_classes as Spells
from engine.records.tool_proficiency import ToolProficiency


class GnomeWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Gnome. Darkvision and Gnomish Cunning are word
    for word the Player's Handbook Gnome's. Its Gnomish Lineage names no
    spellcasting ability, so its cantrips use the build's best mental one."""

    def __init__(self):
        super().__init__(
            name="Gnome (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = gnome_warcraft_features.SPEED  # Given by your species
        data.size = gnome_warcraft_features.SIZE  # Given by your species

        data.add_feature(gnome_features.Darkvision())
        data.add_feature(gnome_features.GnomishCunning())
        data.add_feature(gnome_warcraft_features.GnomishLineage())
        data.add_cantrip(Spells.Mending, data.spell_casting_ability)
        data.add_cantrip(Spells.Prestidigitation, data.spell_casting_ability)


class MechagnomeSpeciesBuilder(SpeciesBuilder):
    """The Mechagnome, from the World of Warcraft Gnome page: gnomes who
    became living machines. A Construct with traits of its own."""

    def __init__(self, tools: list[ToolProficiency]):
        self.tools = tools
        super().__init__(
            name="Mechagnome",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = gnome_warcraft_features.SPEED  # Given by your species
        data.size = gnome_warcraft_features.SIZE  # Given by your species

        data.add_feature(gnome_warcraft_features.BuiltForSuccess())
        data.add_feature(gnome_warcraft_features.EmergencyFailSafe())
        data.add_feature(gnome_warcraft_features.MechanicalNature())
        data.add_feature(gnome_warcraft_features.SentrysRest())
        data.add_feature(gnome_warcraft_features.SpecializedDesign(self.tools))
