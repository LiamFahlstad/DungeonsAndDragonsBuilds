"""2014 subclasses checked together (content/classes/<class>/subclasses_2014/).
One subclass's own tests are in tests/content/classes/<class>/subclasses_2014/.

House rules (2024 engine running 2014 content):
  - Every subclass starts at level 3 (ClassBuilder.SubclassLevel3), even where
    the 2014 rules grant it at 1st (Cleric, Sorcerer, Warlock) or 2nd (Wizard,
    Druid) level. See TestSubclassesStartAtLevel3.
  - A 2014 subclass that was reprinted in 2024 (including renames, e.g.
    Evocation -> Evoker) is deleted; only the 2024 version exists."""

import pytest
from content.classes.cleric.subclasses_2014.cleric_forge import ClericForgeLevel3
from content.classes.druid.subclasses_2014.druid_dreams import DruidDreamsLevel3
from content.classes.cleric.subclasses_2014 import cleric_forge
from content.classes.druid.subclasses_2014 import druid_dreams
from content.classes.warlock.subclasses_2014.warlock_hexblade import (
    WarlockHexbladeLevel3,
)
from content.classes.wizard.subclasses_2014.wizard_order_of_scribes import (
    WizardOrderOfScribesLevel3,
)
from content.classes.warlock.subclasses_2014 import warlock_hexblade
from content.classes.wizard.subclasses_2014 import wizard_order_of_scribes
from rules.classes import CharacterClass
from tests._grants import features_at

# ── Subclass-selection level: always 3 (house rule) ─────────────────────────


class TestSubclassesStartAtLevel3:
    """2024 engine house rule: every 2014 subclass is gained at class level 3,
    including the classes whose 2014 rules grant it earlier (Cleric, Sorcerer,
    Warlock at 1st; Wizard, Druid at 2nd)."""

    @pytest.mark.parametrize(
        "level_features, character_class, feature_type",
        [
            (
                ClericForgeLevel3,
                CharacterClass.CLERIC,
                cleric_forge.BonusProficiencies,
            ),
            (
                WarlockHexbladeLevel3,
                CharacterClass.WARLOCK,
                warlock_hexblade.HexbladesCurse,
            ),
            (
                WizardOrderOfScribesLevel3,
                CharacterClass.WIZARD,
                wizard_order_of_scribes.WizardlyQuill,
            ),
            (
                DruidDreamsLevel3,
                CharacterClass.DRUID,
                druid_dreams.BalmOfTheSummerCourt,
            ),
        ],
    )
    def test_first_subclass_feature_arrives_at_level_3(
        self, level_features, character_class, feature_type
    ):
        for early_level in (1, 2):
            data = features_at(level_features, character_class, early_level)
            assert not data.get_features_by_type(feature_type)
        data = features_at(level_features, character_class, 3)
        assert data.get_features_by_type(feature_type)
