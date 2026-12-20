from model.grants import Grants
import core.definitions as Definitions
from core.definitions import Ability, Sourcebook
from character_content.features.species_features import gnome_features
from character_content.species.species_builder import SpeciesBuilder
from character_content.spells import spell_classes as Spells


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
        data.base_speed = gnome_features.SPEED  # Given by your species
        data.size = gnome_features.SIZE  # Given by your species

        data.add_feature(gnome_features.Darkvision())
        data.add_feature(gnome_features.GnomishCunning())
        data.add_feature(gnome_features.ForestGnomeSpeakWithAnimals())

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
        data.base_speed = gnome_features.SPEED  # Given by your species
        data.size = gnome_features.SIZE  # Given by your species

        data.add_feature(gnome_features.Darkvision())
        data.add_feature(gnome_features.GnomishCunning())
        data.add_feature(gnome_features.RockGnomePrestidigitation())

        data.add_spell(Spells.Mending, Ability.INTELLIGENCE)
        data.add_spell(Spells.Prestidigitation, Ability.INTELLIGENCE)
