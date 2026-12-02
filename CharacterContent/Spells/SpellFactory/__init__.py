import importlib

from Model.Content.ClassSpell import install_catalog

from .Enums import CastingTimeType, School
from .Spell import Spell
from .DataSpell import DataSpell
from .ClassSpell import ClassSpell, RecordStamp, SpellRules, UnknownSpell
from .Factory import SpellFactory


def _spell_classes() -> dict[str, type[ClassSpell]]:
    """The spell classes by spell name (SpellClasses._BY_NAME), for
    ClassSpell.named(), find() and all_classes() in Model. Imported when
    first asked for, since the classes' modules import this package. By
    import_module, so a package SpellClassConverter dropped from sys.modules
    to read its files afresh is imported again, not its parent's stale
    attribute."""
    return importlib.import_module("CharacterContent.Spells.SpellClasses")._BY_NAME


install_catalog(_spell_classes)
