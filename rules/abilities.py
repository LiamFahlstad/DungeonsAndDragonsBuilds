from enum import Enum


class Ability(str, Enum):
    STRENGTH = "Strength"
    DEXTERITY = "Dexterity"
    CONSTITUTION = "Constitution"
    INTELLIGENCE = "Intelligence"
    WISDOM = "Wisdom"
    CHARISMA = "Charisma"

    @property
    def short_name(self) -> str:
        short_names = {
            Ability.STRENGTH: "STR",
            Ability.DEXTERITY: "DEX",
            Ability.CONSTITUTION: "CON",
            Ability.INTELLIGENCE: "INT",
            Ability.WISDOM: "WIS",
            Ability.CHARISMA: "CHA",
        }
        return short_names[self]

    @classmethod
    def from_short_name(cls, short_name: str) -> "Ability":
        """The ability whose short name ("WIS") `short_name` is; ValueError
        for any other text."""
        for ability in cls:
            if ability.short_name == short_name:
                return ability
        known = ", ".join(ability.short_name for ability in cls)
        raise ValueError(f"{short_name!r} is not an ability's short name ({known})")


class Skill(str, Enum):
    ACROBATICS = "Acrobatics"  # Dexterity
    ANIMAL_HANDLING = "Animal Handling"  # Wisdom
    ARCANA = "Arcana"  # Intelligence
    ATHLETICS = "Athletics"  # Strength
    DECEPTION = "Deception"  # Charisma
    HISTORY = "History"  # Intelligence
    INSIGHT = "Insight"  # Wisdom
    INTIMIDATION = "Intimidation"  # Charisma
    INVESTIGATION = "Investigation"  # Intelligence
    MEDICINE = "Medicine"  # Wisdom
    NATURE = "Nature"  # Intelligence
    PERCEPTION = "Perception"  # Wisdom
    PERFORMANCE = "Performance"  # Charisma
    PERSUASION = "Persuasion"  # Charisma
    RELIGION = "Religion"  # Intelligence
    SLEIGHT_OF_HAND = "Sleight of Hand"  # Dexterity
    STEALTH = "Stealth"  # Dexterity
    SURVIVAL = "Survival"  # Wisdom

    @staticmethod
    def list_sorted() -> list["Skill"]:
        return sorted(Skill, key=lambda skill: skill.value)


class HomeBrewSkill(str, Enum):
    ACROBATICS = "Acrobatics"  # Dexterity
    SPIRIT = "Spirit"  # Wisdom
    ARCANA = "Arcana"  # Intelligence
    ATHLETICS = "Athletics"  # Strength
    DECEPTION = "Deception"  # Charisma
    LORE = "Lore"  # Intelligence
    INSIGHT = "Insight"  # Wisdom
    INTIMIDATION = "Intimidation"  # Charisma
    INVESTIGATION = "Investigation"  # Intelligence
    MEDICINE = "Medicine"  # Wisdom
    NATURE = "Nature"  # Intelligence
    PERCEPTION = "Perception"  # Wisdom
    PERFORMANCE = "Performance"  # Charisma
    PERSUASION = "Persuasion"  # Charisma
    SLEIGHT_OF_HAND = "Sleight of Hand"  # Dexterity
    STEALTH = "Stealth"  # Dexterity

    @staticmethod
    def list_sorted() -> list["HomeBrewSkill"]:
        return sorted(HomeBrewSkill, key=lambda skill: skill.value)


class SkillConfig(str, Enum):
    DEFAULT = "Default"
    HOMEBREW = "Homebrew"

    @staticmethod
    def map_homebrew_to_default(skill: HomeBrewSkill) -> list[Skill]:
        default_mapping = {
            HomeBrewSkill.ACROBATICS: [Skill.ACROBATICS],
            HomeBrewSkill.SPIRIT: [Skill.ANIMAL_HANDLING],
            HomeBrewSkill.ARCANA: [Skill.ARCANA],
            HomeBrewSkill.ATHLETICS: [Skill.ATHLETICS],
            HomeBrewSkill.DECEPTION: [Skill.DECEPTION],
            HomeBrewSkill.LORE: [Skill.HISTORY, Skill.RELIGION],
            HomeBrewSkill.INSIGHT: [Skill.INSIGHT],
            HomeBrewSkill.INTIMIDATION: [Skill.INTIMIDATION],
            HomeBrewSkill.INVESTIGATION: [Skill.INVESTIGATION],
            HomeBrewSkill.MEDICINE: [Skill.MEDICINE],
            HomeBrewSkill.NATURE: [Skill.NATURE, Skill.SURVIVAL],
            HomeBrewSkill.PERCEPTION: [Skill.PERCEPTION],
            HomeBrewSkill.PERFORMANCE: [Skill.PERFORMANCE],
            HomeBrewSkill.PERSUASION: [Skill.PERSUASION],
            HomeBrewSkill.SLEIGHT_OF_HAND: [Skill.SLEIGHT_OF_HAND],
            HomeBrewSkill.STEALTH: [Skill.STEALTH],
        }
        return default_mapping[skill]
