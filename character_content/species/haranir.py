from rules.sourcebooks import Sourcebook
from character_content.features.species_features import haranir_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from character_content.spells import spell_classes as Spells


class HaranirSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Haranir",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = haranir_features.SPEED  # Given by your species
        data.size = haranir_features.SIZE  # Given by your species

        data.add_feature(haranir_features.Darkvision())
        data.add_feature(haranir_features.GiftOfTheWorldTrees())
        data.add_feature(haranir_features.HaranirMagic())

        data.add_cantrip(Spells.Druidcraft, data.spell_casting_ability)
        data.add_cantrip(Spells.ThornWhip, data.spell_casting_ability)
        if data.character_level >= haranir_features.ENTANGLE_LEVEL:
            data.add_spell(
                Spells.Entangle,
                data.spell_casting_ability,
                haranir_features.HARANIR_MAGIC_RULING,
            )
        if data.character_level >= haranir_features.SPIKE_GROWTH_LEVEL:
            data.add_spell(
                Spells.SpikeGrowth,
                data.spell_casting_ability,
                haranir_features.HARANIR_MAGIC_RULING,
            )
