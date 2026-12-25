"""Grants: what a builder grants through.

A class level or a species doesn't write its grants into the CharacterSources
directly: it gets a Grants scope wrapping them, which stamps every feature
and spell with where the builder is - the class-relative level it's granted
at, the kind of source (species, background, class, ...) and which one
("Wizard", "Rock Gnome"). So that bookkeeping lives with the
builder, never as state on the Character, and every grant carries its own
level and origin instead of depending on what was granted before it.

The surface is exactly what level and species builders do. Anything else
(stat queries, evaluation) belongs to the Character, not to a builder.
"""

from typing import Optional

from rules.creatures import CreatureSize
from rules.abilities import Ability
from engine.character.character_sources import CharacterSources
from engine.character.feature_grants import IfParentMissing
from engine.records.grant_stamp import GrantKind, GrantStamp
from engine.features.feature import Feature
from engine.items.weapon import AbstractWeapon
from engine.features.fighting_style import FightingStyle
from engine.spells.spell_list import SpellClass


class Grants:
    def __init__(
        self,
        sources: CharacterSources,
        level: int,
        granted_by: str,
        kind: GrantKind = GrantKind.OTHER,
    ):
        self.sources = sources
        self.level = level
        self.granted_by = granted_by
        self.kind: GrantKind = kind

    def for_origin_feat(self, feat: Feature) -> "Grants":
        """The scope an origin feat grants through, at this scope's level: the
        feat and its spells are listed under the feat, whether a background or
        a species (a Human's Versatile) grants it."""
        return Grants(self.sources, self.level, feat.name, GrantKind.ORIGIN_FEAT)

    def for_general_feat(self, feat: Feature) -> "Grants":
        return Grants(self.sources, self.level, feat.name, GrantKind.GENERAL_FEAT)

    # -- Features ---------------------------------------------------------------

    def add_feature(
        self,
        feature: Feature,
        extends: type | Feature | None = None,
        if_missing: IfParentMissing = IfParentMissing.ERROR,
    ) -> None:
        """Stamped with this scope's level, kind and grant."""
        self.sources.add_feature(
            feature,
            stamp=GrantStamp(self.level, self.kind, self.granted_by),
            extends=extends,
            if_missing=if_missing,
        )

    def add_fighting_style(self, fighting_style: FightingStyle) -> None:
        self.sources.add_fighting_style(fighting_style)

    def add_weapon_mastery(self, weapon: AbstractWeapon) -> None:
        self.sources.add_weapon_mastery(weapon)

    def add_invocation(self, invocation: str) -> None:
        self.sources.add_invocation(invocation)

    # -- Spells: stamped with this scope's level and grant -------------------------

    def add_spell(
        self,
        spell: SpellClass,
        spell_casting_ability: Optional[Ability] = None,
        additional_ruling: Optional[str] = None,
        source: Optional[str] = None,
        *,
        chosen: bool = False,
    ) -> None:
        """`chosen`: the player picked this spell (a class level's spell
        pick), so validate() rejects it if another grant gives it too."""
        self.sources.add_spell(
            spell,
            spell_casting_ability,
            additional_ruling,
            source,
            stamp=GrantStamp(self.level, self.kind, self.granted_by),
            chosen=chosen,
        )

    def add_cantrip(
        self,
        cantrip: SpellClass,
        spell_casting_ability: Optional[Ability] = None,
        additional_ruling: Optional[str] = None,
        source: Optional[str] = None,
        *,
        chosen: bool = False,
    ) -> None:
        self.add_spell(
            cantrip, spell_casting_ability, additional_ruling, source, chosen=chosen
        )

    # -- What a species sets -----------------------------------------------------

    @property
    def base_speed(self) -> Optional[int]:
        return self.sources.base_speed

    @base_speed.setter
    def base_speed(self, value: int) -> None:
        self.sources.base_speed = value

    @property
    def size(self) -> Optional[CreatureSize]:
        return self.sources.size

    @size.setter
    def size(self, value: CreatureSize) -> None:
        self.sources.size = value
