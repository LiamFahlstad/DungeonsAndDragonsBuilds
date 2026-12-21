from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula, Option
from rules.abilities import Ability
from content.classes.third_caster_spellcasting import spellcasting_table
from combat_effects.combat_effect import CombatEffect
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.rogue.rogue import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass, CharacterClass
from rules.abilities import Skill
from content.classes import spell_slots
from content.classes.rogue import rogue_features
from engine.character.character_sources import SpellSource
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick


class Spellcasting(Feature):
    def __init__(self):
        super().__init__(name="Spellcasting", origin="Arcane Trickster Rogue Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You cast Wizard spells, with Intelligence as your spellcasting ability."
            ),
            Facts(
                (
                    ("Save DC", dc_formula(Ability.INTELLIGENCE)),
                    ("Spell attack", "Intelligence modifier + Proficiency Bonus"),
                    ("Focus", "An Arcane Focus"),
                    (
                        "Cantrips",
                        "Mage Hand and two other Wizard cantrips (Mind Sliver and Minor Illusion recommended); another at Rogue level 10. Whenever you gain a Rogue level, replace one other than Mage Hand.",
                    ),
                    (
                        "Prepared spells",
                        "As many as the table shows, of levels you have slots for, from the Wizard list. Start with three level 1 spells (Charm Person, Disguise Self and Fog Cloud recommended). Whenever you gain a Rogue level, replace one.",
                    ),
                    (
                        "Spell slots",
                        "As the table below; regain all when you finish a Long Rest",
                    ),
                )
            ),
            Option("Arcane Trickster Spellcasting", (spellcasting_table("Rogue"),)),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have learned to cast spells. See chapter 7 for the rules on spellcasting. The information below details how you use those rules as an Arcane Trickster.\n"
            "Cantrips. You know three cantrips: Mage Hand and two other cantrips of your choice from the Wizard spell list (see that class's section for its list). Mind Sliver and Minor Illusion are recommended.\n"
            "Whenever you gain a Rogue level, you can replace one of your cantrips, except Mage Hand, with another Wizard cantrip of your choice.\n"
            "When you reach Rogue level 10, you learn another Wizard cantrip of your choice.\n"
            "Spell Slots. The Arcane Trickster Spellcasting table shows how many spell slots you have to cast your level 1+ spells. You regain all expended spell slots when you finish a Long Rest.\n"
            "Prepared Spells of Level 1+. You prepare a list of the level 1+ spells that are available for you to cast with this feature. To start, choose three level 1 Wizard spells. Charm Person, Disguise Self and Fog Cloud are recommended.\n"
            "The number of spells on your list increases as you gain Rogue levels, as shown in the Prepared Spells column of the Arcane Trickster Spellcasting table. Whenever that number increases, choose additional Wizard spells until the number of spells on your list matches the number in the Arcane Trickster Spellcasting table. The chosen spells must be of a level for which you have spell slots. For example, if you're a level 7 Rogue, your list of prepared spells can include five Wizard spells of level 1 or 2 in any combination.\n"
            "Changing Your Prepared Spells. Whenever you gain a Rogue level, you can replace one spell on your list with another Wizard spell for which you have spell slots.\n"
            "Spellcasting Ability. Intelligence is your Spellcasting ability for your Wizard Spells.\n"
            "Spellcasting Focus. You can use an Arcane Focus as a Spellcasting Focus for your Wizard Spells."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


class MageHandLegerdemain(Feature):
    def __init__(self):
        super().__init__(
            name="Mage Hand Legerdemain",
            origin="Arcane Trickster Rogue Level 3",
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Casting",
                        "Cast Mage Hand as a Bonus Action, and you can make the hand Invisible",
                    ),
                    ("Control", "Move and use the hand as a Bonus Action"),
                    (
                        "Sleight of Hand",
                        "Make Dexterity (Sleight of Hand) checks through the hand",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you cast Mage Hand, you can cast it as a Bonus Action, and you can make the spectral hand Invisible. You can control the hand as a Bonus Action, and through it, you can make Dexterity (Sleight of Hand) checks."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It changes how Mage Hand is cast and used.
        return []


class MagicalAmbush(Feature):
    def __init__(self):
        super().__init__(
            name="Magical Ambush",
            origin="Arcane Trickster Rogue Level 9",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Requirement",
                        "You have the Invisible condition when you cast a spell on a creature",
                    ),
                    (
                        "Effect",
                        "It has Disadvantage on saving throws against the spell this turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "If you have the Invisible condition when you cast a spell on a creature, it has Disadvantage on any saving throw it makes against the spell on the same turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class VersatileTrickster(Feature):
    def __init__(self):
        super().__init__(
            name="Versatile Trickster",
            origin="Arcane Trickster Rogue Level 13",
            activation=FeatureActivation(range="5 Feet"),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Distract targets with your Mage Hand."),
            Facts(
                (
                    (
                        "Trigger",
                        "You use the Trip option of Cunning Strike on a creature",
                    ),
                    (
                        "Effect",
                        "Also use Trip on another creature within 5 feet of the spectral hand",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain the ability to distract targets with your Mage Hand. When you use the Trip option of your Cunning Strike on a creature, you can also use that option on another creature within 5 feet of the spectral hand."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SpellThief(Feature):
    def __init__(self):
        super().__init__(
            name="Spell Thief",
            origin="Arcane Trickster Rogue Level 17",
            activation=FeatureActivation(
                action_type=ActionType.REACTION,
                duration=FeatureDuration(8, TimeUnit.HOUR),
            ),
            usage_tags=["buff", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Steal the knowledge of a spell from another spellcaster."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "Immediately after a creature casts a spell that targets you or includes you in its area",
                    ),
                    (
                        "Save",
                        f"Intelligence save against your spell save DC ({dc_formula(Ability.INTELLIGENCE)})",
                    ),
                    (
                        "Failed",
                        "The spell's effect on you is negated. If it's level 1+ and a level you can cast (from any class's list), you have it prepared for 8 hours and the caster can't cast it for 8 hours.",
                    ),
                    ("Limit", "Once per Long Rest (after you steal a spell)"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to magically steal the knowledge of how to cast a spell from another spellcaster.\n"
            "Immediately after a creature casts a spell that targets you or includes you in its area of effect, you can take a Reaction to force the creature to make an Intelligence saving throw. The DC equals your spell save DC. On a failed save, you negate the spell's effect against you, and you steal the knowledge of the spell if it is at least level 1 and of a level you can cast (it doesn't need to be a Wizard spell). For the next 8 hours, you have the spell prepared. The creature can't cast it until 8 hours have passed.\n"
            "Once you steal a spell with this feature, you can't use this feature again until you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


@attr.dataclass
class RogueArcaneTricksterLevel3(class_builder.SubclassLevel3):
    cantrip_2: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_3: Annotated[SpellPick, lists.WIZARD[0]]
    spell_1: Annotated[SpellPick, lists.WIZARD[1]]
    spell_2: Annotated[SpellPick, lists.WIZARD[1]]
    spell_3: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Spellcasting())
        data.add_feature(MageHandLegerdemain())
        data.add_cantrip(Spells.MageHand)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel4(class_builder.SubclassLevel4):
    spell: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel8(class_builder.SubclassLevel8):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MagicalAmbush())


@attr.dataclass
class RogueArcaneTricksterLevel10(class_builder.SubclassLevel10):
    cantrip: Annotated[SpellPick, lists.WIZARD[0]]
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            VersatileTrickster(),
            extends=rogue_features.SneakAttack,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel14(class_builder.SubclassLevel14):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel16(class_builder.SubclassLevel16):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SpellThief())


@attr.dataclass
class RogueArcaneTricksterLevel19(class_builder.SubclassLevel19):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel20(class_builder.SubclassLevel20):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class RogueArcaneTricksterCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            skills=skills,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


class RogueArcaneTricksterMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            replace_spells=replace_spells,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass.ARCANE_TRICKSTER,
    character_class=CharacterClass.ROGUE,
    args_class=RogueArcaneTricksterCustomStarterClassArgs,
    levels={
        3: RogueArcaneTricksterLevel3,
        4: RogueArcaneTricksterLevel4,
        7: RogueArcaneTricksterLevel7,
        8: RogueArcaneTricksterLevel8,
        9: RogueArcaneTricksterLevel9,
        10: RogueArcaneTricksterLevel10,
        11: RogueArcaneTricksterLevel11,
        13: RogueArcaneTricksterLevel13,
        14: RogueArcaneTricksterLevel14,
        16: RogueArcaneTricksterLevel16,
        17: RogueArcaneTricksterLevel17,
        19: RogueArcaneTricksterLevel19,
        20: RogueArcaneTricksterLevel20,
    },
)
