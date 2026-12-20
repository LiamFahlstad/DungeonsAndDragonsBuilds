"""Features and level builders of the subclass in
content/classes/paladin/subclasses/paladin_genies.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from rules.abilities import Skill
from rules.armor import ArmorType
from content.classes.paladin.subclasses import paladin_genies
from content.items import armor
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    def test_genies_splendor_unarmored_defense_keeps_shield(self, make_character):
        # "...your base Armor Class equals 10 plus your Dexterity and Charisma
        # modifiers. You can use a Shield and still gain this benefit."
        character = apply_features(
            make_character(
                dexterity=14, charisma=16, armor_training=[ArmorType.SHIELD]
            ),
            [paladin_genies.GeniesSplendor(Skill.PERSUASION)],
            [armor.ShieldArmor()],
        )
        assert character.calculate_armor_class() == 10 + 2 + 3 + 2

    def test_genies_splendor_grants_the_chosen_skill(self, make_character):
        # "You also gain proficiency in one of the following skills of your
        # choice: Acrobatics, Intimidation, Performance, or Persuasion."
        character = apply_features(
            make_character(),
            [paladin_genies.GeniesSplendor(Skill.INTIMIDATION)],
        )
        assert character.is_proficient_in_skill(Skill.INTIMIDATION)
