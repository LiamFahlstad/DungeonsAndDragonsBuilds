from rules.abilities import Ability
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import aasimar_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from character_content.spells import spell_classes as Spells


class AasimarSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Aasimar",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = aasimar_features.SPEED  # Given by your species
        data.size = aasimar_features.SIZE  # Given by your species

        data.add_feature(aasimar_features.Darkvision())
        data.add_feature(aasimar_features.CelestialResistance())
        data.add_feature(aasimar_features.LightBearer())
        data.add_cantrip(Spells.Light, Ability.CHARISMA)
        data.add_feature(aasimar_features.HealingHands())
        if data.character_level >= 3:
            data.add_feature(aasimar_features.CelestialRevelation())
