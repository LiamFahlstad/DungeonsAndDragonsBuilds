from enum import Enum

from rules.abilities import Ability
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import tauren_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from engine.features.feature import Feature


class TaurenLineage(str, Enum):
    MULGORE_TAUREN = "Mulgore Tauren"
    HIGHMOUNTAIN_TAUREN = "Highmountain Tauren"
    TAUNKA = "Taunka"


def _lineage_feature(lineage: TaurenLineage, dc_ability: Ability | None) -> Feature:
    """The lineage's feature. Mulgore and Highmountain Tauren need the
    ability chosen for their save DC; Taunka has no saving throw, so none."""
    if lineage == TaurenLineage.TAUNKA:
        if dc_ability is not None:
            raise ValueError(
                "Taunka: its lineage has no saving throw, so it takes no dc_ability."
            )
        return tauren_features.Taunka()
    if dc_ability is None:
        raise ValueError(
            f"{lineage.value}: choose Strength, Constitution or Wisdom for its save DC (dc_ability)."
        )
    if lineage == TaurenLineage.MULGORE_TAUREN:
        return tauren_features.MulgoreTauren(dc_ability)
    return tauren_features.HighmountainTauren(dc_ability)


class TaurenSpeciesBuilder(SpeciesBuilder):
    """`dc_ability` is the Strength, Constitution or Wisdom chosen with the
    lineage for its save DC (None for Taunka)."""

    def __init__(
        self,
        tauren_lineage: TaurenLineage,
        dc_ability: Ability | None = None,
    ):
        self.tauren_lineage = tauren_lineage
        self.dc_ability = dc_ability
        self.lineage_feature = _lineage_feature(tauren_lineage, dc_ability)
        super().__init__(
            name="Tauren",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = tauren_features.SPEED  # Given by your species
        data.size = tauren_features.SIZE  # Given by your species

        data.add_feature(tauren_features.Horns())
        data.add_feature(tauren_features.GoringRush())
        data.add_feature(tauren_features.HammeringHorns())
        data.add_feature(self.lineage_feature)
