"""SpellFactory (a spell from its name: its class, or a scraped record not
converted yet) and DataSpell. The spell base types live in model/content
(Spell, ClassSpell, SpellFields, SpellEnums); they're re-exported here for
the callers that import them from the factory."""

from model.content.class_spell import ClassSpell, RecordStamp, SpellRules, UnknownSpell
from model.content.spell import Spell
from model.content.spell_enums import CastingTimeType, School

from .data_spell import DataSpell
from .factory import SpellFactory
