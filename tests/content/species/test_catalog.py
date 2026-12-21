"""The species catalog (content/species/catalog.py) lists every species:
SPECIES names each SpeciesBuilder content/species/ defines, once."""

from content.species.catalog import SPECIES
from content.species.species_builder import SpeciesBuilder
from tests._source_sweep import classes_defined_under


def test_every_species_builder_is_in_species():
    missing = [
        cls.__name__
        for cls in classes_defined_under("content.species", SpeciesBuilder)
        if cls not in SPECIES
    ]
    assert not missing, f"Add {missing} to SPECIES in content/species/catalog.py"


def test_species_lists_each_builder_once():
    twice = sorted({cls.__name__ for cls in SPECIES if SPECIES.count(cls) > 1})
    assert not twice, f"content/species/catalog.py's SPECIES lists {twice} twice"
