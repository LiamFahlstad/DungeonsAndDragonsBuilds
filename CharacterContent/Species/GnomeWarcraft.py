from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import (
    GnomeFeatures,
    GnomeWarcraftFeatures,
)
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants
from CharacterContent.Spells import SpellClasses as Spells
from Model.Records.Tools import ToolProficiency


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
        data.base_speed = GnomeWarcraftFeatures.SPEED  # Given by your species
        data.size = GnomeWarcraftFeatures.SIZE  # Given by your species

        data.add_feature(GnomeFeatures.Darkvision())
        data.add_feature(GnomeFeatures.GnomishCunning())
        data.add_feature(GnomeWarcraftFeatures.GnomishLineage())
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
        data.base_speed = GnomeWarcraftFeatures.SPEED  # Given by your species
        data.size = GnomeWarcraftFeatures.SIZE  # Given by your species

        data.add_feature(GnomeWarcraftFeatures.BuiltForSuccess())
        data.add_feature(GnomeWarcraftFeatures.EmergencyFailSafe())
        data.add_feature(GnomeWarcraftFeatures.MechanicalNature())
        data.add_feature(GnomeWarcraftFeatures.SentrysRest())
        data.add_feature(GnomeWarcraftFeatures.SpecializedDesign(self.tools))
