from content.items.weapons import WeaponProficiency
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.features.feature import (
    Feature,
    FeatureActivation,
    FeatureDice,
    FeatureUses,
    RegainedOn,
)
from engine.features.improvements import GrantWeaponProficiency
from engine.creatures.combatants import (
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from combat_effects.combat_effect import (
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    EffectRoll,
)
from engine.creatures.monster_abilities import MonsterAbility
from rules.dice import Die, Dice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    StatBlock,
    Table,
)
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonSpec,
    WhenFull,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.artificer.artificer import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ArtificerSubclass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ToolsOfTheTrade(Feature):
    def __init__(self):
        super().__init__(
            name="Tools of the Trade",
            origin="Battle Smith Artificer Level 3",
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Tool Proficiency",
                        "Smith's Tools, or another type of Artisan's Tools of your choice if you already have it",
                    ),
                    (
                        "Weapon Crafting",
                        "Crafting a nonmagical or magic weapon takes half the time",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            "Tool Proficiency. You gain proficiency with Smith's Tools. If you already have this proficiency, you gain proficiency with one other type of Artisan's Tools of your choice.\n"
            "Weapon Crafting. When you craft a nonmagical or magic weapon, the amount of time required to craft it is halved."
        )
        return description


class BattleSmithSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Battle Smith spells", origin="Battle Smith Artificer Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Artificer level shown, you always have these spells prepared."
            ),
            Table(
                ("Artificer level", "Spells"),
                (
                    ("3", "Heroism, Shield"),
                    ("5", "Shining Smite, Warding Bond"),
                    ("9", "Aura of Vitality, Conjure Barrage"),
                    ("13", "Aura of Purity, Fire Shield"),
                    ("17", "Banishing Smite, Mass Cure Wounds"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach an Artificer level specified in the Battle Smith Spells table, you thereafter always have the listed spells prepared.\n"
            "Battle Smith Spells\n"
            "Artificer Level	Spells\n"
            "3	Heroism, Shield\n"
            "5	Shining Smite, Warding Bond\n"
            "9	Aura of Vitality, Conjure Barrage\n"
            "13	Aura of Purity, Fire Shield\n"
            "17	Banishing Smite, Mass Cure Wounds"
        )
        return description


class BattleReady(Feature):
    def __init__(self):
        super().__init__(name="Battle Ready", origin="Battle Smith Artificer Level 3")

    def apply(self, ledger_writer: LedgerWriter):
        # "Weapon Knowledge. You gain proficiency with Martial weapons."
        GrantWeaponProficiency([WeaponProficiency.MARTIAL]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Arcane Empowerment",
                        "With a magic weapon, use Intelligence instead of Strength or Dexterity for attack and damage rolls",
                    ),
                    ("Weapon Knowledge", "Proficiency with Martial weapons"),
                    (
                        "Focus",
                        "Use a weapon you're proficient with as a Spellcasting Focus for your Artificer spells",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your combat training and your experiments with magic have paid off in two ways.\n"
            "Arcane Empowerment. When you attack with a magic weapon, you can use your Intelligence modifier, instead of your Strength or Dexterity modifier, for the attack and damage rolls.\n"
            "Weapon Knowledge. You gain proficiency with Martial weapons. You can use a weapon with which you have proficiency as a Spellcasting Focus for your Artificer spells."
        )
        return description


def _build_steel_defender(character: CharacterView) -> ExtendedCombatantData:
    artificer_level = character.get_class_level(CharacterClass.ARTIFICER)
    intelligence_modifier = character.get_intelligence_modifier()
    spell_attack = character.calculate_attack_bonus_for_ability(Ability.INTELLIGENCE)
    proficiency_bonus = character.get_proficiency_bonus()

    deflect = (
        "Trigger: A creature the defender can see within 5 feet of it makes an attack roll targeting a different creature. "
        "Response: The triggering creature makes the attack roll with Disadvantage."
    )
    if character.has_feature(ImprovedDefender):
        deflect += (
            f" The attacker takes {Dice(1, Die.D4) + intelligence_modifier} Force damage "
            "(Improved Deflection: 1d4 plus your Intelligence modifier)."
        )
    return ExtendedCombatantData(
        combatant_type="Steel Defender",
        hp=5 + 5 * artificer_level,
        ac=12 + intelligence_modifier,
        temp_hp=0,
        conditions=[],
        ability_scores={
            Ability.STRENGTH: 14,
            Ability.DEXTERITY: 12,
            Ability.CONSTITUTION: 14,
            Ability.INTELLIGENCE: 4,
            Ability.WISDOM: 10,
            Ability.CHARISMA: 6,
        },
        saving_throws={
            Ability.STRENGTH: 2,
            Ability.DEXTERITY: 1,
            Ability.CONSTITUTION: 2,
            Ability.INTELLIGENCE: -3,
            Ability.WISDOM: 0,
            Ability.CHARISMA: -2,
        },
        spell_slots={},
        cr="None",
        monster_type=MonsterType.CONSTRUCT,
        size=CreatureSize.MEDIUM,
        description=f"XP 0; PB equals your Proficiency Bonus (currently +{proficiency_bonus}).",
        hp_formula=f"5 + five times your Artificer level; {artificer_level}d8 Hit Dice",
        speed_ground_ft=40,
        damage_immunities=[DamageTypeEntry(damage_types=[DamageType.POISON])],
        condition_immunities=[
            Condition.CHARMED,
            Condition.EXHAUSTION,
            Condition.POISONED,
        ],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Understands the languages you know",
        traits=[
            MonsterAbility(
                name="Steel Bond",
                description=f"Add your Proficiency Bonus (+{proficiency_bonus}) to any ability check or saving throw the Steel Defender makes.",
            )
        ],
        actions=[
            MonsterAbility(
                name="Force-Empowered Rend",
                description=(
                    f"Melee Attack Roll: {spell_attack:+}, reach 5 ft. "
                    f"Hit: {Dice(1, Die.D8) + (2 + intelligence_modifier)} Force damage (1d8 + 2 plus your Intelligence modifier)."
                ),
                combat_effects=(
                    CombatEffect(
                        roll=EffectRoll.ATTACK,
                        attack_bonus=spell_attack,
                        reach_ft=5,
                        damage=(
                            CombatDamage(
                                Dice(1, Die.D8) + 2 + intelligence_modifier,
                                DamageType.FORCE,
                            ),
                        ),
                    ),
                ),
            ),
            MonsterAbility(
                name="Repair (3/Day)",
                description=(
                    "The defender, or one Construct or object it can see within 5 feet of it, regains Hit Points "
                    f"equal to {Dice(2, Die.D8) + intelligence_modifier} (2d8 plus your Intelligence modifier)."
                ),
                per_day=3,
                combat_effects=(
                    CombatEffect(
                        healing=CombatHitPoints(
                            Dice(2, Die.D8) + intelligence_modifier
                        ),
                        notes=(
                            "The defender, or one Construct or object it can see"
                            " within 5 feet of it.",
                        ),
                    ),
                ),
            ),
        ],
        bonus_actions=[],
        reactions=[MonsterAbility(name="Deflect Attack", description=deflect)],
        legendary_actions=[],
        legendary_resistances=0,
        lair_actions=[],
        mythic_actions=[],
    )


def _build_summon(
    character: CharacterView, ctx: SummonContext
) -> ExtendedCombatantData:
    # Nothing is chosen when it's created.
    return _build_steel_defender(character)


def steel_defender_stat_block(character: CharacterView) -> StatBlock:
    return StatBlock(_build_steel_defender(character))


class SteelDefender(Feature):
    def __init__(self):
        super().__init__(
            name="Steel Defender",
            origin="Battle Smith Artificer Level 3",
            usage_tags=["summon"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your tinkering has made you a companion. You choose its look and whether it has two legs or four; neither changes its statistics."
            ),
            Facts(
                (
                    (
                        "Loyalty",
                        "Friendly to you and your allies, and obeys you. It vanishes if you die.",
                    ),
                    (
                        "In combat",
                        "Acts on your turn. It moves and uses its Reaction on its own, but its only action is Dodge unless you take a Bonus Action to command it to take an action. If you have the Incapacitated condition, it acts on its own and isn't limited to Dodge.",
                    ),
                    (
                        "Revive",
                        "Magic action: touch it within 1 hour of its death and expend a spell slot. It returns to life after 1 minute with all its Hit Points.",
                    ),
                    (
                        "Replace",
                        "When you finish a Long Rest with Smith's Tools in hand, create a new one; the old one vanishes",
                    ),
                )
            ),
            steel_defender_stat_block(character),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your tinkering has borne you a companion, a Steel Defender (see the stat block). You determine the defender's appearance and whether it has two legs or four; your choices don't affect the defender's game statistics.\n"
            "The defender is Friendly to you and your allies and obeys you. It vanishes if you die.\n"
            "The Defender in Combat. In combat, the defender acts during your turn. It can move and take its Reaction on its own, but the only action it takes is the Dodge action unless you take a Bonus Action to command it to take an action. If you have the Incapacitated condition, the defender acts on its own and isn't limited to the Dodge action.\n"
            "Restoring or Replacing the Defender. If the defender has died within the last hour, you can take a Magic action to touch it and expend a spell slot. The defender returns to life after 1 minute with all its Hit Points restored.\n"
            "Whenever you finish a Long Rest, you can create a new defender if you have Smith's Tools in hand. If you already have a defender from this feature, the first one vanishes.\n"
        )
        return description

    def stat_blocks(self, character: CharacterView) -> list[StatBlock]:
        return [steel_defender_stat_block(character)]

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def summons(self, character: CharacterView) -> list[SummonSpec]:
        return [
            SummonSpec(
                name=self.name,
                build=_build_summon,
                # "Whenever you finish a Long Rest, you can create a new
                # defender ... If you already have a defender from this
                # feature, the first one vanishes."
                when_full=WhenFull.REPLACES,
                # It doesn't end on a Long Rest; one is made anew then.
                lifetime=SummonLifetime.UNTIL_DISMISSED,
                # "If the defender has died within the last hour, you can ...
                # expend a spell slot. The defender returns to life".
                on_zero_hp=OnZeroHp.DIES,
                # "It vanishes if you die."
                drops_with_owner=True,
                # "In combat, the defender acts during your turn" (the
                # default SummonTurn). It costs nothing (the default costs):
                # it's made at the end of a Long Rest.
            )
        ]


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="Battle Smith Artificer Level 5")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Attack action", "Attack twice instead of once"),
                    (
                        "Steel Defender",
                        "Forgo one of the attacks to command your Steel Defender to take the Force-Empowered Rend action",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack twice instead of once whenever you take the Attack action on your turn. You can forgo one of your attacks when you take the Attack action to command your Steel Defender to take the Force-Empowered Rend action."
        return description


ARCANE_JOLT_DICE = FeatureDice(
    "Arcane Jolt",
    (
        (9, "2d6"),
        (15, "4d6"),
    ),
    CharacterClass.ARTIFICER,
    note="Force damage or healing",
)


class ArcaneJolt(Feature):
    def __init__(self):
        super().__init__(
            name="Arcane Jolt",
            origin="Battle Smith Artificer Level 9",
            activation=FeatureActivation(range="30 Feet"),
            usage_tags=["damage", "heal"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Intelligence modifier.",
            ),
            dice=ARCANE_JOLT_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and the jolt dice are in the panel below.
        return [
            Paragraph("Channel magical energy through a strike."),
            Facts(
                (
                    (
                        "Trigger",
                        "You hit with an attack roll using a magic weapon, or your Steel Defender hits",
                    ),
                    ("Limit", "Once per turn"),
                )
            ),
            Option(
                "Destructive Energy",
                (
                    Facts(
                        (
                            (
                                "Damage",
                                "The target takes extra Arcane Jolt dice (see Dice below) Force damage",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Restorative Energy",
                (
                    Facts(
                        (
                            ("Range", "Within 30 feet of the target"),
                            ("Target", "One creature or object you can see"),
                            (
                                "Heal",
                                "It regains Arcane Jolt dice (see Dice below) Hit Points",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When either you hit a target with an attack roll using a magic weapon or your Steel Defender hits a target, you can channel magical energy through the strike to create one of the following effects:\n"
            "Destructive Energy. The target takes an extra 2d6 Force damage.\n"
            "Restorative Energy. Choose one creature or object you can see within 30 feet of the target. Healing energy flows into the chosen recipient, restoring 2d6 Hit Points to it.\n"
            "You can use this energy a number of times equal to your Intelligence modifier (minimum of once), but you can do so no more than once per turn. You regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_intelligence_modifier())


class ImprovedDefender(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Defender",
            origin="Battle Smith Artificer Level 15",
            usage_tags=["damage", "heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Improved Jolt",
                        "Arcane Jolt's extra damage and healing become 4d6",
                    ),
                    (
                        "Improved Deflection",
                        "When your Steel Defender uses Deflect Attack, the attacker takes 1d4 + Intelligence modifier Force damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Arcane Jolt and Steel Defender have become more powerful, granting these benefits.\n"
            "Improved Jolt. The extra damage and healing of your Arcane Jolt both increase to 4d6.\n"
            "Improved Deflection. Whenever your Steel Defender uses its Deflect Attack, the attacker takes Force damage equal to 1d4 plus your Intelligence modifier."
        )
        return description


@attr.dataclass
class ArtificerBattleSmithLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ToolsOfTheTrade())
        data.add_feature(BattleSmithSpells())
        data.add_feature(BattleReady())
        data.add_feature(SteelDefender())
        data.add_spell(Spells.Heroism)
        data.add_spell(Spells.Shield)


@attr.dataclass
class ArtificerBattleSmithLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ExtraAttack())
        data.add_spell(Spells.ShiningSmite)
        data.add_spell(Spells.WardingBond)


@attr.dataclass
class ArtificerBattleSmithLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArcaneJolt())
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.ConjureBarrage)


@attr.dataclass
class ArtificerBattleSmithLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.FireShield)


@attr.dataclass
class ArtificerBattleSmithLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ImprovedDefender(),
            extends=ArcaneJolt,
        )


@attr.dataclass
class ArtificerBattleSmithLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BanishingSmite)
        data.add_spell(Spells.MassCureWounds)


class ArtificerBattleSmithCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.BATTLE_SMITH.value,
            skills=skills,
        )


class ArtificerBattleSmithMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.BATTLE_SMITH.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ArtificerSubclass.BATTLE_SMITH,
    character_class=CharacterClass.ARTIFICER,
    args_class=ArtificerBattleSmithCustomStarterClassArgs,
    levels={
        3: ArtificerBattleSmithLevel3,
        5: ArtificerBattleSmithLevel5,
        9: ArtificerBattleSmithLevel9,
        13: ArtificerBattleSmithLevel13,
        15: ArtificerBattleSmithLevel15,
        17: ArtificerBattleSmithLevel17,
    },
)
