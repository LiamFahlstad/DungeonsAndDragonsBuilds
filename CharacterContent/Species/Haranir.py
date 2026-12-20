from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import HaranirFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants
from CharacterContent.Spells import SpellClasses as Spells


class HaranirSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Haranir",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = HaranirFeatures.SPEED  # Given by your species
        data.size = HaranirFeatures.SIZE  # Given by your species

        data.add_feature(HaranirFeatures.Darkvision())
        data.add_feature(HaranirFeatures.GiftOfTheWorldTrees())
        data.add_feature(HaranirFeatures.HaranirMagic())

        data.add_cantrip(Spells.Druidcraft, data.spell_casting_ability)
        data.add_cantrip(Spells.ThornWhip, data.spell_casting_ability)
        if data.character_level >= HaranirFeatures.ENTANGLE_LEVEL:
            data.add_spell(
                Spells.Entangle,
                data.spell_casting_ability,
                HaranirFeatures.HARANIR_MAGIC_RULING,
            )
        if data.character_level >= HaranirFeatures.SPIKE_GROWTH_LEVEL:
            data.add_spell(
                Spells.SpikeGrowth,
                data.spell_casting_ability,
                HaranirFeatures.HARANIR_MAGIC_RULING,
            )
