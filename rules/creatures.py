from enum import Enum


class CreatureSize(str, Enum):
    TINY = "Tiny"
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"
    HUGE = "Huge"
    GARGANTUAN = "Gargantuan"


class Language(str, Enum):
    COMMON = "Common"
    COMMON_SIGN_LANGUAGE = "Common Sign Language"
    DRACONIC = "Draconic"
    DWARVISH = "Dwarvish"
    ELVISH = "Elvish"
    GIANT = "Giant"
    GNOMISH = "Gnomish"
    GOBLIN = "Goblin"
    HALFLING = "Halfling"
    ORC = "Orc"
    ABYSSAL = "Abyssal"
    CELESTIAL = "Celestial"
    DEEP_SPEECH = "Deep Speech"
    INFERNAL = "Infernal"
    PRIMORDIAL = "Primordial"
    SYLVAN = "Sylvan"
    UNDERCOMMON = "Undercommon"
    DRUIDIC = "Druidic"
    THIEVES_CANT = "Thieves' Cant"

    @staticmethod
    def list_sorted() -> list["Language"]:
        return sorted(Language, key=lambda language: language.value)


class Sense(str, Enum):
    DARKVISION = "Darkvision"
    BLINDSIGHT = "Blindsight"
    TREMORSENSE = "Tremorsense"
    TRUESIGHT = "Truesight"
