"""The one list of species: what the Character Creator offers.

To add a species, import its builder here and add it to SPECIES;
tests/content/species/test_catalog.py names any SpeciesBuilder left out.
"""

from content.species.species_builder import SpeciesBuilder
from content.species.aasimar import AasimarSpeciesBuilder
from content.species.changeling import ChangelingSpeciesBuilder
from content.species.dhampir import DhampirSpeciesBuilder
from content.species.dracthyr import DracthyrSpeciesBuilder
from content.species.draenei import DraeneiSpeciesBuilder
from content.species.dragonborn import DragonbornSpeciesBuilder
from content.species.dwarf import DwarfSpeciesBuilder
from content.species.dwarf_warcraft import DwarfWarcraftSpeciesBuilder
from content.species.earthen import EarthenSpeciesBuilder
from content.species.elf import ElfSpeciesBuilder
from content.species.elf_warcraft import ElfWarcraftSpeciesBuilder
from content.species.forsaken import ForsakenSpeciesBuilder
from content.species.gnome import ForestGnomeSpeciesBuilder, RockGnomeSpeciesBuilder
from content.species.gnome_warcraft import (
    GnomeWarcraftSpeciesBuilder,
    MechagnomeSpeciesBuilder,
)
from content.species.goblin import GoblinSpeciesBuilder
from content.species.goliath import GoliathSpeciesBuilder
from content.species.halfling import HalflingSpeciesBuilder
from content.species.haranir import HaranirSpeciesBuilder
from content.species.hexblood import HexbloodSpeciesBuilder
from content.species.human import HumanSpeciesBuilder
from content.species.human_warcraft import HumanWarcraftSpeciesBuilder
from content.species.kalashtar import KalashtarSpeciesBuilder
from content.species.khoravar import KhoravarSpeciesBuilder
from content.species.lupin import LupinSpeciesBuilder
from content.species.orc import OrcSpeciesBuilder
from content.species.orc_warcraft import OrcWarcraftSpeciesBuilder
from content.species.pandaren import PandarenSpeciesBuilder
from content.species.reborn import RebornSpeciesBuilder
from content.species.shifter import ShifterSpeciesBuilder
from content.species.tauren import TaurenSpeciesBuilder
from content.species.tiefling import TieflingSpeciesBuilder
from content.species.troll import TrollSpeciesBuilder
from content.species.vulpera import VulperaSpeciesBuilder
from content.species.warforged import WarforgedSpeciesBuilder
from content.species.worgen import WorgenSpeciesBuilder

# By module name, then in the order each module defines them.
SPECIES: tuple[type[SpeciesBuilder], ...] = (
    AasimarSpeciesBuilder,
    ChangelingSpeciesBuilder,
    DhampirSpeciesBuilder,
    DracthyrSpeciesBuilder,
    DraeneiSpeciesBuilder,
    DragonbornSpeciesBuilder,
    DwarfSpeciesBuilder,
    DwarfWarcraftSpeciesBuilder,
    EarthenSpeciesBuilder,
    ElfSpeciesBuilder,
    ElfWarcraftSpeciesBuilder,
    ForsakenSpeciesBuilder,
    ForestGnomeSpeciesBuilder,
    RockGnomeSpeciesBuilder,
    GnomeWarcraftSpeciesBuilder,
    MechagnomeSpeciesBuilder,
    GoblinSpeciesBuilder,
    GoliathSpeciesBuilder,
    HalflingSpeciesBuilder,
    HaranirSpeciesBuilder,
    HexbloodSpeciesBuilder,
    HumanSpeciesBuilder,
    HumanWarcraftSpeciesBuilder,
    KalashtarSpeciesBuilder,
    KhoravarSpeciesBuilder,
    LupinSpeciesBuilder,
    OrcSpeciesBuilder,
    OrcWarcraftSpeciesBuilder,
    PandarenSpeciesBuilder,
    RebornSpeciesBuilder,
    ShifterSpeciesBuilder,
    TaurenSpeciesBuilder,
    TieflingSpeciesBuilder,
    TrollSpeciesBuilder,
    VulperaSpeciesBuilder,
    WarforgedSpeciesBuilder,
    WorgenSpeciesBuilder,
)
