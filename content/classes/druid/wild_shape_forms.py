"""Wild Shape's forms as a druid wears them, and the rules a subclass can
change about them.

A subclass that makes the forms stronger (Circle of the Moon's Circle Forms)
grants a WildShapeBoost. Wild Shape finds it on the character and asks it, so
the Druid's own modules never name a subclass (a class's modules never import
its subclasses: Notes/done/folder-structure-plan.md)."""

from rules.classes import CharacterClass
from engine.features.feature import Feature
from engine.features.feature_text import StatBlock
from engine.creatures.combatants import CreatureForm, ExtendedCombatantData
from engine.character.view import CharacterView


class WildShapeBoost(Feature):
    """A feature that changes what Wild Shape's forms give: their Temporary
    Hit Points, Armor Class and highest Challenge Rating. Each method says
    the boosted rule; Wild Shape's own rule applies without one."""

    def temp_hp(self, character: CharacterView) -> int:
        """The Temporary Hit Points gained on assuming a form."""
        raise NotImplementedError

    def temp_hp_formula(self) -> str:
        """temp_hp as a formula for the sheet ("+ 3 × Druid level ...")."""
        raise NotImplementedError

    def armor_class(self, character: CharacterView) -> int:
        """The form's AC, used when it's higher than the Beast's own."""
        raise NotImplementedError

    def armor_class_note(self) -> str:
        """Why the form has that AC, shown beside it."""
        raise NotImplementedError

    def max_challenge_rating(self) -> str:
        """The highest Challenge Rating of a form, as a formula."""
        raise NotImplementedError


def _boost(character: CharacterView) -> WildShapeBoost | None:
    boosts = character.get_features_by_type(WildShapeBoost)
    return boosts[0] if boosts else None


def wild_shape_temp_hp_formula(character: CharacterView) -> str:
    """Temporary Hit Points gained on assuming a form, as a formula."""
    boost = _boost(character)
    return boost.temp_hp_formula() if boost is not None else "+ Druid level"


def wild_shape_temp_hp(character: CharacterView) -> int:
    """The Temporary Hit Points wild_shape_temp_hp_formula gives, as a number."""
    boost = _boost(character)
    if boost is not None:
        return boost.temp_hp(character)
    return character.get_class_level(CharacterClass.DRUID)


def wild_shape_max_challenge_rating(character: CharacterView) -> str:
    """The highest Challenge Rating of a form, as a formula."""
    boost = _boost(character)
    if boost is not None:
        return boost.max_challenge_rating()
    return "1/4, rising to 1/2 at Druid level 4 and 1 at Druid level 8"


def wild_shape_form(
    monster_cls: CreatureForm,
    character: CharacterView,
) -> ExtendedCombatantData:
    """The Beast's stat block as character wears it: with a boost's AC when
    that's higher."""
    monster = monster_cls()
    boost = _boost(character)
    if boost is not None and boost.armor_class(character) > monster.ac:
        monster.ac = boost.armor_class(character)
        monster.ac_note = boost.armor_class_note()
    return monster


def wild_shape_stat_block(
    monster_cls: CreatureForm,
    character: CharacterView,
) -> StatBlock:
    """The form's stat block as the sheet shows it: the druid keeps their own
    mental abilities, and gains the form's Temporary Hit Points."""
    return StatBlock(
        wild_shape_form(monster_cls, character),
        retain_mental_abilities=True,
        temp_hp_text=wild_shape_temp_hp_formula(character),
    )
