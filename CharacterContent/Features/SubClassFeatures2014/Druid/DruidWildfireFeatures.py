from Core.Definitions import Ability
from Core.Definitions import Condition, CreatureSize
from Model.Creatures.Combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from Model.Content.CombatArea import CombatArea, CombatAreaShape
from Model.Content.CombatEffect import CombatDamage, CombatEffect, EffectRoll
from Model.Creatures.MonsterAbilities import MonsterAbility
from Core.Definitions import Die
from Core.Dice import Dice
from Core.Definitions import CharacterClass, DamageType
from Model.Content.Feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from Presentation.CreatureStatBlocks import format_creature_stat_block
from Core.Rules import (
    MAX_PROFICIENCY_BONUS,
    SPELL_SAVE_DC_BASE,
    levels_gained,
    proficiency_bonus,
)
from Model.View import CharacterView
from Model.Content.FeatureText import (
    Block,
    Facts,
    Paragraph,
    StatBlock,
    Table,
    dc_formula,
)
from Model.Content.Summons import (
    OnZeroHp,
    SummonContext,
    SummonCost,
    SummonLifetime,
    SummonSpec,
    WhenFull,
)


def _build_wildfire_spirit(
    druid_level: int, proficiency_bonus: int, spell_attack_modifier: int
) -> ExtendedCombatantData:
    flame_seed_description = (
        f"Ranged Weapon Attack: {spell_attack_modifier:+} to hit, range 60 ft., one target you can see. "
        f"Hit: 1d6 + {proficiency_bonus} Fire damage."
    )
    fiery_teleportation_description = (
        "The spirit and each willing creature of your choice within 5 feet of it teleport up to 15 feet to "
        "unoccupied spaces you can see. Then each creature within 5 feet of the space that the spirit left must "
        f"succeed on a Dexterity saving throw against your spell save DC or take 1d6 + {proficiency_bonus} Fire damage."
    )

    return ExtendedCombatantData(
        combatant_type="Wildfire Spirit",
        hp=5 + (5 * druid_level),
        ac=13,
        temp_hp=0,
        conditions=[],
        ability_scores={
            Ability.STRENGTH: 10,
            Ability.DEXTERITY: 14,
            Ability.CONSTITUTION: 14,
            Ability.INTELLIGENCE: 13,
            Ability.WISDOM: 15,
            Ability.CHARISMA: 11,
        },
        saving_throws={},
        spell_slots={},
        cr="—",
        monster_type=MonsterType.ELEMENTAL,
        alignment=Alignment.UNALIGNED,
        size=CreatureSize.SMALL,
        ac_note="natural armor",
        hp_formula=f"5 + five times your druid level ({druid_level})",
        speed_ground_ft=30,
        speed_fly_ft=30,
        speed_special_rules="hover",
        hover=True,
        damage_immunities=[DamageTypeEntry(damage_types=[DamageType.FIRE])],
        condition_immunities=[
            Condition.CHARMED,
            Condition.FRIGHTENED,
            Condition.GRAPPLED,
            Condition.PRONE,
            Condition.RESTRAINED,
        ],
        senses="Darkvision 60 ft., Passive Perception 12",
        darkvision_ft=60,
        passive_perception=12,
        languages="Understands the languages you speak",
        traits=[],
        actions=[
            MonsterAbility(
                name="Flame Seed",
                description=flame_seed_description,
                combat_effects=(
                    CombatEffect(
                        roll=EffectRoll.ATTACK,
                        attack_bonus=spell_attack_modifier,
                        range_ft=60,
                        damage=(
                            CombatDamage(
                                Dice(1, Die.D6) + proficiency_bonus, DamageType.FIRE
                            ),
                        ),
                    ),
                ),
            ),
            MonsterAbility(
                name="Fiery Teleportation",
                description=fiery_teleportation_description,
                combat_effects=(
                    CombatEffect(
                        roll=EffectRoll.SAVE,
                        save_ability=Ability.DEXTERITY,
                        dc=SPELL_SAVE_DC_BASE + spell_attack_modifier,
                        damage=(
                            CombatDamage(
                                Dice(1, Die.D6) + proficiency_bonus, DamageType.FIRE
                            ),
                        ),
                        notes=(
                            "Each creature within 5 feet of the space the spirit"
                            " left; first move the spirit and the willing"
                            " creatures within 5 feet of it up to 15 feet.",
                        ),
                        area=CombatArea(CombatAreaShape.EMANATION, 5),
                    ),
                ),
            ),
        ],
        bonus_actions=[],
        reactions=[],
        legendary_actions=[],
        legendary_resistances=0,
        lair_actions=[],
        mythic_actions=[],
    )


def _build_from_character(character: CharacterView) -> ExtendedCombatantData:
    druid_level = character.get_class_level(CharacterClass.DRUID)
    proficiency_bonus = character.get_proficiency_bonus()
    wisdom_modifier = character.get_wisdom_modifier()
    spell_attack_modifier = proficiency_bonus + wisdom_modifier
    return _build_wildfire_spirit(druid_level, proficiency_bonus, spell_attack_modifier)


def _build_summon(
    character: CharacterView, ctx: SummonContext
) -> ExtendedCombatantData:
    # Nothing is chosen when it's summoned.
    return _build_from_character(character)


def format_wildfire_spirit(character: CharacterView) -> str:
    return format_creature_stat_block(
        _build_from_character(character), retain_mental_abilities=False
    )


class CircleSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Circle Spells", origin="Circle of Wildfire Druid Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your bond with a wildfire spirit, a primal being of creation and destruction, grants you spells."
            ),
            Facts(
                (
                    ("Always prepared", "The spells below, from the Druid level shown"),
                    ("Prepared limit", "They don't count against your prepared spells"),
                    (
                        "Spell list",
                        "They're Druid spells for you, even if not on the Druid list",
                    ),
                )
            ),
            Table(
                ("Druid level", "Spells"),
                (
                    ("2", "Burning Hands, Cure Wounds"),
                    ("3", "Flaming Sphere, Scorching Ray"),
                    ("5", "Plant Growth, Revivify"),
                    ("7", "Aura of Life, Fire Shield"),
                    ("9", "Flame Strike, Mass Cure Wounds"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 2nd level, you have formed a bond with a wildfire spirit, a primal being of creation and destruction. Your link with this spirit grants you access to some spells when you reach certain levels in this class, as shown on the Circle of Wildfire Spells table.\n"
            "\n"
            "Once you gain access to one of these spells, you always have it prepared, and it doesn't count against the number of spells you can prepare each day. If you gain access to a spell that doesn't appear on the Druid Spell List, the spell is nonetheless a druid spell for you.\n"
            "Circle of Wildfire Spells\n"
            "Druid Level\tSpells\n"
            "2nd\tBurning Hands, Cure Wounds\n"
            "3rd\tFlaming Sphere, Scorching Ray\n"
            "5th\tPlant Growth, Revivify\n"
            "7th\tAura of Life, Fire Shield\n"
            "9th\tFlame Strike, Mass Cure Wounds"
        )
        return description


class SummonWildfireSpirit(Feature):
    def __init__(self):
        super().__init__(
            name="Summon Wildfire Spirit",
            origin="Circle of Wildfire Druid Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="30 Feet",
            ),
            usage_tags=["damage", "utility", "summon"],
            uses=FeatureUses(
                max_uses=1, regain_all=RegainedOn.OTHER, cadence_label="Wild Shape use"
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Summon the primal spirit bound to your soul instead of taking a beast form."
            ),
            Facts(
                (
                    ("Action", "Action"),
                    ("Cost", "One use of Wild Shape"),
                    ("Range", "An unoccupied space you can see within 30 feet"),
                    (
                        "Arrival",
                        f"Each other creature within 10 feet of it makes a Dexterity save against your spell save DC ({dc_formula(Ability.WISDOM)}) or takes 2d6 fire damage",
                    ),
                    (
                        "Lasts",
                        "1 hour, until it drops to 0 hit points, you summon it again, or you die",
                    ),
                    (
                        "Loyalty",
                        "Friendly to you and your companions, and obeys your commands",
                    ),
                    (
                        "In combat",
                        "Shares your initiative count and takes its turn right after yours. Its only action is Dodge unless you take a bonus action to command another action (from its stat block or any other). If you're incapacitated, it can take any action.",
                    ),
                )
            ),
            StatBlock(format_wildfire_spirit(character)),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can summon the primal spirit bound to your soul. As an action, you can expend one use of your Wild Shape feature to summon your wildfire spirit, rather than assuming a beast form.\n"
            "\n"
            "The spirit appears in an unoccupied space of your choice that you can see within 30 feet of you. Each creature within 10 feet of the spirit (other than you) when it appears must succeed on a Dexterity saving throw against your spell save DC or take 2d6 fire damage.\n"
            "\n"
            "The spirit is friendly to you and your companions and obeys your commands. See this creature's game statistics in the Wildfire Spirit stat block, which uses your proficiency bonus (PB) in several places. You determine the spirit's appearance. Some spirits take the form of a humanoid figure made of gnarled branches covered in flame, while others look like beasts wreathed in fire.\n"
            "\n"
            "In combat, the spirit shares your initiative count, but it takes its turn immediately after yours. The only action it takes on its turn is the Dodge action, unless you take a bonus action on your turn to command it to take another action. That action can be one in its stat block or some other action. If you are incapacitated, the spirit can take any action of its choice, not just Dodge.\n"
            "\n"
            "The spirit manifests for 1 hour, until it is reduced to 0 hit points, until you use this feature to summon the spirit again, or until you die.\n"
            "\n" + format_wildfire_spirit(character)
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.OTHER

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def summons(self, character: CharacterView) -> list[SummonSpec]:
        return [
            SummonSpec(
                name="Wildfire Spirit",
                build=_build_summon,
                # "The spirit manifests for 1 hour, until it is reduced to 0
                # hit points, until you use this feature to summon the spirit
                # again, or until you die."
                lifetime=SummonLifetime.DURATION,
                duration_seconds=60 * 60,
                when_full=WhenFull.REPLACES,
                on_zero_hp=OnZeroHp.VANISHES,
                drops_with_owner=True,
                # "In combat, the spirit shares your initiative count, but it
                # takes its turn immediately after yours" (the default
                # SummonTurn).
                # "you can expend one use of your Wild Shape feature to
                # summon your wildfire spirit".
                costs=(SummonCost(feature_use="Wild Shape"),),
            )
        ]


class EnhancedBond(Feature):
    def __init__(self):
        super().__init__(
            name="Enhanced Bond",
            origin="Circle of Wildfire Druid Level 6",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your bond with your wildfire spirit enhances your destructive and restorative spells."
            ),
            Facts(
                (
                    ("Requirement", "Your wildfire spirit is summoned"),
                    (
                        "Fire or healing",
                        "When you cast a spell that deals Fire damage or restores Hit Points, roll a d8 and add it to one damage or healing roll of the spell",
                    ),
                    (
                        "Origin",
                        "A spell with a range other than Self can originate from you or your wildfire spirit",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The bond with your wildfire spirit enhances your destructive and restorative spells. Whenever you cast a spell that deals fire damage or restores hit points while your wildfire spirit is summoned, roll a d8, and you gain a bonus equal to the number rolled to one damage or healing roll of the spell.\n"
            "\n"
            "In addition, when you cast a spell with a range other than self, the spell can originate from you or your wildfire spirit."
        )
        return description


class CauterizingFlames(Feature):
    def __init__(self):
        super().__init__(
            name="Cauterizing Flames",
            origin="Circle of Wildfire Druid Level 10",
            usage_tags=["heal", "damage"],
            activation=FeatureActivation(
                action_type="reaction",
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
            ),
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=10),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Paragraph("Turn death into flames that heal or burn."),
            Facts(
                (
                    (
                        "Flame",
                        "When a Small or larger creature dies within 30 feet of you or your wildfire spirit, a harmless spectral flame flickers in its space for 1 minute",
                    ),
                    ("Action", "Reaction"),
                    ("Trigger", "A creature you can see enters a flame's space"),
                    (
                        "Effect",
                        "Extinguish it to heal the creature or deal fire damage to it: 2d10 + Wisdom modifier",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        wisdom_modifier = character.get_ability_modifier(Ability.WISDOM)
        description = (
            "You gain the ability to turn death into magical flames that can heal or incinerate. When a Small or larger creature dies within 30 feet of you or your wildfire spirit, a harmless spectral flame springs forth in the dead creature's space and flickers there for 1 minute. When a creature you can see enters that space, you can use your reaction to extinguish the spectral flame there and either heal the creature or deal fire damage to it. "
            f"The healing or damage equals 2d10 + your Wisdom modifier ({wisdom_modifier}).\n"
            "\n"
            "You can use this reaction a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class BlazingRevival(Feature):
    def __init__(self):
        super().__init__(
            name="Blazing Revival",
            origin="Circle of Wildfire Druid Level 14",
            usage_tags=["heal"],
            activation=FeatureActivation(range="120 Feet"),
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Your bond with your wildfire spirit can save you from death."),
            Facts(
                (
                    (
                        "Trigger",
                        "You're reduced to 0 Hit Points and fall Unconscious while the spirit is within 120 feet",
                    ),
                    (
                        "Effect",
                        "The spirit drops to 0 Hit Points; you regain half your Hit Points and immediately rise to your feet",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The bond with your wildfire spirit can save you from death. If the spirit is within 120 feet of you when you are reduced to 0 hit points and thereby fall unconscious, you can cause the spirit to drop to 0 hit points. You then regain half your hit points and immediately rise to your feet.\n"
            "\n"
            "Once you use this feature, you can't use it again until you finish a long rest."
        )
        return description
