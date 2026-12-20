import core.definitions as Definitions
from model.content.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from model.content.improvements import SavingThrowBonus
from model.content.combat_effect import CombatEffect, CombatHitPoints
from model.content.combat_area import CombatArea, CombatAreaShape
from core.definitions import Ability, CharacterClass
from model.spells import FeatureSpell
from model.view import CharacterView
from model.ledger.ledger_writer import LedgerWriter
from model.content.feature_text import Block, Facts, Option, Paragraph, dc_formula
from model.content.combat_effect import CombatCondition, EffectRoll
from core.definitions import Condition
from model.content.combat_modifiers import Aura, D20Bonus, D20Test
from character_content.spells import spell_classes as Spells


class LayOnHands(Feature):
    def __init__(self):
        super().__init__(
            name="Lay on Hands",
            origin="Paladin Level 1",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="Touch"
            ),
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Heal with a blessed touch, drawing on a pool of healing power."),
            Facts(
                (
                    ("Pool", "5 x Paladin level Hit Points; refills on a Long Rest"),
                    ("Action", "Bonus Action"),
                    ("Range", "Touch"),
                    ("Target", "A creature, which can be you"),
                    (
                        "Heal",
                        "Restore any number of Hit Points from the pool, up to what remains in it",
                    ),
                    (
                        "Cure poison",
                        "Spend 5 points from the pool to remove the Poisoned condition. Those points restore no Hit Points.",
                    ),
                )
            ),
        ]

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        pool = 5 * character.get_class_level(Definitions.CharacterClass.PALADIN)
        return [
            CombatEffect(
                healing=CombatHitPoints(),  # what it spends from the pool
                notes=(
                    f"Type the Hit Points spent from the pool ({pool} after a Long"
                    " Rest). Touch: the target can be you.",
                ),
            ),
            CombatEffect(
                name="Lay on Hands: end Poisoned",
                ends_conditions=(Condition.POISONED,),
                notes=(
                    "Spends 5 from the pool, which restore no Hit Points. Touch:"
                    " the target can be you.",
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your blessed touch can heal wounds. You have a pool of healing power that replenishes when you finish a Long Rest. With that pool, you can restore a total number of Hit Points equal to five times your Paladin level "
            f"(currently {5 * character.get_class_level(Definitions.CharacterClass.PALADIN)}).\n"
            "As a Bonus Action, you can touch a creature (which could be yourself) and draw power from the pool of healing to restore a number of Hit Points to that creature, up to the maximum amount remaining in the pool.\n"
            "You can also expend 5 Hit Points from the pool of healing power to remove the Poisoned condition from the creature; those points don't also restore Hit Points to the creature."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class WeaponMastery(Feature):
    def __init__(self):
        super().__init__(name="Weapon Mastery", origin="Paladin Level 1")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Mastery",
                        "Use the mastery properties of two kinds of weapons you're proficient with (e.g. Longswords and Javelins)",
                    ),
                    (
                        "Long Rest",
                        "Change the kinds of weapons you chose (e.g. to Halberds and Flails)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your training with weapons allows you to use the mastery properties of two kinds of weapons of your choice with which you have proficiency, such as Longswords and Javelins.\n"
            "Whenever you finish a Long Rest, you can change the kinds of weapons you chose. For example, you could switch to using the mastery properties of Halberds and Flails."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Mastery properties ride on weapon attacks, which are weapon rows.
        return []


class FightingStyle(Feature):
    def __init__(self):
        super().__init__(name="Fighting Style", origin="Paladin Level 2")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Gain a Fighting Style feat of your choice, or take Blessed Warrior instead."
            ),
            Option(
                "Blessed Warrior",
                (
                    Facts(
                        (
                            (
                                "Cantrips",
                                "Two Cleric cantrips of your choice (Guidance and Sacred Flame are recommended). They count as Paladin spells for you.",
                            ),
                            ("Spellcasting ability", "Charisma"),
                            (
                                "Replacing",
                                "Whenever you gain a Paladin level, replace one with another Cleric cantrip",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain a Fighting Style feat of your choice. Instead of choosing one of those feats, you can choose the option below.\n"
            "Blessed Warrior. You learn two Cleric cantrips of your choice. Guidance and Sacred Flame are recommended. The chosen cantrips count as Paladin spells for you, and Charisma is your spellcasting ability for them. Whenever you gain a Paladin level, you can replace one of these cantrips with another Cleric cantrip."
        )
        return description


class PaladinsSmite(Feature):
    def __init__(self):
        super().__init__(
            name="Paladin's Smite",
            origin="Paladin Level 2",
            # Its free casting of Divine Smite (Q8).
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def granted_spells(self) -> list[FeatureSpell]:
        return [FeatureSpell(Spells.DivineSmite)]

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its free casting; the spell itself is in the caster's spells.
        return [
            CombatEffect(
                name="Divine Smite (Paladin's Smite)",
                spell="Divine Smite",
                notes=("Without a spell slot, once per Long Rest.",),
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Always prepared", "Divine Smite"),
                    (
                        "Free casting",
                        "Cast it once without expending a spell slot; regain this when you finish a Long Rest",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You always have the Divine Smite spell prepared. In addition, you can cast it without expending a spell slot, but you must finish a Long Rest before you can cast it in this way again."
        return description


class ChannelDivinity(Feature):
    _INDENT = "    "

    def __init__(self):
        self.spells = []
        super().__init__(
            name="Channel Divinity",
            origin="Paladin Level 3",
            uses=FeatureUses(
                max_uses=3,
                regain_some=(1, RegainedOn.SHORT_REST),
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: 2 uses below character level 11, 3 at 11+.",
                gained_at=[3, 3, 11],
            ),
        )

    def add_spell(self, spell: str):
        self.spells.append(spell)

    # Paladin level at which Abjure Foes becomes a Channel Divinity option.
    ABJURE_FOES_LEVEL = 9

    def _has_abjure_foes(self, character: CharacterView) -> bool:
        """Worked out from the Paladin level when read, so the level 9 grant
        never has to change this feature after it was granted."""
        return (
            "Abjure Foes" in self.spells
            or character.get_class_level(CharacterClass.PALADIN)
            >= self.ABJURE_FOES_LEVEL
        )

    def get_divine_sense_description(self, character: CharacterView):
        indent = self._INDENT
        return (
            f"{indent}Divine Sense:\n"
            f"{indent}Unlocked: Paladin level 3:\n"
            f"{indent}Range: 60 ft radius;\n"
            f"{indent}Casting Time: Bonus Action;\n"
            f"{indent}Duration: 10 minutes.\n"
            f"{indent}Detects Celestials, Fiends, and Undead (location and creature type), and senses consecrated/desecrated places/objects within range.\n"
        )

    def get_vow_of_enmity_description(self, character: CharacterView):
        indent = self._INDENT
        return (
            f"{indent}Vow of Enmity:\n"
            f"{indent}Unlocked: Oath of Vengeance Paladin level 3:\n"
            f"{indent}Range: 30 ft;\n"
            f"{indent}Casting Time: None, but requires the Attack action to use.\n"
            f"{indent}Duration: 1 minute or until you use this feature again.\n"
            f"{indent}You gain Advantage on attack rolls against targeted creature.\n"
            f"{indent}If the creature drops to 0 Hit Points before the vow ends, you can transfer the vow to a different creature within 30 feet of yourself (no action required).\n"
        )

    def get_sacred_weapon_description(self, character: CharacterView):
        indent = self._INDENT
        return (
            f"{indent}Sacred Weapon:\n"
            f"{indent}Unlocked: Oath of Devotion Paladin level 3:\n"
            f"{indent}Range: 30 ft;\n"
            f"{indent}Casting Time: None, but requires the Attack action to use.\n"
            f"{indent}Duration: 10 minutes or until you use this feature again or turn it off (not action required) or you aren't carrying your weapon.\n"
            f"{indent}You add your Charisma modifier to attack rolls you make with that weapon (minimum bonus of +1), and each time you hit with it, you cause it to deal its normal damage type or Radiant damage.\n"
            f"{indent}The weapon also emits Bright Light in a 20-foot radius and Dim Light 20 feet beyond that.\n"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        options: list[Block] = []
        if "Divine Sense" in self.spells:
            options.append(
                Option(
                    "Divine Sense (Paladin level 3)",
                    (
                        Facts(
                            (
                                ("Action", "Bonus Action"),
                                ("Range", "60-foot radius"),
                                ("Duration", "10 minutes"),
                                (
                                    "Effect",
                                    "Know the location and creature type of Celestials, Fiends and Undead in range, and sense consecrated or desecrated places and objects",
                                ),
                            )
                        ),
                    ),
                )
            )
        if "Vow of Enmity" in self.spells:
            options.append(
                Option(
                    "Vow of Enmity (Oath of Vengeance level 3)",
                    (
                        Facts(
                            (
                                (
                                    "Action",
                                    "No action, but used with the Attack action",
                                ),
                                ("Range", "30 feet"),
                                (
                                    "Duration",
                                    "1 minute, or until you use this feature again",
                                ),
                                (
                                    "Effect",
                                    "Advantage on attack rolls against the target",
                                ),
                                (
                                    "Transfer",
                                    "If the target drops to 0 Hit Points before the vow ends, move the vow to another creature within 30 feet (no action required)",
                                ),
                            )
                        ),
                    ),
                )
            )
        if "Sacred Weapon" in self.spells:
            options.append(
                Option(
                    "Sacred Weapon (Oath of Devotion level 3)",
                    (
                        Facts(
                            (
                                (
                                    "Action",
                                    "No action, but used with the Attack action",
                                ),
                                ("Range", "30 feet"),
                                (
                                    "Duration",
                                    "10 minutes, or until you use it again, turn it off (no action required) or aren't carrying the weapon",
                                ),
                                (
                                    "Attack",
                                    "Add your Charisma modifier (minimum +1) to attack rolls with the weapon",
                                ),
                                (
                                    "Damage",
                                    "Its normal damage type or Radiant, on each hit",
                                ),
                                (
                                    "Light",
                                    "Bright Light in a 20-foot radius and Dim Light 20 feet beyond",
                                ),
                            )
                        ),
                    ),
                )
            )
        # Listed at every level with its unlock level: the sheet is printed
        # once and kept as the Paladin levels up.
        options.append(
            Option(
                f"Abjure Foes (Paladin level {self.ABJURE_FOES_LEVEL})",
                tuple(AbjureFoes().get_improved_description(character)),
            )
        )
        return [
            Paragraph(
                "Each time you use Channel Divinity, choose which of this class's effects to create."
            ),
            Facts(
                (
                    ("Recharge", "Regain one use on a Short Rest, all on a Long Rest"),
                    (
                        "Save DC",
                        f"Your Paladin spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                )
            ),
            *options,
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Each time you use this class's Channel Divinity, you choose which effect from this class to create.\n"
            "You regain one after a Short Rest, all after a Long Rest.\n"
            "DC: class's Spellcasting feature.\n"
        )
        if "Divine Sense" in self.spells:
            description += "\n"
            description += self.get_divine_sense_description(character)

        if "Vow of Enmity" in self.spells:
            description += "\n"
            description += self.get_vow_of_enmity_description(character)

        if "Sacred Weapon" in self.spells:
            description += "\n"
            description += self.get_sacred_weapon_description(character)

        if self._has_abjure_foes(character):
            description += "\n"
            description += AbjureFoes().get_description(character) + "\n"

        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def number_of_uses(self, character: CharacterView) -> int:
        paladin_level = character.get_class_level(CharacterClass.PALADIN)
        return 3 if paladin_level >= 11 else 2

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A subclass's options (Sacred Weapon, Vow of Enmity) are extensions
        # of this feature and list their own uses of it.
        effects = []
        if "Divine Sense" in self.spells:
            effects.append(
                CombatEffect(
                    name="Divine Sense",
                    action_type=ActionType.BONUS_ACTION,
                    area=CombatArea(CombatAreaShape.EMANATION, 60),
                    notes=(
                        "For 10 minutes you know the location and creature type of"
                        " Celestials, Fiends and Undead within 60 feet, and sense"
                        " consecrated or desecrated places and objects: nothing"
                        " happens to the targets.",
                    ),
                )
            )
        if self._has_abjure_foes(character):
            effects.append(
                CombatEffect(
                    name="Abjure Foes",
                    roll=EffectRoll.SAVE,
                    save_ability=Ability.WISDOM,
                    conditions=(
                        CombatCondition(Condition.FRIGHTENED, duration_seconds=60),
                    ),
                    action_type=ActionType.ACTION,
                    notes=(
                        f"Up to {max(1, character.get_charisma_modifier())}"
                        " creatures you can see within 60 feet.",
                        "It ends early on a creature that takes damage. While"
                        " Frightened, on its turns it can move, or take an action,"
                        " or a Bonus Action: only one of them.",
                    ),
                )
            )
        return effects


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="Paladin Level 5")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack twice instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack twice instead of once whenever you take the Attack action on your turn."
        return description


class FaithfulSteed(Feature):
    def __init__(self):
        super().__init__(name="Faithful Steed", origin="Paladin Level 5")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Call on the aid of an otherworldly steed."),
            Facts(
                (
                    ("Always prepared", "Find Steed"),
                    (
                        "Free casting",
                        "Cast it once without expending a spell slot; regain this when you finish a Long Rest",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can call on the aid of an otherworldly steed. You always have the Find Steed spell prepared.\n"
            "You can also cast the spell once without expending a spell slot, and you regain the ability to do so when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST


class AuraOfProtection(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Protection",
            origin="Paladin Level 6",
            activation=FeatureActivation(range="10 Feet", range_shape="Emanation"),
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        def bonus(cs: CharacterView) -> int:
            return max(1, cs.get_charisma_modifier())

        SavingThrowBonus(list(Ability), bonus).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You radiate a protective, unseeable aura."),
            Facts(
                (
                    (
                        "Area",
                        "10-foot Emanation from you (30 feet from Paladin level 18)",
                    ),
                    (
                        "Effect",
                        "You and your allies in the aura add your Charisma modifier (minimum +1) to saving throws",
                    ),
                    ("Inactive", "While you have the Incapacitated condition"),
                    (
                        "Several Paladins",
                        "A creature benefits from only one Aura of Protection at a time, choosing which while in them",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You radiate a protective, unseeable aura in a 10-foot Emanation that originates from you. The aura is inactive while you have the Incapacitated condition.\n"
            "You and your allies in the aura gain a bonus to saving throws equal to your Charisma modifier (minimum bonus of +1).\n"
            "If another Paladin is present, a creature can benefit from only one Aura of Protection at a time; the creature chooses which aura while in them."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def aura(self, character: CharacterView | None) -> Aura | None:
        # "You and your allies in the aura gain a bonus to saving throws equal
        # to your Charisma modifier (minimum bonus of +1)", in a 10-foot
        # Emanation, 30 feet with Aura Expansion (Paladin 18). Its owner's
        # own bonus is on the sheet (apply), so only its allies get it here.
        # Its size and bonus are the sheet's: none without one.
        if character is None:
            return None
        level = character.get_class_level(CharacterClass.PALADIN)
        bonus = max(1, character.get_charisma_modifier())
        return Aura(
            radius_ft=30 if level >= 18 else 10,
            modifiers=(D20Bonus((D20Test.SAVING_THROW,), str(bonus)),),
            owner_too=False,
        )


class AbjureFoes(Feature):
    def __init__(self):
        super().__init__(
            name="Abjure Foes",
            origin="Paladin Level 9",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Takes Damage"
                ),
                range="60 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Overwhelm foes with awe as you present your Holy Symbol or weapon."
            ),
            Facts(
                (
                    ("Cost", "One use of Channel Divinity"),
                    ("Action", "Magic action"),
                    ("Range", "60 feet"),
                    (
                        "Targets",
                        "Up to your Charisma modifier (minimum 1) creatures you can see",
                    ),
                    (
                        "Save",
                        f"Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                    (
                        "Failed",
                        "Frightened for 1 minute or until it takes any damage. While Frightened this way, on its turns it can do only one of: move, take an action, or take a Bonus Action.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Magic action, you can expend one use of this class's Channel Divinity to overwhelm foes with awe. As you present your Holy Symbol or weapon, you can target a number of creatures equal to your Charisma modifier (minimum of one creature) that you can see within 60 feet of yourself. Each target must succeed on a Wisdom saving throw or have the Frightened condition for 1 minute or until it takes any damage. While Frightened in this way, a target can do only one of the following on its turns: move, take an action, or take a Bonus Action."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class AuraOfCourage(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Courage", origin="Paladin Level 10", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Area", "Your Aura of Protection"),
                    ("Effect", "You and your allies have Immunity to Frightened"),
                    (
                        "Already Frightened",
                        "An ally who enters the aura ignores the condition while there",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You and your allies have Immunity to the Frightened condition while in your Aura of Protection. If a Frightened ally enters the aura, that condition has no effect on that ally while there."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class RadiantStrikes(Feature):
    def __init__(self):
        super().__init__(
            name="Radiant Strikes", origin="Paladin Level 11", usage_tags=["damage"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your strikes now carry supernatural power."),
            Facts(
                (
                    (
                        "Trigger",
                        "You hit with an attack roll using a Melee weapon or an Unarmed Strike",
                    ),
                    ("Extra damage", "1d8 Radiant"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your strikes now carry supernatural power. When you hit a target with an attack roll using a Melee weapon or an Unarmed Strike, the target takes an extra 1d8 Radiant damage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class RestoringTouch(Feature):
    def __init__(self):
        super().__init__(
            name="Restoring Touch", origin="Paladin Level 14", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use Lay On Hands on a creature"),
                    (
                        "Effect",
                        "Also remove one or more of these conditions: Blinded, Charmed, Deafened, Frightened, Paralyzed or Stunned",
                    ),
                    (
                        "Cost",
                        "5 Hit Points from the Lay On Hands pool per condition; those points don't also heal",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you use Lay On Hands on a creature, you can also remove one or more of the following conditions from the creature: Blinded, Charmed, Deafened, Frightened, Paralyzed, or Stunned. You must expend 5 Hit Points from the healing pool of Lay On Hands for each of these conditions you remove; those points don't also restore Hit Points to the creature."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class AuraExpansion(Feature):
    def __init__(self):
        super().__init__(name="Aura Expansion", origin="Paladin Level 18")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Aura of Protection", "30-foot Emanation"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "Your Aura of Protection is now a 30-foot Emanation."
        return description
