from rules.classes import DruidLandType, CharacterClass
from rules.abilities import Ability
from rules.conditions import Condition
from rules.damage import DamageType
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.combat_effect import (
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    CombatTargets,
    EffectRoll,
)
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureDice,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import ConditionImmunity, DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.druid.druid import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidLandType, DruidSubclass
from rules.abilities import Skill
from content.classes.druid import druid_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellClass, SpellPick

_LAND_TYPE_RESISTANCE: dict[DruidLandType, str] = {
    DruidLandType.ARID: "Fire",
    DruidLandType.POLAR: "Cold",
    DruidLandType.TEMPERATE: "Lightning",
    DruidLandType.TROPICAL: "Poison",
}


class CircleOfTheLandSpells(Feature):
    def __init__(self, land_type: DruidLandType):
        super().__init__(
            name="Circle of the Land Spells", origin="Circle of the Land Druid Level 3"
        )
        self.land_type = land_type

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Whenever you finish a Long Rest, choose one type of land. You have its spells for your Druid level and lower prepared."
            ),
            Facts((("Current choice", f"{self.land_type.value} land"),)),
            Table(
                ("Land", "Druid level 3", "5", "7", "9"),
                (
                    (
                        "Arid",
                        "Blur, Burning Hands, Fire Bolt",
                        "Fireball",
                        "Blight",
                        "Wall of Stone",
                    ),
                    (
                        "Polar",
                        "Fog Cloud, Hold Person, Ray of Frost",
                        "Sleet Storm",
                        "Ice Storm",
                        "Cone of Cold",
                    ),
                    (
                        "Temperate",
                        "Misty Step, Shocking Grasp, Sleep",
                        "Lightning Bolt",
                        "Freedom of Movement",
                        "Tree Stride",
                    ),
                    (
                        "Tropical",
                        "Acid Splash, Ray of Sickness, Web",
                        "Stinking Cloud",
                        "Polymorph",
                        "Insect Plague",
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Whenever you finish a Long Rest, choose one type of land: arid, polar, temperate, or tropical. Consult the table below that corresponds to the chosen type; you have the spells listed for your Druid level and lower prepared.\n"
            f"You have chosen the {self.land_type.value} land."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


LANDS_AID_DICE = FeatureDice(
    "Land's Aid",
    (
        (3, "2d6"),
        (10, "3d6"),
        (14, "4d6"),
    ),
    CharacterClass.DRUID,
    note="Necrotic damage and healing",
)


class LandsAid(Feature):
    def __init__(self):
        super().__init__(
            name="Land's Aid",
            origin="Circle of the Land Druid Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="60 Feet (10-Foot-Radius Sphere)"
            ),
            usage_tags=["damage", "heal"],
            dice=LANDS_AID_DICE,
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The damage and healing dice are in the panel below.
        return [
            Paragraph(
                "Flowers and thorns bloom for a moment, harming foes and mending an ally."
            ),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "One use of Wild Shape"),
                    ("Range", "A point within 60 feet"),
                    ("Area", "10-foot-radius Sphere centered on that point"),
                    ("Target", "Each creature of your choice in the Sphere"),
                    (
                        "Save",
                        f"Constitution save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                    ),
                    ("Failed", "Land's Aid dice (see Dice below) Necrotic damage"),
                    ("Succeeded", "Half damage"),
                    (
                        "Heal",
                        "One creature of your choice in the area regains Land's Aid dice (see Dice below) Hit Points",
                    ),
                )
            ),
        ]

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Magic action, you can expend a use of your Wild Shape and choose a point within 60 feet of yourself. Vitality-giving flowers and life-draining thorns appear for a moment in a 10-foot-radius Sphere centered on that point. Each creature of your choice in the Sphere must make a Constitution saving throw against your spell save DC, taking 2d6 Necrotic damage on a failed save or half as much damage on a successful one. One creature of your choice in that area regains 2d6 Hit Points.\n"
            "The damage and healing increase by 1d6 when you reach Druid levels 10 (3d6) and 14 (4d6)."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Wild Shape (its parent) with its own Magic action: the
        # thorns, then the flowers healing one creature of your choice in
        # the Sphere, part of the same action (picked after, by hand: one
        # creature, not each one the thorns hit).
        dice = LANDS_AID_DICE.at(character)
        return [
            CombatEffect(
                name="Land's Aid: thorns",
                roll=EffectRoll.SAVE,
                save_ability=Ability.CONSTITUTION,
                half_on_success=True,
                damage=(CombatDamage(dice, DamageType.NECROTIC),),
                area=CombatArea(CombatAreaShape.SPHERE, 10, point_within_ft=60),
                notes=("Each creature of your choice in the Sphere.",),
            ),
            CombatEffect(
                name="Land's Aid: flowers",
                healing=CombatHitPoints(dice),
                targets=CombatTargets(1),
                action_type=ActionType.NO_ACTION,
                spends_use=False,
                notes=(
                    "Right after the thorns: one creature of your choice in the"
                    " Sphere.",
                ),
            ),
        ]


class NaturalRecovery(Feature):
    def __init__(self):
        super().__init__(
            name="Natural Recovery", origin="Circle of the Land Druid Level 6"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Free spell",
                        "Cast one level 1+ spell prepared from your Circle Spells without a spell slot. Once per Long Rest.",
                    ),
                    (
                        "Recover slots",
                        "When you finish a Short Rest, recover expended spell slots with a combined level up to half your Druid level (round up), none level 6+. Once per Long Rest.",
                    ),
                    (
                        "Example",
                        "A level 6 Druid recovers one level 3 slot, a level 2 and a level 1 slot, or three level 1 slots",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can cast one of the level 1+ spells that you have prepared from your Circle Spells feature without expending a spell slot, and you must finish a Long Rest before you do so again.\n"
            "In addition, when you finish a Short Rest, you can choose expended spell slots to recover. The spell slots can have a combined level that is equal to or less than half your Druid level (round up), and none of them can be level 6+. For example, if you're a level 6 Druid, you can recover up to three levels' worth of spell slots. You can recover a level 3 spell slot, a level 2 and a level 1 spell slot, or three level 1 spell slots. Once you recover spell slots with this feature, you can't do so again until you finish a Long Rest."
        )
        return description


class NaturesWard(Feature):
    def __init__(self, land_type: DruidLandType):
        super().__init__(
            name="Nature's Ward",
            origin="Circle of the Land Druid Level 10",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self.land_type = land_type
        self._condition_immunity = ConditionImmunity(Condition.POISONED)
        self._resistance = DamageResistance(
            DamageType(_LAND_TYPE_RESISTANCE[self.land_type])
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._condition_immunity.apply(ledger_writer)
        self._resistance.apply(ledger_writer)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Immunity", "The Poisoned condition"),
                    (
                        "Resistance",
                        f"{_LAND_TYPE_RESISTANCE[self.land_type]} damage, from your {self.land_type.value} land choice in Circle of the Land Spells",
                    ),
                )
            ),
            Table(
                ("Land", "Resistance"),
                (
                    ("Arid", "Fire"),
                    ("Polar", "Cold"),
                    ("Temperate", "Lightning"),
                    ("Tropical", "Poison"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        resistance = _LAND_TYPE_RESISTANCE[self.land_type]
        description = (
            f"You are immune to the Poisoned condition, and you have Resistance to {resistance} damage, "
            f"the damage type associated with your {self.land_type.value} land choice in the Circle Spells feature."
        )
        return description


class NaturesSanctuary(Feature):
    def __init__(self):
        super().__init__(
            name="Nature's Sanctuary",
            origin="Circle of the Land Druid Level 14",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Incapacitated"
                ),
                range="120 Feet (15-Foot Cube)",
            ),
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Raise spectral trees and vines that shelter you and your allies."
            ),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "One use of Wild Shape"),
                    ("Area", "A 15-foot Cube on the ground within 120 feet"),
                    (
                        "Duration",
                        "1 minute, or until you have the Incapacitated condition or die",
                    ),
                    (
                        "Effect",
                        "You and your allies have Half Cover in the area, and your allies gain your Nature's Ward Resistance while there",
                    ),
                    (
                        "Move",
                        "Bonus Action: move the Cube up to 60 feet, to ground within 120 feet of you",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Magic action, you can expend a use of your Wild Shape and cause spectral trees and vines to appear in a 15-foot Cube on the ground within 120 feet of yourself. They last there for 1 minute or until you have the Incapacitated condition or die. You and your allies have Half Cover while in that area, and your allies gain the current Resistance of your Nature's Ward while there.\n"
            "As a Bonus Action, you can move the Cube up to 60 feet to ground within 120 feet of yourself."
        )
        return description


# Circle Spells granted by the Circle of the Land Spells feature, keyed by chosen
# land type and the Druid level at which they are gained (3, 5, 7, and 9).
_LEVEL_3_CIRCLE_SPELLS: dict[DruidLandType, list[SpellClass]] = {
    DruidLandType.ARID: [
        Spells.FireBolt,
        Spells.BurningHands,
        Spells.Blur,
    ],
    DruidLandType.POLAR: [
        Spells.RayOfFrost,
        Spells.FogCloud,
        Spells.HoldPerson,
    ],
    DruidLandType.TEMPERATE: [
        Spells.ShockingGrasp,
        Spells.Sleep,
        Spells.MistyStep,
    ],
    DruidLandType.TROPICAL: [
        Spells.AcidSplash,
        Spells.RayOfSickness,
        Spells.Web,
    ],
}

_LEVEL_5_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.Fireball,
    DruidLandType.POLAR: Spells.SleetStorm,
    DruidLandType.TEMPERATE: Spells.LightningBolt,
    DruidLandType.TROPICAL: Spells.StinkingCloud,
}

_LEVEL_7_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.Blight,
    DruidLandType.POLAR: Spells.IceStorm,
    DruidLandType.TEMPERATE: Spells.FreedomOfMovement,
    DruidLandType.TROPICAL: Spells.Polymorph,
}

_LEVEL_9_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.WallOfStone,
    DruidLandType.POLAR: Spells.ConeOfCold,
    DruidLandType.TEMPERATE: Spells.TreeStride,
    DruidLandType.TROPICAL: Spells.InsectPlague,
}


@attr.dataclass
class DruidLandLevel3(class_builder.SubclassLevel3):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CircleOfTheLandSpells(land_type=self.land_type))
        data.add_feature(LandsAid(), extends=druid_features.WildShape)
        for spell in _LEVEL_3_CIRCLE_SPELLS[self.land_type]:
            data.add_spell(spell, source="Circle of the Land Spells table")


@attr.dataclass
class DruidLandLevel5(class_builder.SubclassLevel5):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_5_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(NaturalRecovery())


@attr.dataclass
class DruidLandLevel7(class_builder.SubclassLevel7):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_7_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel9(class_builder.SubclassLevel9):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_9_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel10(class_builder.SubclassLevel10):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(NaturesWard(land_type=self.land_type))


@attr.dataclass
class DruidLandLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(NaturesSanctuary(), extends=druid_features.WildShape)


class DruidLandCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.LAND.value,
            skills=skills,
        )


class DruidLandMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.LAND.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=DruidSubclass.LAND,
    character_class=CharacterClass.DRUID,
    args_class=DruidLandCustomStarterClassArgs,
    levels={
        3: DruidLandLevel3,
        5: DruidLandLevel5,
        6: DruidLandLevel6,
        7: DruidLandLevel7,
        9: DruidLandLevel9,
        10: DruidLandLevel10,
        14: DruidLandLevel14,
    },
)
