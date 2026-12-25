"""A character's spells as order-free grants (Notes/done/model-refactor-plan.md,
Step 9).

Every spell is a SpellGrant: who granted it (`granted_by`, stamped by the
builder's Grants scope - "Wizard", "Rock Gnome", "Magic Initiate"), at which
class-relative level, plus an optional free-text `source` label shown on the
sheet ("Chosen spell"). A replacement ("swap Shield for Absorb Elements") is a
SpellReplacement, resolved when the spells are read - so neither the order
spells are granted in nor the order of grants and replacements matters.

Each holds the spell as its class (Notes/done/spell-identity-plan.md, step 3):
`spell` is a SpellClass, and `name` is the name its rules give, for the
sheet. Text is a TypeError (require_spell_class): a name becomes its class
only where text enters, through ClassSpell.named().
"""

from typing import Optional

import attr

from rules.abilities import Ability
from engine.spells.spell_list import SpellClass, require_spell_class
from engine.records.grant_stamp import GrantKind


class SpellSource:
    """Shared sheet labels for spell grants (any free text works as a label)."""

    # What the sheet shows for a spell the player picked (chosen=True) that
    # has no label of its own.
    CHOSEN = "Chosen spell"


@attr.s(frozen=True, auto_attribs=True)
class SpellGrant:
    spell: SpellClass = attr.ib(converter=require_spell_class)
    ability: Ability
    ruling: Optional[str]
    grant_level: int
    granted_by: str
    # The free-text sheet label the grant was given ("Star Map"); `source`
    # is what the sheet shows.
    label: Optional[str] = None
    # What kind of grant it came from (class level, subclass level, species,
    # ...), so the sheet can say "Light Domain Cleric Level 3" not "Cleric".
    kind: GrantKind = GrantKind.OTHER
    # The player picked this spell (a class level's spell pick, a Magic
    # Initiate spell), rather than getting it fixed by a feature or a table.
    # A pick of a spell the character already has from another grant is
    # wasted, and validate() rejects it (check_no_wasted_picks).
    chosen: bool = False

    @property
    def name(self) -> str:
        """The spell's name, as its rules give it."""
        return self.spell.rules.name

    @property
    def source(self) -> Optional[str]:
        """The sheet label: the grant's own label, else "Chosen spell" for a
        pick, else None (the sheet then names who granted it)."""
        if self.label is not None:
            return self.label
        if self.chosen:
            return SpellSource.CHOSEN
        return None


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
    source: the sheet label, as for add_spell.
    chosen: the player picked the spell (a feat's chosen spell or cantrip),
    as for SpellGrant.chosen."""

    spell: SpellClass = attr.ib(converter=require_spell_class)
    ability: Optional[Ability] = None
    ruling: Optional[str] = None
    source: Optional[str] = None
    chosen: bool = False

    @property
    def name(self) -> str:
        """The spell's name, as its rules give it."""
        return self.spell.rules.name


@attr.s(frozen=True, auto_attribs=True)
class SpellReplacement:
    """Every grant of `old` becomes `new`, keeping its grant level, who
    granted it and its label. `ability`/`ruling` override the old grant's
    when given."""

    old: SpellClass = attr.ib(converter=require_spell_class)
    new: SpellClass = attr.ib(converter=require_spell_class)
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


def check_no_wasted_picks(spells: list[SpellGrant]) -> None:
    """Raises when the player picked a spell (a chosen grant) that the
    character also has from another grant, chosen or fixed: the pick gains
    nothing. Two fixed grants of one spell are fine (Druidic and a Circle
    table may both give Speak with Animals). `spells` is the resolved list,
    so a replaced spell counts as the spell it became."""
    for pick in spells:
        if not pick.chosen:
            continue
        for other in spells:
            if other is pick or other.spell != pick.spell:
                continue
            raise ValueError(
                f"Spell {pick.name} is picked at {_grant_text(pick)} but is "
                f"also granted at {_grant_text(other)}, so the pick is wasted; pick "
                "another spell."
            )


def _grant_text(grant: SpellGrant) -> str:
    """Where a grant comes from, for an error message: "Ranger level 3"."""
    return f"{grant.granted_by} level {grant.grant_level}"
