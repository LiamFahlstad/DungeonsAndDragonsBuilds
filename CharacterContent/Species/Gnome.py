from Model.Grants import Grants
import core.definitions as Definitions
from core.definitions import Ability, Sourcebook
from CharacterContent.Features.SpeciesFeatures import GnomeFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder
from CharacterContent.Spells import SpellClasses as Spells


class ForestGnomeSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        spell_casting_ability: Definitions.Ability,
    ):
        self.spell_casting_ability = spell_casting_ability
        super().__init__(
            name="Forest Gnome",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = GnomeFeatures.SPEED  # Given by your species
        data.size = GnomeFeatures.SIZE  # Given by your species

        data.add_feature(GnomeFeatures.Darkvision())
        data.add_feature(GnomeFeatures.GnomishCunning())
        data.add_feature(GnomeFeatures.ForestGnomeSpeakWithAnimals())

        data.add_spell(Spells.MinorIllusion, self.spell_casting_ability)
        data.add_spell(
            Spells.SpeakWithAnimals,
            self.spell_casting_ability,
            additional_ruling="You also always have the Speak with Animals spell prepared. You can cast it without a spell slot a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest. You can also use any spell slots you have to cast the spell.",
        )


class RockGnomeSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Rock Gnome",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = GnomeFeatures.SPEED  # Given by your species
        data.size = GnomeFeatures.SIZE  # Given by your species

        data.add_feature(GnomeFeatures.Darkvision())
        data.add_feature(GnomeFeatures.GnomishCunning())
        data.add_feature(GnomeFeatures.RockGnomePrestidigitation())

        data.add_spell(Spells.Mending, Ability.INTELLIGENCE)
        data.add_spell(Spells.Prestidigitation, Ability.INTELLIGENCE)
