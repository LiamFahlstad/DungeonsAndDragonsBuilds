"""A character's spells as order-free grants (Notes/model-refactor-plan.md,
Step 9).

Every spell is a SpellGrant: who granted it (`granted_by`, stamped by the
builder's Grants scope - "Wizard", "Rock Gnome", "Magic Initiate"), at which
class-relative level, plus an optional free-text `source` label shown on the
sheet ("Chosen spell"). A replacement ("swap Shield for Absorb Elements") is a
SpellReplacement, resolved when the spells are read - so neither the order
spells are granted in nor the order of grants and replacements matters.

Each holds the spell as its class (Notes/spell-identity-plan.md, step 3):
`spell` is a SpellClass, and `name` is the name its rules give, for the
sheet. Each still takes a spell's name as it's made, as text or an enum
member of SpellLists.py, and turns it into the class there
(to_spell_class); the plan's step 6 drops that once every caller passes
the class.
"""

from typing import Optional

import attr

from Core.Definitions import Ability
from Model.Content.ClassSpell import ClassSpell
from Model.Content.SpellList import SpellClass
from Model.Records.GrantStamp import GrantKind


def to_spell_class(spell: SpellClass | str) -> SpellClass:
    """The spell's class, given its class or its name (text, or a StrEnum
    member of SpellLists.py, which is text). Raises UnknownSpell, naming the
    closest spells, for a name no spell class has."""
    if isinstance(spell, type) and issubclass(spell, ClassSpell):
        return spell
    if isinstance(spell, str):
        return ClassSpell.named(str(spell))
    raise TypeError(f"A spell is its class or its name, not {spell!r}")


@attr.s(frozen=True, auto_attribs=True)
class SpellGrant:
    spell: SpellClass = attr.ib(converter=to_spell_class)
    ability: Ability
    ruling: Optional[str]
    grant_level: int
    granted_by: str
    source: Optional[str] = None
    # What kind of grant it came from (class level, subclass level, species,
    # ...), so the sheet can say "Light Domain Cleric Level 3" not "Cleric".
    kind: GrantKind = GrantKind.OTHER

    @property
    def name(self) -> str:
        """The spell's name, as its rules give it."""
        return self.spell.rules.name


@attr.s(frozen=True, auto_attribs=True)
class FeatureSpell:
    """A spell or cantrip that comes with a feature, declared by the feature
    itself (Feature.granted_spells()) instead of by whoever grants it. The
    character turns it into a SpellGrant stamped like the feature (the same
    level, kind and granted_by), so it is granted exactly when the feature is
    - plainly or as an extension - and listed where the feature's grant is.

    ability: None for the character's spellcasting ability.
    ruling: how the feature lets you cast it ("Always prepared; once per Long
    Rest without a spell slot").
    source: the sheet label, as for add_spell (SpellSource.CHOSEN for a spell
    the player picked)."""

    spell: SpellClass = attr.ib(converter=to_spell_class)
    ability: Optional[Ability] = None
    ruling: Optional[str] = None
    source: Optional[str] = None

    @property
    def name(self) -> str:
        """The spell's name, as its rules give it."""
        return self.spell.rules.name


@attr.s(frozen=True, auto_attribs=True)
class SpellReplacement:
    """Every grant of `old` becomes `new`, keeping its grant level, who
    granted it and its label. `ability`/`ruling` override the old grant's
    when given."""

    old: SpellClass = attr.ib(converter=to_spell_class)
    new: SpellClass = attr.ib(converter=to_spell_class)
    ability: Optional[Ability] = None
    ruling: Optional[str] = None


def resolve_spells(
    grants: list[SpellGrant], replacements: list[SpellReplacement]
) -> list[SpellGrant]:
    """The spells a character knows, in canonical order (grant level, name,
    granted_by, source). Raises on a replacement of a spell nobody grants, on
    two replacements of one spell, on a chain (a replacement of a spell that
    is itself a replacement - its result would depend on the order they
    resolve in), and on one spell granted twice by the same grant."""
    by_old: dict[SpellClass, SpellReplacement] = {}
    for replacement in replacements:
        if replacement.old in by_old:
            raise ValueError(f"Spell {replacement.old.rules.name} is replaced twice.")
        by_old[replacement.old] = replacement
    granted = {grant.spell for grant in grants}
    for replacement in replacements:
        if replacement.old not in granted:
            raise ValueError(
                f"Spell {replacement.old.rules.name} not found to replace."
            )
        if replacement.new in by_old:
            raise ValueError(
                f"Spell replacements chain ({replacement.old.rules.name} -> "
                f"{replacement.new.rules.name} -> "
                f"{by_old[replacement.new].new.rules.name}); replace each spell once."
            )

    resolved = []
    for grant in grants:
        replacement = by_old.get(grant.spell)
        if replacement is not None:
            grant = attr.evolve(
                grant,
                spell=replacement.new,
                ability=replacement.ability or grant.ability,
                ruling=(
                    replacement.ruling
                    if replacement.ruling is not None
                    else grant.ruling
                ),
            )
        resolved.append(grant)

    seen: set[tuple[SpellClass, str]] = set()
    for grant in resolved:
        key = (grant.spell, grant.granted_by)
        if key in seen:
            raise ValueError(
                f"Spell {grant.name} already added (granted twice by "
                f"{grant.granted_by})."
            )
        seen.add(key)
    return sorted(
        resolved,
        key=lambda g: (g.grant_level, g.name, g.granted_by, g.source or ""),
    )
