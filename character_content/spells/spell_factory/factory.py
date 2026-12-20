import json
from typing import Any, Optional

import core.definitions as Definitions
from model.content.class_spell import ClassSpell
from .data_spell import DataSpell
from model.content.spell import Spell


class SpellFactory:
    """Factory for every spell: a spell written as a class
    (character_content/spells/spell_classes, see model/content/class_spell.py)
    if it has one, otherwise its scraped JSON record.

    Every spell the sources have is a class since S.4 (see
    Notes/combat-effects-plan/); a record is only used for a spell scraped
    since and not converted yet (SpellClassConverter), and by the converter
    and its drift check. A record is only the scraped rules: usage_tags, an
    improved description and combat effects are written in the class.

    The JSON sources are merged whole-record (never per-field) in priority
    order, highest priority first. For any given spell name, the entire record
    from the highest-priority source that has that name wins outright; lower
    priority sources only fill in spells missing from higher ones. A class
    wins over all of them.
    """

    # Highest priority first; each subsequent path only fills gaps.
    json_paths = (
        "character_content/spells/spells_dnd2024.json",
        "character_content/spells/spells_aidedd.json",
        "character_content/spells/spells_dnd5e.json",
    )
    _cache = None

    @classmethod
    def _load_json(cls):
        if cls._cache is None:
            merged: dict[str, Any] = {}
            # Apply lowest priority first, then overwrite with higher
            # priority sources so higher-priority entries win outright.
            for path in reversed(cls.json_paths):
                with open(path, "r", encoding="utf-8") as f:
                    merged.update(json.load(f))
            cls._cache = merged
        return cls._cache

    @classmethod
    def create(
        cls,
        spell_name: str,
        spell_casting_ability: Optional[Definitions.Ability] = None,
        additional_ruling: Optional[str] = None,
        grant_source: Optional[str] = None,
    ) -> Spell:
        """Create a Spell object from the name: its class, or its record."""
        spell_class = ClassSpell.find(spell_name)
        if spell_class is not None:
            return spell_class(spell_casting_ability, additional_ruling, grant_source)
        data = cls._load_json()
        if spell_name not in data:
            raise ValueError(
                f"Spell {spell_name!r} has no class and isn't in any of"
                f" {cls.json_paths}."
            )
        return DataSpell(
            spell_data=data[spell_name],
            spell_casting_ability=spell_casting_ability,
            additional_ruling=additional_ruling,
            grant_source=grant_source,
        )

    @classmethod
    def all_spells(cls) -> list[Spell]:
        """Every spell: its class if it has one, otherwise its record."""
        return [cls.create(name) for name in cls.spell_names()]

    @classmethod
    def spell_names(cls) -> list[str]:
        """Every spell's name: those of the JSON records, then those only a
        class has."""
        names = list(cls._load_json())
        known = set(names)
        return names + [
            spell_class.rules.name
            for spell_class in ClassSpell.all_classes()
            if spell_class.rules.name not in known
        ]


if __name__ == "__main__":
    # Example usage
    fireball = SpellFactory.create("Fireball")
    print(f"Description: {fireball.description}")
