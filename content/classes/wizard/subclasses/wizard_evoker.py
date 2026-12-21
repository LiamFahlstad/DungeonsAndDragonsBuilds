from engine.features.combat_adjustments import (
    Adjustment,
    AddToOneDamageRoll,
    Applies,
    Spells,
)
from rules.classes import CharacterClass
from engine.spells.spell_enums import School
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import Feature, FeatureTarget
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.wizard.wizard import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass
from rules.abilities import Skill
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


class EvocationSavant(Feature):
    def __init__(self):
        super().__init__(name="Evocation Savant", origin="Evoker Wizard Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Add Evocation spells to your spellbook for free."),
            Facts(
                (
                    (
                        "Now",
                        "Two Wizard Evocation spells, each no higher than level 2",
                    ),
                    (
                        "New spell slot levels",
                        "Whenever you gain access to a new level of spell slots in this class, one Wizard Evocation spell of a level you have slots for",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Choose two Wizard spells from the Evocation school, each of which must be no higher than level 2, and add them to your spellbook for free.\n"
            "In addition, whenever you gain access to a new level of spell slots in this class, you can add one Wizard spell from the Evocation school to your spellbook for free. The chosen spell must be of a level for which you have spell slots."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Spells for the spellbook, in the picker as spells.
        return []


class PotentCantrip(Feature):
    def __init__(self):
        super().__init__(
            name="Potent Cantrip", origin="Evoker Wizard Level 3", usage_tags=["damage"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You cast a cantrip at a creature, and miss with the attack roll or it succeeds on its save",
                    ),
                    (
                        "Effect",
                        "It takes half the cantrip's damage (if any), but no additional effect",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your damaging cantrips affect even creatures that avoid the brunt of the effect. When you cast a cantrip at a creature and you miss with the attack roll or the target succeeds on a saving throw against the cantrip, the target takes half the cantrip's damage (if any) but suffers no additional effect from the cantrip."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SculptSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Sculpt Spells", origin="Evoker Wizard Level 6", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Create pockets of relative safety within your evocations."),
            Facts(
                (
                    (
                        "Trigger",
                        "You cast an Evocation spell that affects other creatures you can see",
                    ),
                    ("Protected", "1 + the spell's level of them, your choice"),
                    (
                        "Effect",
                        "They automatically succeed on their saves, and take no damage where they'd take half on a success",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can create pockets of relative safety within the effects of your evocations. When you cast an Evocation spell that affects other creatures that you can see, you can choose a number of them equal to 1 plus the spell's level. The chosen creatures automatically succeed on their saving throws against the spell, and they take no damage if they would normally take half damage on a successful save."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class EmpoweredEvocation(Feature):
    def __init__(self):
        super().__init__(
            name="Empowered Evocation",
            origin="Evoker Wizard Level 10",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Applies to", "Wizard spells from the Evocation school"),
                    (
                        "Effect",
                        "Add your Intelligence modifier to one damage roll of the spell",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you cast a Wizard spell from the Evocation school, you can add your Intelligence modifier to one damage roll of that spell."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It changes the damage of the Evocation spells it applies to.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # "Whenever you cast a Wizard spell from the Evocation school": the
        # casting, not a later turn's row of the spell, and one damage roll.
        evocation = Spells(school=School.EVOCATION, on_list=CharacterClass.WIZARD)
        bonus = AddToOneDamageRoll(character.get_intelligence_modifier())
        return (Adjustment(Applies(spells=evocation), (bonus,)),)


class Overchannel(Feature):
    def __init__(self):
        super().__init__(
            name="Overchannel", origin="Evoker Wizard Level 14", usage_tags=["damage"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You cast a Wizard spell with a level 1-5 spell slot that deals damage",
                    ),
                    ("Effect", "It deals maximum damage on the turn you cast it"),
                    ("First use", "No drawback"),
                    (
                        "Each later use before a Long Rest",
                        "Take 2d12 Necrotic damage per slot level right after casting (ignores Resistance and Immunity); +1d12 per level each further use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can increase the power of your spells. When you cast a Wizard spell with a spell slot of levels 1-5 that deals damage, you can deal maximum damage with that spell on the turn you cast it.\n"
            "The first time you do so, you suffer no adverse effect. If you use this feature again before you finish a Long Rest, you take 2d12 Necrotic damage for each level of the spell slot immediately after you cast it. This damage ignores Resistance and Immunity.\n"
            "Each time you use this feature again before finishing a Long Rest, the Necrotic damage per spell level increases by 1d12."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class EvokerWizardLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EvocationSavant())
        data.add_feature(PotentCantrip())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel5(class_builder.SubclassLevel5):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SculptSpells())


@attr.dataclass
class EvokerWizardLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel9(class_builder.SubclassLevel9):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EmpoweredEvocation())


@attr.dataclass
class EvokerWizardLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Overchannel())


@attr.dataclass
class EvokerWizardLevel15(class_builder.SubclassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel17(class_builder.SubclassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD_EVOCATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class EvokerWizardCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.EVOKER.value,
            skills=skills,
        )


class EvokerWizardMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.EVOKER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WizardSubclass.EVOKER,
    character_class=CharacterClass.WIZARD,
    args_class=EvokerWizardCustomStarterClassArgs,
    levels={
        3: EvokerWizardLevel3,
        5: EvokerWizardLevel5,
        6: EvokerWizardLevel6,
        7: EvokerWizardLevel7,
        9: EvokerWizardLevel9,
        10: EvokerWizardLevel10,
        11: EvokerWizardLevel11,
        13: EvokerWizardLevel13,
        14: EvokerWizardLevel14,
        15: EvokerWizardLevel15,
        17: EvokerWizardLevel17,
    },
)
