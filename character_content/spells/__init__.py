"""The spells as content: their classes (SpellClasses), the named lists
(Lists), SpellFactory and the converter. Importing anything here installs
the spell catalog into Model (model/content/class_spell.py install_catalog),
so ClassSpell.named(), find(), all_classes() and iterating a SpellList work
once any spell content is imported (Notes/spell-identity-plan.md, Q2)."""

import importlib

from model.content.class_spell import ClassSpell, install_catalog


def _spell_classes() -> dict[str, type[ClassSpell]]:
    """The spell classes by spell name (SpellClasses._BY_NAME). Imported when
    first asked for, since the classes' modules import this package. By
    import_module, so a package SpellClassConverter dropped from sys.modules
    to read its files afresh is imported again, not its parent's stale
    attribute."""
    return importlib.import_module("character_content.spells.spell_classes")._BY_NAME


install_catalog(_spell_classes)
