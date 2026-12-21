from rules.abilities import Ability
from rules.damage import DamageType
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class FormOfDread(Feature):
    def __init__(self):
        super().__init__(
            name="Form of Dread",
            origin="Undead Patron Warlock Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["heal", "buff", "control"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Charisma modifier.",
            ),
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_charisma_modifier())

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Paragraph("Transform into an avatar of your patron's dreadful power."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Duration",
                        "1 minute; ends early if you're Incapacitated or end it (no action required)",
                    ),
                )
            ),
            Option(
                "While transformed",
                (
                    Facts(
                        (
                            (
                                "Facsimile of Life",
                                "When you transform, gain 1d10 + Warlock level Temporary Hit Points",
                            ),
                            (
                                "Fearless Form",
                                "Immunity to the Frightened condition; it ends on you when you transform",
                            ),
                            (
                                "Frightful Avatar",
                                f"Once per turn when you hit a creature with an attack roll, it makes a Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)}) or is Frightened until the end of your next turn",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you transform into an avatar of your patron's dreadful power, gaining the benefits below for 1 minute, until you have the Incapacitated condition, or until you end the form (no action required). You can transform a number of times equal to your Charisma modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.\n"
            "Facsimile of Life. You gain Temporary Hit Points equal to 1d10 plus your Warlock level.\n"
            "Fearless Form. You have Immunity to the Frightened condition. If you are Frightened when you transform, the condition immediately ends for you.\n"
            "Frightful Avatar. Once per turn, when you hit a creature with an attack roll, you can force it to make a Wisdom saving throw against your spell save DC. On a failed save, the target has the Frightened condition until the end of your next turn."
        )
        return description


class UndeadSpells(Feature):
    def __init__(self):
        super().__init__(name="Undead Spells", origin="Undead Patron Warlock Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Warlock level shown, you always have these spells prepared."
            ),
            Table(
                ("Warlock level", "Spells"),
                (
                    (
                        "3",
                        "Bane, Blindness/Deafness, Phantasmal Force, Ray of Sickness",
                    ),
                    ("5", "Speak with Dead, Summon Undead"),
                    ("7", "Greater Invisibility, Phantasmal Killer"),
                    ("9", "Antilife Shell, Cloudkill"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic of your patron ensures you always have certain spells ready; when you reach a Warlock level specified in the Undead Spells table, you thereafter always have the listed spells prepared.\n"
            "Undead Spells\n"
            "Warlock Level	Spells\n"
            "3	Bane, Blindness/Deafness, Phantasmal Force, Ray of Sickness\n"
            "5	Speak with Dead, Summon Undead\n"
            "7	Greater Invisibility, Phantasmal Killer\n"
            "9	Antilife Shell, Cloudkill"
        )
        return description


class GraveTouched(Feature):
    def __init__(self):
        super().__init__(
            name="Grave Touched",
            origin="Undead Patron Warlock Level 6",
            usage_tags=["damage", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Arcane Necrosis",
                        "Necrotic damage from your attacks, Warlock spells and Warlock features ignores Resistance. Once per turn, change a damaging spell's damage type to Necrotic.",
                    ),
                    (
                        "Dreaded Necrosis",
                        "Once per turn in Form of Dread, when an attack roll hits and deals Necrotic damage, roll one extra damage die",
                    ),
                    (
                        "Undead Endurance",
                        "No Exhaustion from dehydration, malnutrition or suffocation. You don't need sleep, and magic can't put you to sleep.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your patron's powers have a profound effect on your body and magic, granting you the following benefits.\n"
            "Arcane Necrosis. Necrotic damage from your attacks, Warlock spells, and Warlock features ignores Resistance to Necrotic damage. Once per turn when you cast a spell that deals damage, you can change that spell's damage type to Necrotic.\n"
            "Dreaded Necrosis. When you hit a creature with an attack roll and deal Necrotic damage while using your Form of Dread, you can roll one additional damage die when determining the Necrotic damage the target takes. You can use this benefit only once per turn.\n"
            "Undead Endurance. You don't gain Exhaustion levels from dehydration, malnutrition, or suffocation. In addition, you don't need to sleep, and magic can't put you to sleep."
        )
        return description


class NecroticHusk(Feature):
    def __init__(self):
        super().__init__(
            name="Necrotic Husk",
            origin="Undead Patron Warlock Level 10",
            activation=FeatureActivation(range="30 Feet", range_shape="Emanation"),
            usage_tags=["buff", "damage"],
            uses=FeatureUses(
                max_uses=1,
                regain_all=RegainedOn.SHORT_OR_LONG_REST,
                current_formula="Used by Unholy Resuscitation.",
            ),
        )
        # Only the base Resistance is unconditional; the upgrade to Immunity
        # while using Form of Dread is conditional/temporary and stays
        # prose-only.
        self._resistance = DamageResistance(DamageType.NECROTIC)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Unholy Resuscitation's once-per-rest box is in the panel below.
        return [
            Facts(
                (
                    (
                        "Necrotic Resilience",
                        "Resistance to Necrotic damage; Immunity while in Form of Dread",
                    ),
                )
            ),
            Option(
                "Unholy Resuscitation",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "You drop to 0 Hit Points and don't die outright",
                            ),
                            (
                                "Area",
                                "Each creature of your choice in a 30-foot Emanation",
                            ),
                            (
                                "Save",
                                f"Constitution save against your spell save DC ({dc_formula(Ability.CHARISMA)}): 2d10 + Charisma modifier Necrotic damage, half on a success",
                            ),
                            (
                                "Then",
                                "Your Hit Points become 2 x Warlock level, and you gain 1 Exhaustion level",
                            ),
                            ("Limit", "Once per Short or Long Rest"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your connection to undeath saturates your body. You gain the following benefits.\n"
            "Necrotic Resilience. You have Resistance to Necrotic damage. While using your Form of Dread, you have Immunity to Necrotic damage.\n"
            "Unholy Resuscitation. If you drop to 0 Hit Points and don't die outright, you can cause your body to erupt with deathly energy. Each creature of your choice in a 30-foot Emanation originating from you makes a Constitution saving throw against your spell save DC, taking Necrotic damage equal to 2d10 plus your Charisma modifier on a failed save or half as much damage on a successful one. Your Hit Points then change to twice your Warlock level, and you gain 1 Exhaustion level.\n"
            "Once you use this benefit, you can't use it again until you finish a Short or Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class SuperiorDread(Feature):
    def __init__(self):
        super().__init__(
            name="Superior Dread",
            origin="Undead Patron Warlock Level 14",
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("While you're in your Form of Dread:"),
            Facts(
                (
                    (
                        "Dread Resistance",
                        "Resistance to Bludgeoning, Piercing and Slashing damage",
                    ),
                    (
                        "Ghostly Flight",
                        "Fly Speed equal to your Speed, and you can hover. Move through creatures and objects as Difficult Terrain; take 1d10 Force damage if you end your turn inside one.",
                    ),
                    (
                        "Profane Casting",
                        "Cast Warlock Conjuration and Necromancy spells without Verbal, Somatic or Material components, except costly or consumed Materials",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Form of Dread improves, granting you the following benefits while you are using it.\n"
            "Dread Resistance. You have Resistance to Bludgeoning, Piercing, and Slashing damage.\n"
            "Ghostly Flight. You have a Fly Speed equal to your Speed and can hover. You can move through creatures and objects as if they were Difficult Terrain, but you take 1d10 Force damage if you end your turn inside a creature or an object.\n"
            "Profane Casting. Whenever you cast a Warlock spell from the Conjuration or Necromancy school, you cast it without any Verbal, Somatic, or Material components, except Material components that are costly or consumed."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class WarlockUndeadLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UndeadSpells())
        data.add_feature(FormOfDread())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.RayOfSickness)


@attr.dataclass
class WarlockUndeadLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SpeakWithDead)
        data.add_spell(Spells.SummonUndead)


@attr.dataclass
class WarlockUndeadLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(GraveTouched())


@attr.dataclass
class WarlockUndeadLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class WarlockUndeadLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AntilifeShell)
        data.add_spell(Spells.Cloudkill)


@attr.dataclass
class WarlockUndeadLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(NecroticHusk())


@attr.dataclass
class WarlockUndeadLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SuperiorDread(),
            extends=FormOfDread,
        )


class WarlockUndeadCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_UNDEAD.value,
            skills=skills,
        )


class WarlockUndeadMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_UNDEAD.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass.THE_UNDEAD,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockUndeadCustomStarterClassArgs,
    levels={
        3: WarlockUndeadLevel3,
        5: WarlockUndeadLevel5,
        6: WarlockUndeadLevel6,
        7: WarlockUndeadLevel7,
        9: WarlockUndeadLevel9,
        10: WarlockUndeadLevel10,
        14: WarlockUndeadLevel14,
    },
)
