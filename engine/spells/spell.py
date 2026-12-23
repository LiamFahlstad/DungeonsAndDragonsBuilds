from abc import ABC, abstractmethod
from typing import Optional

from rules.abilities import Ability
from combat_effects.area import CombatArea
from combat_effects.combat_effect import CombatEffect
from engine.features.feature_tags import FeatureTarget
from engine.features.feature_text import Block, Option
from engine.spells.summons import SummonSpec
from engine.character.view import CharacterView
from engine.spells.spell_enums import CastingTimeType, School
from engine.spells.spell_fields import CastingTime, Components, Duration, Range

# The Option an improved description puts a spell's upcasting rules in,
# named as the source text's own paragraph is (2024, then 2014 wording).
UPCAST_OPTION_NAMES = ("Using a Higher-Level Spell Slot", "At Higher Levels")


class Spell(ABC):
    """Abstract base spell interface."""

    # School of magic color mapping
    SCHOOL_COLORS = {
        "Abjuration": "#4a90d9",
        "Conjuration": "#d4af37",
        "Divination": "#a0a0a0",
        "Enchantment": "#d44fa0",
        "Evocation": "#d94a4a",
        "Illusion": "#8b4ad9",
        "Necromancy": "#4a8b4a",
        "Transmutation": "#c87941",
    }

    def __init__(
        self,
        spell_casting_ability: Optional[Ability] = None,
        additional_ruling: Optional[str] = None,
        grant_source: Optional[str] = None,
    ):
        self.spell_casting_ability = spell_casting_ability
        self._additional_ruling = additional_ruling
        self._grant_source = grant_source

    @property
    def grant_source(self) -> Optional[str]:
        """Short free text saying where the character got this spell (e.g. "Chosen
        spell", "Magic Initiate feat"), or None. Not the rulebook `source`."""
        return self._grant_source

    @property
    def additional_ruling(self) -> Optional[str]:
        """Character-specific ruling text attached when this spell was granted (e.g. a
        Channel Divinity option that lets it be cast without a slot), or None."""
        return self._additional_ruling

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def level(self) -> int:
        pass

    @property
    @abstractmethod
    def school(self) -> str:
        pass

    @property
    @abstractmethod
    def classes(self) -> list[str]:
        pass

    @property
    @abstractmethod
    def casting_time(self) -> str:
        pass

    @property
    @abstractmethod
    def range(self) -> str:
        pass

    @property
    @abstractmethod
    def components(self) -> str:
        pass

    @property
    @abstractmethod
    def duration(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    @abstractmethod
    def source(self) -> str:
        pass

    @property
    def usage_tags(self) -> list[str]:
        """Zero or more of "heal"/"buff"/"control"/"damage"/"utility" flagging what the
        spell's effect functionally does, for a quick-scan chip on the card. Defaults to
        empty (no chips) for any Spell subclass that doesn't provide its own data for this.
        """
        return []

    @property
    def target(self) -> Optional[FeatureTarget]:
        """Who or what the spell's effect can be aimed at (self, ally, creature, enemy,
        object, area - see FeatureTarget), as stated in the spell's own description.
        Defaults to None for any Spell subclass that doesn't provide its own data for this.
        """
        return None

    @property
    def combat_area(self) -> Optional[CombatArea]:
        """Its area of effect on the battle map (SpellRules.area), or None
        for a spell without one."""
        return None

    def combat_effects(
        self, character: Optional[CharacterView] = None
    ) -> Optional[list[CombatEffect]]:
        """What casting the spell does in a fight, as Feature.combat_effects
        says it for a feature (combat_effects/combat_effect.py): one CombatEffect
        per way to cast it, [] when it has nothing to apply to a target (Alarm),
        or None (default) when it isn't described yet, so the combat UI reads
        its `description` instead. The caster's numbers (DC, attack bonus,
        modifier, cantrip and slot level) are left for whoever casts it, so
        `character` is only for a hand-written spell that needs it."""
        return None

    @property
    def improved_description(self) -> Optional[list[Block]]:
        """The spell's rules laid out for reading at a glance (see
        engine/features/feature_text.py), shown on the card instead of
        `description`, or None to show `description`. Upcasting goes in an
        Option named one of UPCAST_OPTION_NAMES, so a scroll (cast at its
        own level) can leave it out."""
        return None

    def improved_description_at_fixed_level(self) -> Optional[list[Block]]:
        """The improved description without its upcasting option, for a
        scroll, which always casts the spell at its own level."""
        blocks = self.improved_description
        if blocks is None:
            return None
        return [
            block
            for block in blocks
            if not (isinstance(block, Option) and block.name in UPCAST_OPTION_NAMES)
        ]

    def summons(self, character: CharacterView, slot_level: int) -> list[SummonSpec]:
        """The creatures casting this spell with a slot of `slot_level` (its
        own level when it isn't upcast) summons (engine/spells/summons.py),
        for the combat simulator, as Feature.summons is for a feature. None
        by default (most spells, and summon spells whose summon is an effect
        rather than a creature); a summoning spell's class overrides it,
        making its spec with a factory of content/spells/spell_summons.py
        and the ability this copy is cast with (self.spell_casting_ability).
        The spec's build and count get the slot level too
        (SummonContext.slot_level)."""
        return []

    # ---------- Interpreted properties (derived from the raw strings above) ---------- #

    # The card's four top lines as SpellFields dataclasses. A JSON spell
    # parses its record's text (which raises ValueError on a wording
    # SpellFields can't read); a ClassSpell holds them.

    @property
    def casting_time_spec(self) -> CastingTime:
        return CastingTime.from_text(self.casting_time)

    @property
    def range_spec(self) -> Range:
        return Range.from_text(self.range)

    @property
    def components_spec(self) -> Components:
        return Components.from_text(self.components)

    @property
    def duration_spec(self) -> Duration:
        return Duration.from_text(self.duration)

    @property
    def range_feet(self) -> Optional[int]:
        """The range in feet, or None if it isn't a plain distance (e.g. Self, Touch, Sight, Special, Unlimited)."""
        return self.range_spec.feet

    @property
    def school_enum(self) -> School:
        """The school of magic as a School enum, ignoring any parenthetical suffix (e.g. "(Dunamancy)")."""
        base_name = self.school.split(" (", 1)[0].strip()
        try:
            return School(base_name)
        except ValueError:
            raise ValueError(
                f"Unknown school of magic for spell {self.name!r}: {self.school!r}"
            ) from None

    @property
    def has_verbal(self) -> bool:
        return self.components_spec.verbal

    @property
    def has_somatic(self) -> bool:
        return self.components_spec.somatic

    @property
    def has_material(self) -> bool:
        return self.components_spec.has_material

    @property
    def material_description(self) -> Optional[str]:
        """The text inside the M(...) component, or None if there is no material component."""
        return self.components_spec.material or None

    @property
    def is_ritual(self) -> bool:
        return self.casting_time_spec.ritual

    @property
    def casting_time_type(self) -> CastingTimeType:
        """The broad category of the casting time (see CastingTimeType). When multiple
        options are given (e.g. "1 action or 8 hours"), the first one is used."""
        return self.casting_time_spec.kind

    @property
    def is_concentration(self) -> bool:
        return self.duration_spec.concentration

    @property
    def duration_seconds(self) -> Optional[int]:
        """The duration in seconds (Instantaneous is 0), or None if it isn't a fixed length
        (e.g. Special, Until dispelled). Rounds are 6 seconds. When multiple durations are
        given (e.g. "Instantaneous or 1 hour"), the first one is used."""
        return self.duration_spec.seconds

    # ---------- Shared behavior ---------- #

    @staticmethod
    def get_school_color(school: str) -> str:
        """Return the color hex code for a school of magic, or a default gray if unknown."""
        return Spell.SCHOOL_COLORS.get(school, "#999999")

    def to_dict(self) -> dict:
        result = {
            "name": self.name,
            "level": self.level,
            "school": self.school,
            "classes": self.classes,
            "casting_time": self.casting_time,
            "range": self.range,
            "components": self.components,
            "duration": self.duration,
            "description": self.description,
            "source": self.source,
        }
        if self.usage_tags:
            result["usage_tags"] = self.usage_tags
        if self.target is not None:
            result["target"] = self.target.value
        return result

    def __repr__(self):
        return f"<Spell {self.name!r}, level {self.level}>"
