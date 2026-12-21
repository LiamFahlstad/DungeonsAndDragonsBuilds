"""The World of Warcraft Gnome's own trait (Gnomish Lineage) and the
Mechagnome's traits, from the same species page. The Gnome's Darkvision and
Gnomish Cunning are word for word the Player's Handbook Gnome's
(GnomeFeatures).
"""

from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.dice import Dice
from utils.wording import and_list
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from combat_effects.combat_effect import CombatEffect, CombatHitPoints
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.feature_text import Block, Facts, Paragraph
from engine.features.improvements import DamageResistance, GrantToolProficiency
from engine.ledger.ledger_writer import LedgerWriter
from engine.records.tool_proficiency import ToolProficiency
from engine.character.view import CharacterView
from combat_effects.gates import CreatureType
from rules.sourcebooks import Sourcebook
from content.species import gnome
from content.species.species_builder import SpeciesBuilder, SpeciesGrants
from content.spells import spell_classes as Spells

SPEED = 30  # Given by your species
SIZE = CreatureSize.SMALL  # Given by your species (Gnome and Mechagnome)
# Specialized Design: "You gain proficiency with two tools of your choice."
SPECIALIZED_DESIGN_TOOL_COUNT = 2


class GnomishLineage(Feature):
    def __init__(self):
        super().__init__(
            name="Gnomish Lineage", origin="Gnome Trait", usage_tags=["utility"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You know Mending and Prestidigitation, and you can build little clockwork devices."
            ),
            Facts(
                (
                    (
                        "Build",
                        "Spend 10 minutes casting Prestidigitation: a Tiny clockwork device (AC 5, 1 HP), such as a toy, fire starter or music box",
                    ),
                    (
                        "Function",
                        "Pick one Prestidigitation effect (and one option within it, e.g. ignite or extinguish, not both)",
                    ),
                    (
                        "Activate",
                        "You or another creature takes a Bonus Action to touch it",
                    ),
                    ("Limit", "Three devices at a time"),
                    (
                        "Lasts",
                        "8 hours, or until you dismantle it with a touch (Utilize action)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You know the Mending and Prestidigitation cantrips. In addition, you can spend 10 minutes casting Prestidigitation to create a Tiny clockwork device (AC 5, 1 HP), such as a toy, fire starter, or music box. When you create the device, you determine its function by choosing one effect from Prestidigitation; the device produces that effect whenever you or another creature takes a Bonus Action to activate it with a touch. If the chosen effect has options within it, you choose one of those options for the device when you create it. For example, if you choose the spell's ignite-extinguish effect, you determine whether the device ignites or extinguishes fire; the device doesn't do both. You can have three such devices in existence at a time, and each falls apart 8 hours after its creation or when you dismantle it with a touch as a Utilize action."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its cantrips are in the picker as spells; its devices are built
        # outside the fight and do only what Prestidigitation does.
        return []


class BuiltForSuccess(Feature):
    def __init__(self):
        super().__init__(
            name="Built for Success",
            origin="Mechagnome Trait",
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    ("Effect", "Add 1d4 to one D20 Test you make"),
                    ("Timing", "After rolling the die, before the roll's effects"),
                    ("Uses", "Proficiency Bonus per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You can add 1d4 to one D20 Test you make, and you can do so after rolling the die but before resolving the effects of the roll. You can use this trait a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class EmergencyFailSafe(Feature):
    def __init__(self):
        super().__init__(
            name="Emergency Fail-Safe",
            origin="Mechagnome Trait",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You become Bloodied"),
                    ("Action", "Reaction"),
                    (
                        "Effect",
                        "Spend one Hit Point Die and regain Hit Points equal to its roll plus your Constitution modifier (minimum 1)",
                    ),
                    ("Limit", "Once per Short or Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you become Bloodied, you can take a Reaction to spend one Hit Point Die, roll it, and regain a number of Hit Points equal to the roll plus your Constitution modifier (minimum of 1 Hit Point). Once you use this trait, you can't use it again until you finish a Short or Long Rest."

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as damage leaves its owner Bloodied; its Reaction is its
        # activation's. Hit Point Dice aren't tracked in the fight, so the
        # one spent is ticked off by hand. A row per size of Hit Point Die
        # its classes give.
        constitution = character.get_constitution_modifier()
        notes = ["It spends one of your Hit Point Dice: tick it off by hand."]
        if constitution < 0:
            notes.append("You regain at least 1 Hit Point.")
        dice = sorted(
            {
                character_class.hit_die
                for character_class in character.class_levels.level_per_class
            }
        )
        return [
            CombatEffect(
                name=(f"Emergency Fail-Safe ({die.notation})" if len(dice) > 1 else ""),
                healing=CombatHitPoints(Dice(1, die) + constitution),
                targets_self=True,
                trigger=CombatTrigger(TriggerEvent.BLOODIED),
                notes=tuple(notes),
            )
            for die in dice
        ]


class MechanicalNature(Feature):
    # "Mechagnome Traits: Creature Type: Construct" in species.txt (combat/fight/gates.py reads it; DI-163).
    creature_type = CreatureType.CONSTRUCT

    def __init__(self):
        super().__init__(
            name="Mechanical Nature", origin="Mechagnome Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(DamageType.POISON)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws to avoid or end the Paralyzed or
        # Poisoned condition." Its Resistance is on the sheet.
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.PARALYZED, Condition.POISONED),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Resistance", "Poison damage"),
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Paralyzed or Poisoned condition",
                    ),
                    (
                        "Exhaustion",
                        "None from dehydration, malnutrition or suffocation",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Poison damage, and you have Advantage on saving throws to avoid or end the Paralyzed or Poisoned condition. You don't gain Exhaustion levels from dehydration, malnutrition, or suffocation."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Resistance and Advantage are its owner's own, always on.
        return []


class SentrysRest(Feature):
    def __init__(self):
        super().__init__(name="Sentry's Rest", origin="Mechagnome Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Sleep", "You don't need to sleep"),
                    (
                        "Long Rest",
                        "Finish one in 6 hours in an inactive, motionless state, during which you stay conscious",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You don't need to sleep. You can finish a Long Rest in 6 hours if you spend those hours in an inactive, motionless state, during which you retain consciousness."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Nothing to apply in a fight.
        return []


class SpecializedDesign(Feature):
    def __init__(self, tools: list[ToolProficiency]):
        names = {tool.name for tool in tools}
        if len(tools) != SPECIALIZED_DESIGN_TOOL_COUNT or len(names) != len(tools):
            raise ValueError(
                f"Specialized Design: choose {SPECIALIZED_DESIGN_TOOL_COUNT} different tools, got {sorted(names)}"
            )
        self.tools = tools
        super().__init__(
            name="Specialized Design",
            origin="Mechagnome Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiency = GrantToolProficiency(tools)

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency.apply(ledger_writer)

    def _tool_names(self) -> str:
        return and_list([tool.name for tool in self.tools])

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Tool proficiencies", self._tool_names()),))]

    def get_description(self, character: CharacterView) -> str:
        return (
            f"You gain proficiency with two tools of your choice: {self._tool_names()}."
        )


class GnomeWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Gnome. Darkvision and Gnomish Cunning are word
    for word the Player's Handbook Gnome's. Its Gnomish Lineage names no
    spellcasting ability, so its cantrips use the build's best mental one."""

    def __init__(self):
        super().__init__(
            name="Gnome (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(gnome.Darkvision())
        data.add_feature(gnome.GnomishCunning())
        data.add_feature(GnomishLineage())
        data.add_cantrip(Spells.Mending, data.spell_casting_ability)
        data.add_cantrip(Spells.Prestidigitation, data.spell_casting_ability)


class MechagnomeSpeciesBuilder(SpeciesBuilder):
    """The Mechagnome, from the World of Warcraft Gnome page: gnomes who
    became living machines. A Construct with traits of its own."""

    def __init__(self, tools: list[ToolProficiency]):
        self.tools = tools
        super().__init__(
            name="Mechagnome",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(BuiltForSuccess())
        data.add_feature(EmergencyFailSafe())
        data.add_feature(MechanicalNature())
        data.add_feature(SentrysRest())
        data.add_feature(SpecializedDesign(self.tools))
