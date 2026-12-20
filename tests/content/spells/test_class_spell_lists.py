"""Class spell lists (the spell classes' rules, read through
content/spells/lists.py).

Expected values come from:
  - The PHB spell-level/class-list rules, transcribed by hand for the spot
    checks (comments cite the spell).
  - The raw spell-compendium JSON files (spells_dnd2024.json, spells_aidedd.json,
    spells_dnd5e.json) read directly with `json.load` in this file -- NOT via
    the engine's SpellFactory -- as an independent source of each spell's
    canonical level/class list, to cross-check the spell classes' rules
    (content/spells/spell_classes/), which the lists read.

The spell lists are a single, edition-unified set (there is no separate
2014/2024 split for spell lists in this codebase)."""

import json
import pytest
from content.spells import lists, spell_classes as Spells
from content.spells.spell_factory import ClassSpell

SPELLS_DIR = "content/spells"


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _raw_spell_data():
    """Merge the three raw spell JSON files, lowest priority first, mirroring
    SpellFactory's own priority order (dnd2024 > aidedd > dnd5e) but reading
    the files directly rather than calling SpellFactory."""
    merged = {}
    for fname in ("spells_dnd5e.json", "spells_aidedd.json", "spells_dnd2024.json"):
        merged.update(_load_json(f"{SPELLS_DIR}/{fname}"))
    return merged


# ---------------------------------------------------------------------------
# Hand-picked spot checks (independent of any JSON file -- straight from PHB
# knowledge of well-known, edition-stable spells).
# ---------------------------------------------------------------------------

# (class list, correct level, spell) -- levels per 2014/2024 PHB (these
# particular spells did not change level between editions).
SPOT_CHECKS = [
    ("WIZARD", 1, Spells.MagicMissile),
    ("WIZARD", 3, Spells.Fireball),
    ("WIZARD", 9, Spells.Wish),
    ("SORCERER", 3, Spells.Fireball),
    ("SORCERER", 4, Spells.Polymorph),
    ("CLERIC", 1, Spells.CureWounds),
    ("CLERIC", 1, Spells.Bless),
    ("CLERIC", 2, Spells.SpiritualWeapon),
    ("BARD", 0, Spells.ViciousMockery),
    ("DRUID", 1, Spells.Goodberry),
    ("DRUID", 2, Spells.Moonbeam),
    ("RANGER", 1, Spells.HuntersMark),
    ("WARLOCK", 0, Spells.EldritchBlast),
    ("WARLOCK", 3, Spells.Counterspell),
]

# ---------------------------------------------------------------------------
# Data-integrity checks: every spell class's level and class list against the
# raw JSON it was converted from. The lists read these rules, so a spell is
# on Lists.WIZARD[3] exactly when its JSON says it's a level 3 Wizard spell.
# ---------------------------------------------------------------------------


class TestSpellListDataIntegrity:
    def test_every_spell_class_exists_in_spell_json_sources(self):
        """Every spell class names a real spell in one of the raw compendium
        JSON files (catches typos and renamed/removed spells)."""
        data = _raw_spell_data()
        missing = [
            spell.rules.name
            for spell in ClassSpell.all_classes()
            if spell.rules.name not in data
        ]
        assert missing == []

    def test_level_matches_spell_json_level(self):
        data = _raw_spell_data()
        mismatches = [
            (spell.rules.name, data[spell.rules.name].get("level"), spell.rules.level)
            for spell in ClassSpell.all_classes()
            if spell.rules.name in data
            and data[spell.rules.name].get("level") != spell.rules.level
        ]
        assert mismatches == []

    def test_class_lists_match_spell_json_classes(self):
        """The classes whose lists a spell is on are the ones its raw JSON
        names. "Wizard (Dunamancy)" is a Wizard spell with a note (DI-063)."""
        data = _raw_spell_data()
        mismatches = []
        for spell in ClassSpell.all_classes():
            record = data.get(spell.rules.name)
            if record is None or not record.get("classes"):
                continue
            expected = {c.split(" (")[0] for c in record["classes"]}
            actual = {c.value for c in spell.rules.classes}
            if expected != actual:
                mismatches.append((spell.rules.name, sorted(expected), sorted(actual)))
        assert mismatches == []


class TestSpellListSpotChecks:
    @pytest.mark.parametrize(
        "list_name,level,spell",
        SPOT_CHECKS,
        ids=[f"{n}-{lv}-{s.__name__}" for n, lv, s in SPOT_CHECKS],
    )
    def test_spell_is_in_its_correct_level_list_and_no_other(
        self, list_name, level, spell
    ):
        class_list = getattr(lists, list_name)
        assert spell in class_list[level]
        assert spell in set(class_list[level])
        for other in range(0, 10):
            if other != level:
                assert (
                    spell not in class_list[other]
                ), f"{spell.rules.name} incorrectly also listed at level {other}"
