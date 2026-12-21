import attr
from rules.dice import Dice, Die
from rules.abilities import Ability
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.numbers import save_dc
from combat_effects.combat_effect import CombatEffect, CombatPush
from combat_effects.modifiers import AttackKind
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import ArmorClassBonus, DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from engine.items.unarmed_strike_effects import (
    SHOVE_PRONE,
    SHOVE_PUSH,
    unarmed_strike_rows,
)
from enum import Enum
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants
from engine.features.feature import Feature

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species

# "the DC equals 8 plus your Strength, Constitution, or Wisdom modifier
# (choose when you select the lineage) and Proficiency Bonus."
LINEAGE_DC_ABILITIES = (Ability.STRENGTH, Ability.CONSTITUTION, Ability.WISDOM)


def _check_dc_ability(dc_ability: Ability, lineage: str) -> None:
    if dc_ability not in LINEAGE_DC_ABILITIES:
        raise ValueError(
            f"{lineage}: the save DC uses Strength, Constitution or Wisdom, not {dc_ability.value}."
        )


def _lineage_dc(character: CharacterView, dc_ability: Ability) -> int:
    return save_dc(
        character.get_ability_modifier(dc_ability), character.get_proficiency_bonus()
    )


class Horns(Feature):
    untriggered = "It changes the Unarmed Strike's own damage, and nothing changes a weapon row yet (adjustments reach spell and feature rows only): type the 1d6 + Strength modifier Piercing in the Unarmed Strike's row."

    def __init__(self):
        super().__init__(name="Horns", origin="Tauren Trait", usage_tags=["damage"])

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        damage = Dice(1, Die.D6) + character.get_strength_modifier()
        return [
            Facts(
                (
                    ("Trigger", "You hit with your Unarmed Strike and deal damage"),
                    (
                        "Damage",
                        f"1d6 + Strength modifier Piercing (now {damage}), instead of the normal Unarmed Strike damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Your horns are powerful natural weapons. When you hit with your Unarmed Strike and deal damage, you can deal Piercing damage equal to 1d6 plus your Strength modifier instead of the normal damage of an Unarmed Strike."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class GoringRush(Feature):
    untriggered = "Taking the Dash action and moving 20 feet isn't an event a row can come with, and no row makes an attack with the Unarmed Strike alone: use the Unarmed Strike's row and spend the Bonus Action by hand."

    def __init__(self):
        super().__init__(
            name="Goring Rush",
            origin="Tauren Trait",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "Immediately after you take the Dash action on your turn and move at least 20 feet",
                    ),
                    ("Action", "Bonus Action: make one Unarmed Strike"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Immediately after you take the Dash action on your turn and move at least 20 feet, you can make one Unarmed Strike as a Bonus Action."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class HammeringHorns(Feature):
    def __init__(self):
        super().__init__(
            name="Hammering Horns",
            origin="Tauren Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="5 Feet"
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "Immediately after you hit a creature with a melee attack as part of the Attack action on your turn",
                    ),
                    (
                        "Action",
                        "Bonus Action: shove that target with an Unarmed Strike, if it's within 5 feet of you",
                    ),
                    ("Push", "Up to 10 feet away, instead of 5 feet"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Immediately after you hit a creature with a melee attack as part of the Attack action on your turn, you can use a Bonus Action to shove that target with an Unarmed Strike as long as the target is within 5 feet of you. When you shove a target in this way, you can push the target up to 10 feet away instead of 5 feet."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Unarmed Strike's Shove (unarmed_strike_effects.py), push or
        # Prone, as this feature's Bonus Action, asked as a melee attack hits
        # a creature within 5 feet; the push goes up to 10 feet.
        dc = character.unarmed_strike_dc()
        if dc is None:  # a sheet without an Unarmed Strike has no Shove
            return []
        trigger = CombatTrigger(
            TriggerEvent.HIT,
            attacks=AttackKind.MELEE,
            within_ft=5,
            # A Shove's "no more than one size larger than you", for a
            # Medium Tauren.
            largest_target=CreatureSize.LARGE,
            when="the hit was part of the Attack action on your turn",
        )
        shoves = {row.name: row for row in unarmed_strike_rows(dc)}
        return [
            attr.evolve(
                shoves[SHOVE_PUSH],
                name="Hammering Horns: Shove (push)",
                push=CombatPush(10, up_to=True),
                trigger=trigger,
                spends_use=True,
            ),
            attr.evolve(
                shoves[SHOVE_PRONE],
                name="Hammering Horns: Shove (Prone)",
                trigger=trigger,
                spends_use=True,
            ),
        ]


class MulgoreTauren(Feature):
    """Tauren Lineage: Mulgore Tauren's war stomp."""

    def __init__(self, dc_ability: Ability):
        _check_dc_ability(dc_ability, "Mulgore Tauren")
        self.dc_ability = dc_ability
        super().__init__(
            name="Tauren Lineage (Mulgore Tauren)",
            origin="Tauren Trait",
            activation=FeatureActivation(range="5 Feet", range_shape="Emanation"),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Replace one of the attacks of your Attack action with a magically empowered stomp on the ground."
            ),
            Facts(
                (
                    ("Action", "One attack of the Attack action on your turn"),
                    (
                        "Not usable",
                        "While you have the Prone condition, or are flying, climbing, or swimming",
                    ),
                    ("Area", "Each creature of your choice within a 5-foot Emanation"),
                    ("Save", f"Constitution, DC {dc_formula(self.dc_ability)}"),
                    ("Failed", "Stunned until the end of your current turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "When you take the Attack action on your turn, you can replace one of the attacks with a magically empowered stomp on the ground. "
            "You can't use this feature if you have the Prone condition or if you are flying, climbing, or swimming. "
            "When you use your war stomp, each creature of your choice within a 5-foot Emanation originating from you makes a Constitution saving throw "
            f"(DC 8 plus your {self.dc_ability.value} modifier and Proficiency Bonus). "
            "On a failed save, a creature has the Stunned condition until the end of your current turn."
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return _lineage_dc(character, self.dc_ability)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class HighmountainTauren(Feature):
    """Tauren Lineage: Highmountain Tauren's charge."""

    def __init__(self, dc_ability: Ability):
        _check_dc_ability(dc_ability, "Highmountain Tauren")
        self.dc_ability = dc_ability
        super().__init__(
            name="Tauren Lineage (Highmountain Tauren)",
            origin="Tauren Trait",
            activation=FeatureActivation(action_type=ActionType.ACTION),
            usage_tags=["damage", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Action"),
                    (
                        "Movement",
                        "Move up to your Speed without provoking Opportunity Attacks, and through the spaces of other creatures",
                    ),
                    (
                        "Targets",
                        "Each Medium or smaller creature whose space you enter",
                    ),
                    ("Save", f"Strength, DC {dc_formula(self.dc_ability)}"),
                    (
                        "Failed",
                        "Damage equal to your Proficiency Bonus + Strength modifier, and the Prone condition",
                    ),
                    ("Limit", "A creature takes this damage only once per turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "As an action, you can move up to your Speed without provoking Opportunity Attacks and can move through the spaces of other creatures. "
            "Each Medium or smaller creature whose space you enter makes a Strength saving throw "
            f"(DC 8 plus your {self.dc_ability.value} modifier and Proficiency Bonus). "
            "On a failed save, a creature takes damage equal to your Proficiency Bonus plus your Strength modifier and has the Prone condition. "
            "A creature can take this damage only once per turn."
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return _lineage_dc(character, self.dc_ability)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class Taunka(Feature):
    """Tauren Lineage: Taunka's shaggy hide."""

    def __init__(self):
        super().__init__(
            name="Tauren Lineage (Taunka)",
            origin="Tauren Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._armor_class = ArmorClassBonus(1)
        self._resistance = DamageResistance(DamageType.COLD)

    def apply(self, ledger_writer: LedgerWriter):
        self._armor_class.apply(ledger_writer)
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts((("Armor Class", "+1"), ("Resistance", "Cold damage"))),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Your shaggy hide gives you a +1 bonus to Armor Class and Resistance to Cold damage."


class TaurenLineage(str, Enum):
    MULGORE_TAUREN = "Mulgore Tauren"
    HIGHMOUNTAIN_TAUREN = "Highmountain Tauren"
    TAUNKA = "Taunka"


def _lineage_feature(lineage: TaurenLineage, dc_ability: Ability | None) -> Feature:
    """The lineage's feature. Mulgore and Highmountain Tauren need the
    ability chosen for their save DC; Taunka has no saving throw, so none."""
    if lineage == TaurenLineage.TAUNKA:
        if dc_ability is not None:
            raise ValueError(
                "Taunka: its lineage has no saving throw, so it takes no dc_ability."
            )
        return Taunka()
    if dc_ability is None:
        raise ValueError(
            f"{lineage.value}: choose Strength, Constitution or Wisdom for its save DC (dc_ability)."
        )
    if lineage == TaurenLineage.MULGORE_TAUREN:
        return MulgoreTauren(dc_ability)
    return HighmountainTauren(dc_ability)


class TaurenSpeciesBuilder(SpeciesBuilder):
    """`dc_ability` is the Strength, Constitution or Wisdom chosen with the
    lineage for its save DC (None for Taunka)."""

    def __init__(
        self,
        tauren_lineage: TaurenLineage,
        dc_ability: Ability | None = None,
    ):
        self.tauren_lineage = tauren_lineage
        self.dc_ability = dc_ability
        self.lineage_feature = _lineage_feature(tauren_lineage, dc_ability)
        super().__init__(
            name="Tauren",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Horns())
        data.add_feature(GoringRush())
        data.add_feature(HammeringHorns())
        data.add_feature(self.lineage_feature)
