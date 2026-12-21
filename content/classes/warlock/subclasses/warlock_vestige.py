from rules.abilities import Ability
from rules.classes import CharacterClass, WarlockVestigeDomain, WarlockVestigeType
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from engine.creatures.combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from combat_effects.combat_effect import CombatDamage, CombatEffect, EffectRoll
from engine.creatures.monster_abilities import MonsterAbility
from rules.dice import Die, Dice
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, StatBlock, Table
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonSpec,
    WhenFull,
)
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellClass
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Skill
from rules.classes import WarlockSubclass, WarlockVestigeDomain, WarlockVestigeType
from engine.spells.spell_list import SpellPick

# The Domain Spells of the Cleric domains Vestige Spells can draw on, keyed by
# the Warlock level (equal to the Cleric level) they're prepared from.
VESTIGE_DOMAIN_SPELLS: dict[WarlockVestigeDomain, dict[int, list[SpellClass]]] = {
    WarlockVestigeDomain.LIFE: {
        3: [
            Spells.Aid,
            Spells.Bless,
            Spells.CureWounds,
            Spells.LesserRestoration,
        ],
        5: [Spells.MassHealingWord, Spells.Revivify],
        7: [Spells.AuraOfLife, Spells.DeathWard],
        9: [
            Spells.GreaterRestoration,
            Spells.MassCureWounds,
        ],
    },
    WarlockVestigeDomain.LIGHT: {
        3: [
            Spells.BurningHands,
            Spells.FaerieFire,
            Spells.ScorchingRay,
            Spells.SeeInvisibility,
        ],
        5: [Spells.Daylight, Spells.Fireball],
        7: [Spells.ArcaneEye, Spells.WallOfFire],
        9: [Spells.FlameStrike, Spells.Scrying],
    },
    WarlockVestigeDomain.TRICKERY: {
        3: [
            Spells.CharmPerson,
            Spells.DisguiseSelf,
            Spells.Invisibility,
            Spells.PassWithoutTrace,
        ],
        5: [Spells.HypnoticPattern, Spells.Nondetection],
        7: [Spells.Confusion, Spells.DimensionDoor],
        9: [
            Spells.DominatePerson,
            Spells.ModifyMemory,
        ],
    },
    WarlockVestigeDomain.WAR: {
        3: [
            Spells.GuidingBolt,
            Spells.MagicWeapon,
            Spells.ShieldOfFaith,
            Spells.SpiritualWeapon,
        ],
        5: [
            Spells.CrusadersMantle,
            Spells.SpiritGuardians,
        ],
        7: [Spells.FireShield, Spells.FreedomOfMovement],
        9: [
            Spells.HoldMonster,
            Spells.SteelWindStrike,
        ],
    },
}

# What the vestige's type decides: its creature type, the damage its strike
# deals (and it and you, from level 6, resist), and its Divine Power.
_VESTIGE_MONSTER_TYPE = {
    WarlockVestigeType.CELESTIAL: MonsterType.CELESTIAL,
    WarlockVestigeType.FIEND: MonsterType.FIEND,
    WarlockVestigeType.UNDEAD: MonsterType.UNDEAD,
}
VESTIGE_DAMAGE_TYPE = {
    WarlockVestigeType.CELESTIAL: DamageType.RADIANT,
    WarlockVestigeType.FIEND: DamageType.FIRE,
    WarlockVestigeType.UNDEAD: DamageType.NECROTIC,
}
_DIVINE_POWER = {
    WarlockVestigeType.CELESTIAL: (
        "Healing Touch",
        "The vestige touches another creature. The target regains Hit Points equal to 2d8 plus your Charisma modifier and ends one condition on it: Blinded, Deafened, or Poisoned.",
    ),
    WarlockVestigeType.FIEND: (
        "Fiendish Swap",
        "If you and the vestige are within 60 feet of each other, you both teleport, swapping places.",
    ),
    WarlockVestigeType.UNDEAD: (
        "Cursed Invocation",
        "The vestige places a curse on a creature you can see within 30 feet of the vestige for 1 minute. While cursed, the target has Disadvantage on attack rolls against you and the vestige.",
    ),
}
_SEMBLANCE_SPIRITS = {
    WarlockVestigeType.CELESTIAL: ("Celestial Spirit", "Summon Celestial"),
    WarlockVestigeType.FIEND: ("Fiendish Spirit", "Summon Fiend"),
    WarlockVestigeType.UNDEAD: ("Undead Spirit", "Summon Undead"),
}


def _with_article(word: str) -> str:
    """'an Undead', 'a Fiend'."""
    return f"{'an' if word[0] in 'AEIOU' else 'a'} {word}"


def _build_vestige(
    character: CharacterView, vestige_type: WarlockVestigeType
) -> ExtendedCombatantData:
    warlock_level = character.get_class_level(CharacterClass.WARLOCK)
    charisma_modifier = character.get_charisma_modifier()
    spell_attack = character.calculate_attack_bonus_for_ability(Ability.CHARISMA)
    proficiency_bonus = character.get_proficiency_bonus()
    damage_type = VESTIGE_DAMAGE_TYPE[vestige_type]
    divine_power_name, divine_power_text = _DIVINE_POWER[vestige_type]
    divine_power = divine_power_text
    if character.has_feature(VestigePower):
        divine_power += " It regains its use whenever you finish a Short or Long Rest or use Magical Cunning (Vestige Power)."
    return ExtendedCombatantData(
        combatant_type="Vestige Companion",
        hp=4 + 4 * warlock_level,
        ac=13 + charisma_modifier,
        temp_hp=0,
        conditions=[],
        ability_scores={
            Ability.STRENGTH: 1,
            Ability.DEXTERITY: 14,
            Ability.CONSTITUTION: 10,
            Ability.INTELLIGENCE: 15,
            Ability.WISDOM: 15,
            Ability.CHARISMA: 16,
        },
        saving_throws={
            Ability.STRENGTH: -5,
            Ability.DEXTERITY: 2,
            Ability.CONSTITUTION: 0,
            Ability.INTELLIGENCE: 2,
            Ability.WISDOM: 2,
            Ability.CHARISMA: 3,
        },
        spell_slots={},
        cr="None",
        monster_type=_VESTIGE_MONSTER_TYPE[vestige_type],
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.SMALL,
        description=f"XP 0; PB equals your Proficiency Bonus (currently +{proficiency_bonus}).",
        ac_note="13 plus your Charisma modifier",
        hp_formula=f"4 + four times your Warlock level; {warlock_level}d6 Hit Dice",
        initiative_bonus=2,
        speed_ground_ft=5,
        speed_fly_ft=30,
        speed_special_rules="hover",
        hover=True,
        damage_resistances=[DamageTypeEntry(damage_types=[damage_type])],
        condition_immunities=[
            Condition.CHARMED,
            Condition.FRIGHTENED,
            Condition.PRONE,
        ],
        senses="Passive Perception 12",
        passive_perception=12,
        languages="Speaks the languages you know",
        traits=[
            MonsterAbility(
                name="Pact Bond",
                description=f"Add your Proficiency Bonus (+{proficiency_bonus}) to any ability check or saving throw the vestige makes.",
            )
        ],
        actions=[
            MonsterAbility(
                name="Vestige's Strike",
                description=(
                    f"Melee or Ranged Attack Roll: {spell_attack:+} (your spell attack modifier), reach 5 ft. or range 60 ft. "
                    f"Hit: {Dice(1, Die.D6) + (3 + charisma_modifier)} {damage_type.value} damage (1d6 + 3 plus your Charisma modifier)."
                ),
                combat_effects=(
                    CombatEffect(
                        roll=EffectRoll.ATTACK,
                        attack_bonus=spell_attack,
                        reach_ft=5,
                        range_ft=60,
                        damage=(
                            CombatDamage(
                                Dice(1, Die.D6) + 3 + charisma_modifier, damage_type
                            ),
                        ),
                    ),
                ),
            ),
        ],
        bonus_actions=[
            MonsterAbility(
                name=f"Divine Power (1/Day): {divine_power_name}",
                description=divine_power,
                per_day=1,
            ),
        ],
        reactions=[],
        legendary_actions=[],
        legendary_resistances=0,
        lair_actions=[],
        mythic_actions=[],
    )


def vestige_stat_block(
    character: CharacterView, vestige_type: WarlockVestigeType
) -> StatBlock:
    return StatBlock(_build_vestige(character, vestige_type))


class VestigeCompanion(Feature):
    def __init__(self, vestige_type: WarlockVestigeType):
        super().__init__(
            name="Vestige Companion",
            origin="Vestige Patron Warlock Level 3",
            usage_tags=["summon"],
        )
        self.vestige_type = vestige_type

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                f"A dying god's vestige manifests, drawing strength from your pact. Yours is {_with_article(self.vestige_type.value)}; you choose its look, which bears signs of its supernatural origin."
            ),
            Facts(
                (
                    (
                        "Loyalty",
                        "Friendly to you and your allies, and obeys you. It vanishes if you die.",
                    ),
                    (
                        "In combat",
                        "Acts on your turn. It moves and uses its Reaction on its own; its only action is Dodge unless you command it.",
                    ),
                    (
                        "Command",
                        "Bonus Action: it takes an action in its stat block or another action",
                    ),
                    (
                        "Attack",
                        "When you take the Attack action, sacrifice one of your attacks to have it take the Vestige's Strike action",
                    ),
                    (
                        "You're Incapacitated",
                        "It acts on its own and isn't limited to Dodge",
                    ),
                    (
                        "At 0 Hit Points",
                        "It disappears. A 1-minute magical ceremony manifests it again with full Hit Points within 5 feet of you.",
                    ),
                    (
                        "Dismiss",
                        "Magic action: send it to a pocket dimension, or call it back to an unoccupied space within 30 feet of you",
                    ),
                    (
                        "Left behind",
                        "Whatever it wore or carried, when it drops to 0 Hit Points or goes to the pocket dimension",
                    ),
                    (
                        "New form",
                        "When you finish a Long Rest, summon it within 5 feet of you in a new form, choosing its appearance and whether it's a Celestial, Fiend or Undead",
                    ),
                )
            ),
            vestige_stat_block(character, self.vestige_type),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The vestige manifests, drawing strength from your pact. It uses the Vestige Companion stat block and is a Celestial, Fiend, or Undead (choose when you gain this feature). You determine what the vestige looks like, but regardless of its form, the vestige bears features indicating its supernatural origin. For example, you might decide your vestige is an oversize floating skull etched with sigils, a circle of glowing runes, or a constantly shifting abstract shape. The vestige is Friendly to you and your allies and obeys your commands. It vanishes if you die.\n"
            "The Vestige in Combat. In combat, the vestige acts during your turn. It can move and use its Reaction on its own, but the only action it takes is the Dodge action unless you take a Bonus Action to command it to take an action in its stat block or some other action. You can also sacrifice one of your attacks when you take the Attack action to command the vestige to take the Vestige's Strike action. If you have the Incapacitated condition, the vestige acts on its own and isn't limited to the Dodge action.\n"
            "Disappearance of the Vestige. When the vestige drops to 0 Hit Points, it disappears. You can spend 1 minute performing a magical ceremony to manifest the vestige again; it reappears with its maximum Hit Points in an unoccupied space within 5 feet of you. As a Magic action, you can temporarily dismiss the vestige to a pocket dimension. As a Magic action while it is temporarily dismissed, you can cause the vestige to reappear in an unoccupied space within 30 feet of you. Whenever the vestige drops to 0 Hit Points or disappears into the pocket dimension, it leaves behind in its space anything it was wearing or carrying.\n"
            "Whenever you finish a Long Rest, you can summon the vestige in a new form, which appears in an unoccupied space within 5 feet of you. You choose its appearance and whether it is a Celestial, Fiend, or Undead. If the vestige is already manifested from this feature, its form changes to the new one.\n"
        )
        return description

    def stat_blocks(self, character: CharacterView) -> list[StatBlock]:
        return [vestige_stat_block(character, self.vestige_type)]

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def summons(self, character: CharacterView) -> list[SummonSpec]:
        return [
            SummonSpec(
                name=self.name,
                build=self._build_summon,
                # One vestige; "If the vestige is already manifested from
                # this feature, its form changes to the new one."
                when_full=WhenFull.REPLACES,
                # It doesn't end on a Long Rest; it can take a new form then.
                lifetime=SummonLifetime.UNTIL_DISMISSED,
                # "When the vestige drops to 0 Hit Points, it disappears."
                on_zero_hp=OnZeroHp.VANISHES,
                # "It vanishes if you die."
                drops_with_owner=True,
                # "In combat, the vestige acts during your turn" (the default
                # SummonTurn). It costs nothing (the default costs): a
                # 1-minute ceremony brings it back.
            )
        ]

    def _build_summon(
        self, character: CharacterView, ctx: SummonContext
    ) -> ExtendedCombatantData:
        # Its type changes only when a Long Rest ends, so it's the build's,
        # not a choice made when it's summoned.
        return _build_vestige(character, self.vestige_type)


class VestigeSpells(Feature):
    def __init__(self, domain: WarlockVestigeDomain):
        super().__init__(name="Vestige Spells", origin="Vestige Patron Warlock Level 3")
        self.domain = domain

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                f"You chose the {self.domain.value} Domain: its Domain Spells are Warlock spells for you, and from the Warlock level shown you always have them prepared."
            ),
            Table(
                ("Warlock level", "Spells"),
                tuple(
                    (str(level), ", ".join(spell.rules.name for spell in spells))
                    for level, spells in VESTIGE_DOMAIN_SPELLS[self.domain].items()
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic of your Vestige Companion ensures you always have certain spells ready. Select one of the following Cleric domains: Life, Light, Trickery, or War. The Domain Spells of your chosen domain are Warlock spells for you. When you reach a Warlock level equal to a Cleric level listed on the Domain Spells table for the domain you have chosen, you thereafter always have the listed spells prepared.\n"
            "For example, if you chose the War Domain for this feature, when you reach Warlock level 3, you would have the Guiding Bolt, Magic Weapon, Shield of Faith, and Spiritual Weapon spells prepared.\n"
            f"You chose the {self.domain.value} Domain."
        )
        return description


class VestigePower(Feature):
    def __init__(self):
        super().__init__(
            name="Vestige Power",
            origin="Vestige Patron Warlock Level 6",
            activation=FeatureActivation(range="30 Feet"),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Divine Power",
                        "Your vestige regains its use whenever you finish a Short or Long Rest or use Magical Cunning",
                    ),
                    (
                        "Resistance",
                        "While within 30 feet of your vestige, you resist the same damage types as it: Radiant (Celestial), Fire (Fiend) or Necrotic (Undead)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your Vestige Companion now regains its use of Divine Power whenever you finish a Short or Long Rest or when you use your Magical Cunning feature. In addition, while within 30 feet of your Vestige Companion, you have Resistance to the same damage types as the vestige."
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class VestigeRecovery(Feature):
    def __init__(self):
        super().__init__(
            name="Vestige Recovery",
            origin="Vestige Patron Warlock Level 10",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "Your Vestige Companion would drop to 0 Hit Points"),
                    ("Cost", "Expend a Pact Magic spell slot"),
                    (
                        "Effect",
                        "Its Hit Points change to its Hit Point maximum instead, and it teleports to an unoccupied space you can see within 30 feet of it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When your Vestige Companion would drop to 0 Hit Points, you can take a Reaction and expend a Pact Magic spell slot to instead change its Hit Points to its Hit Point maximum. The vestige then teleports to an unoccupied space you can see within 30 feet of it. Once you use this feature, you can't do so again until you finish a Long Rest."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class SemblanceOfLife(Feature):
    def __init__(self):
        super().__init__(
            name="Semblance of Life",
            origin="Vestige Patron Warlock Level 14",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="90 Feet",
            ),
            usage_tags=["buff", "summon"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "Help your Vestige Companion briefly shape-shift into a more powerful spirit form."
            ),
            Facts(
                (
                    ("Action", "Magic action, with the vestige within 90 feet of you"),
                    ("Duration", "1 hour"),
                    (
                        "Statistics",
                        "Replaced by the spirit's stat block (table below), at a spell level of half your Warlock level (round down; maximum level 9)",
                    ),
                    (
                        "Keeps",
                        "Its personality, Divine Power Bonus Action, Hit Points and Hit Point Dice",
                    ),
                    (
                        "Temporary Hit Points",
                        "Equal to the spirit form's Hit Points; any left vanish after 1 hour",
                    ),
                    ("Ends early", "When it has no Temporary Hit Points left"),
                )
            ),
            Table(
                ("Vestige", "Form", "Stat block (Player's Handbook)"),
                tuple(
                    (vestige_type.value, spirit, f"{spell} spell")
                    for vestige_type, (spirit, spell) in _SEMBLANCE_SPIRITS.items()
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Vestige Companion continues to grow in strength, and with your assistance, it can briefly adopt a more powerful form. Depending on the vestige's type, you can take a Magic action while the vestige is within 90 feet of you to shape-shift it for 1 hour into one of the following forms: Celestial Spirit (Celestial vestige; see the Summon Celestial spell in the Player's Handbook), Fiendish Spirit (Fiend vestige; see the Summon Fiend spell in the Player's Handbook), or Undead Spirit (Undead vestige; see the Summon Undead spell in the Player's Handbook). The vestige's game statistics are replaced by the spirit's stat block, and the spell's level is equal to half your Warlock level (round down; maximum level 9), but the vestige retains its personality, Divine Power Bonus Action, Hit Points, and Hit Point Dice.\n"
            "The vestige gains a number of Temporary Hit Points equal to the Hit Points of the spirit form. These Temporary Hit Points vanish if any remain after 1 hour, and the transformation ends early if it has no Temporary Hit Points left.\n"
            "Once you use this feature, you can't do so again until you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


def _add_domain_spells(data: Grants, domain: WarlockVestigeDomain, level: int) -> None:
    for spell in VESTIGE_DOMAIN_SPELLS[domain][level]:
        data.add_spell(spell, source="Vestige Spells")


@attr.dataclass
class WarlockVestigeLevel3(class_builder.SubclassLevel3):
    vestige_type: WarlockVestigeType
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(VestigeCompanion(self.vestige_type))
        data.add_feature(VestigeSpells(self.domain))
        _add_domain_spells(data, self.domain, 3)


@attr.dataclass
class WarlockVestigeLevel5(class_builder.SubclassLevel5):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 5)


@attr.dataclass
class WarlockVestigeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            VestigePower(),
            extends=VestigeCompanion,
        )


@attr.dataclass
class WarlockVestigeLevel7(class_builder.SubclassLevel7):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 7)


@attr.dataclass
class WarlockVestigeLevel9(class_builder.SubclassLevel9):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 9)


@attr.dataclass
class WarlockVestigeLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(VestigeRecovery())


@attr.dataclass
class WarlockVestigeLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SemblanceOfLife())


class WarlockVestigeCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_VESTIGE.value,
            skills=skills,
        )


class WarlockVestigeMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_VESTIGE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass.THE_VESTIGE,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockVestigeCustomStarterClassArgs,
    levels={
        3: WarlockVestigeLevel3,
        5: WarlockVestigeLevel5,
        6: WarlockVestigeLevel6,
        7: WarlockVestigeLevel7,
        9: WarlockVestigeLevel9,
        10: WarlockVestigeLevel10,
        14: WarlockVestigeLevel14,
    },
)
