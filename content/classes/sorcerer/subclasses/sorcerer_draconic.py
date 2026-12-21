from engine.features.combat_adjustments import (
    Adjustment,
    AddToOneDamageRoll,
    Applies,
    Spells as SpellFilter,
)
from rules.classes import CharacterClass
from rules.abilities import Ability
from rules.damage import DamageType
from combat_effects.combat_effect import CombatCondition, CombatDamage, CombatEffect
from combat_effects.modifiers import Movement
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import (
    DamageResistance,
    HitPointsBonus,
    MultiAbilityArmorClass,
)
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.sorcerer.sorcerer import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class DraconicSpells(Feature):
    def __init__(self):
        super().__init__(name="Draconic Spells", origin="Draconic Sorcerer Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Sorcerer level shown, you always have these spells prepared."
            ),
            Table(
                ("Sorcerer level", "Spells"),
                (
                    ("3", "Alter Self, Chromatic Orb, Command, Dragon's Breath"),
                    ("5", "Fear, Fly"),
                    ("7", "Arcane Eye, Charm Monster"),
                    ("9", "Legend Lore, Summon Dragon"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach a Sorcerer level specified in the Draconic Spells table, you thereafter always have the listed spells prepared.\n"
            "Draconic Spells\n"
            "Sorcerer Level	Spells\n"
            "3	Alter Self, Chromatic Orb, Command, Dragon's Breath\n"
            "5	Fear, Fly\n"
            "7	Arcane Eye, Charm Monster\n"
            "9	Legend Lore, Summon Dragon"
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


class DraconicResilience(Feature):
    def __init__(self):
        super().__init__(
            name="Draconic Resilience",
            origin="Draconic Sorcerer Level 3",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._ac = MultiAbilityArmorClass(10, [Ability.DEXTERITY, Ability.CHARISMA])

    def apply(self, ledger_writer: LedgerWriter):
        # +1 HP per Sorcerer level: a formula, since effects can't read levels.
        HitPointsBonus(
            lambda character: character.get_class_level(CharacterClass.SORCERER)
        ).apply(ledger_writer)
        self._ac.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your draconic gift manifests as physical traits."),
            Facts(
                (
                    (
                        "Hit Point maximum",
                        "+3 at Sorcerer level 3, and +1 for each Sorcerer level after",
                    ),
                    (
                        "Armor Class",
                        "10 + Dexterity modifier + Charisma modifier while you aren't wearing armor",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic in your body manifests physical traits of your draconic gift. Your Hit Point maximum increases by 3, and it increases by 1 whenever you gain another Sorcerer level.\n"
            "Parts of you are also covered by dragon-like scales. While you aren’t wearing armor, your base Armor Class equals 10 plus your Dexterity and Charisma modifiers."
        )
        return description


ELEMENTAL_AFFINITY_TYPES = [
    DamageType.ACID,
    DamageType.COLD,
    DamageType.FIRE,
    DamageType.LIGHTNING,
    DamageType.POISON,
]


class ElementalAffinity(Feature):
    def __init__(self, damage_type: DamageType):
        if damage_type not in ELEMENTAL_AFFINITY_TYPES:
            raise ValueError(
                f"Elemental Affinity must be Acid, Cold, Fire, Lightning, or Poison, not {damage_type}."
            )
        self.damage_type = damage_type
        super().__init__(
            name="Elemental Affinity",
            origin="Draconic Sorcerer Level 6",
            usage_tags=["buff", "damage"],
        )
        self._resistance = DamageResistance(damage_type)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Damage type",
                        f"{self.damage_type.value} (chosen from Acid, Cold, Fire, Lightning or Poison)",
                    ),
                    ("Resistance", f"{self.damage_type.value} damage"),
                    (
                        "Spells",
                        f"When you cast a spell that deals {self.damage_type.value} damage, add your Charisma modifier to one of its damage rolls",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            f"Your draconic magic has an affinity with a damage type associated with dragons. Choose one of those types: Acid, Cold, Fire, Lightning, or Poison. You chose {self.damage_type.value}.\n"
            "You have Resistance to that damage type, and when you cast a spell that deals damage of that type, you can add your Charisma modifier to one damage roll of that spell."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Resistance is on the sheet; it only changes spells' damage.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # Any spell that deals its type (or lets it be chosen), whatever class
        # casts it or a feature's free casting: the Charisma modifier, not the
        # spellcasting one. The casting itself, and one damage roll.
        types = (self.damage_type,)
        bonus = AddToOneDamageRoll(character.get_charisma_modifier(), types)
        return (Adjustment(Applies(spells=SpellFilter(), deals=types), (bonus,)),)


class DragonWings(Feature):
    def __init__(self):
        super().__init__(
            name="Dragon Wings",
            origin="Draconic Sorcerer Level 14",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
            ),
            usage_tags=["buff", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Duration",
                        "1 hour, or until you dismiss them (no action required)",
                    ),
                    ("Effect", "Draconic wings give you a Fly Speed of 60 feet"),
                    (
                        "Restore",
                        "Spend 3 Sorcery Points (no action required) to regain the use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can cause draconic wings to appear on your back. The wings last for 1 hour or until you dismiss them (no action required). For the duration, you have a Fly Speed of 60 feet.\n"
            "Once you use this feature, you can’t use it again until you finish a Long Rest unless you spend 3 Sorcery Points (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use, Bonus Action and hour; dismissed by taking the badge
        # off.
        return [
            CombatEffect(
                targets_self=True,
                conditions=(
                    CombatCondition("Dragon Wings", modifiers=(Movement(fly_ft=60),)),
                ),
                notes=(
                    "With no use left, you can spend 3 Sorcery Points (no"
                    " action required) to restore it.",
                ),
            )
        ]


class DragonCompanion(Feature):
    def __init__(self):
        super().__init__(name="Dragon Companion", origin="Draconic Sorcerer Level 18")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Spell", "Summon Dragon, without a Material component"),
                    (
                        "Free casting",
                        "Cast it once without a spell slot; regain this when you finish a Long Rest",
                    ),
                    (
                        "No Concentration",
                        "When you start casting it, you can drop its Concentration; its duration becomes 1 minute for that casting",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can cast Summon Dragon without a Material component. You can also cast it once without a spell slot, and you regain the ability to cast it in this way when you finish a Long Rest.\n"
            "Whenever you start casting the spell, you can modify it so that it doesn’t require Concentration. If you do so, the spell’s duration becomes 1 minute for that casting."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST


@attr.dataclass
class SorcererDraconicLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DraconicSpells())
        data.add_feature(DraconicResilience())
        data.add_spell(Spells.ChromaticOrb)
        data.add_spell(Spells.AlterSelf)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.DragonsBreath)


@attr.dataclass
class SorcererDraconicLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fear)
        data.add_spell(Spells.Fly)


@attr.dataclass
class SorcererDraconicLevel6(class_builder.SubclassLevel6):
    elemental_affinity: DamageType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ElementalAffinity(self.elemental_affinity))


@attr.dataclass
class SorcererDraconicLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.CharmMonster)


@attr.dataclass
class SorcererDraconicLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LegendLore)
        data.add_spell(Spells.SummonDragon)


@attr.dataclass
class SorcererDraconicLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DragonWings())


@attr.dataclass
class SorcererDraconicLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DragonCompanion())


class SorcererDraconicCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.DRACONIC.value,
            skills=skills,
        )


class SorcererDraconicMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.DRACONIC.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=SorcererSubclass.DRACONIC,
    character_class=CharacterClass.SORCERER,
    args_class=SorcererDraconicCustomStarterClassArgs,
    levels={
        3: SorcererDraconicLevel3,
        5: SorcererDraconicLevel5,
        6: SorcererDraconicLevel6,
        7: SorcererDraconicLevel7,
        9: SorcererDraconicLevel9,
        14: SorcererDraconicLevel14,
        18: SorcererDraconicLevel18,
    },
)
