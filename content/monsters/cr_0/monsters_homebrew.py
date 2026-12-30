from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.creatures.combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from engine.creatures.monster_abilities import (
    AttackSet,
    CreatureSpecies,
    MeleeAttack,
    MeleeOrRangedAttack,
    MonsterAbility,
    Multiattack,
    PackTactics,
    RangedAttack,
    SavingThrowEffect,
)
from rules.abilities import Ability, Skill
from rules.species import Species
from combat_effects.combat_effect import (
    CombatCondition,
    CombatEffect,
    CombatHitPoints,
    EffectRoll,
    TurnEdge,
    TurnOf,
    CombatDamage,
)
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.triggers import CombatTrigger, TriggerEvent


class Accursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Accursed",
            description="A creature that has been turned byt a curse, driven by a malevolent force.",
            hp=10,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 12,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 5,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 5,
            },
            saving_throws={},
            spell_slots={},
            cr="1/8",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="2d8+2",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[Condition.EXHAUSTION],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Maybe understands the language it knew in life but can't speak",
            traits=[],
            actions=[
                MeleeAttack(
                    name="Smash",
                    attack_bonus=3,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.BLUDGEONING),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class FreshAccursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Fresh Accursed",
            description="A newly risen Accursed, still reeling from the trauma of its death and the curse that binds it to this world.",
            hp=15,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 12,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1/4",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="4d6",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[Condition.EXHAUSTION],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Understands the language it knew in life but can't speak",
            traits=[],
            actions=[
                MonsterAbility(
                    name="1 x Mumbling the Curse",
                    description="Wisdom Save (DC 11): 11 (4d4+1) on failed. The Accursed is Prone after.",
                ),
                MeleeAttack(
                    name="Feeble Grasp",
                    attack_bonus=2,
                    reach_ft=5,
                    damage=(CombatDamage("1d4 + 1", DamageType.BLUDGEONING),),
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class PhysicalAccursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Physical Accursed",
            description="A more physically imposing Accursed, with a stronger body.",
            hp=13,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 12,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1/4",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="3d8+3",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[Condition.EXHAUSTION],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Understands the language it knew in life but can't speak",
            traits=[
                MonsterAbility(
                    name="Herd-Bound",
                    description="While within 5 feet of at least one other Accursed creature, the Accursed Brute has Advantage on saving throws against being frightened or charmed.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Smash",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.BLUDGEONING),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class ArmoredAccursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Armored Accursed",
            description="A more physically imposing Accursed, with a stronger body and some crude armor.",
            hp=22,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 13,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 7,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="5d8+5",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[Condition.EXHAUSTION, Condition.POISONED],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Maybe understands the language it knew in life but can't speak",
            traits=[
                MonsterAbility(
                    name="Herd-Bound",
                    description="While within 5 feet of at least one other Accursed creature, the Accursed Brute has Advantage on saving throws against being frightened and against effects that would move it against its will.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Accursed Warden",
                    attacks=(AttackSet(2, ("Rusted Halberd",)),),
                ),
                MeleeAttack(
                    name="Rusted Halberd",
                    attack_bonus=4,
                    reach_ft=10,
                    damage=(CombatDamage("1d10", DamageType.SLASHING),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class BrainBloatedAccursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Brain-Bloated Accursed",
            description="A grotesquely swollen Accursed whose enlarged brain has become a vessel for the Curse. It moves slowly, but seems disturbingly aware of its surroundings.",
            hp=18,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 8,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 15,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 8,
            },
            saving_throws={
                Ability.INTELLIGENCE: 4,
                Ability.WISDOM: 4,
            },
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.CONSTRUCT,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="4d8+2",
            speed_ground_ft=10,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[
                Condition.EXHAUSTION,
                Condition.POISONED,
            ],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="Maybe understands the language it knew in life but can't speak",
            traits=[
                MonsterAbility(
                    name="Horde Retaliation",
                    description="When a creature attacks the Brain-Bloated Accursed, each other living Accursed within 5 feet of the attacker can use its reaction to make one melee attack against that creature.",
                ),
                MonsterAbility(
                    name="Curse-Feeding Mind",
                    description="A creature that starts its turn within 10 feet of the Brain-Bloated Accursed must succeed on a DC 12 Intelligence saving throw or take 3 (1d6) Psychic damage and have Disadvantage on its next attack roll before the end of its turn.",
                ),
            ],
            actions=[
                RangedAttack(
                    name="Mind Shatter",
                    attack_bonus=4,
                    range_ft=30,
                    damage=(CombatDamage("1d8 + 1", DamageType.PSYCHIC),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class CurseHighAccursed(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Curse-High Accursed",
            description="An Accursed intoxicated by the immense vastness of the Curse. It experiences the Curse as overwhelming euphoria, laughing, smiling, and wandering through battle with manic delight.",
            hp=18,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 15,
            },
            saving_throws={
                Ability.CHARISMA: 4,
            },
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.FEY,
            monster_type_note="",
            alignment=Alignment.CHAOTIC_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="4d8",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERFORMANCE: 2,
                Skill.PERSUASION: 2,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[
                Condition.EXHAUSTION,
                Condition.CHARMED,
            ],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Maybe understands the language it knew in life but can't speak",
            traits=[
                MonsterAbility(
                    name="Curse-Drunk Euphoria",
                    description="The Curse-High Accursed has Advantage on saving throws against being frightened. Whenever it succeeds on such a saving throw, it laughs manically and can immediately move up to 10 feet without provoking opportunity attacks.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Manic Strike",
                    attack_bonus=3,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.BLUDGEONING),),
                ),
                MeleeAttack(
                    name="Clinging Euphoria",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.SLASHING),),
                    additional_ruling="The target must succeed on a DC 11 Strength or Dexterity saving throw or the Curse-High Accursed attaches to its back. While attached, it moves with the target, cannot be targeted separately, and the target's speed is halved. At the start of the Accursed's turn, the target takes 3 (1d6) Psychic damage. The target can use its action to make a DC 11 Strength (Athletics) or Dexterity (Acrobatics) check to detach it; an adjacent creature can instead make a DC 8 Strength (Athletics) check.",
                    hit_notes=(
                        "Also: The target must succeed on a DC 11 Strength or Dexterity saving throw or the Curse-High Accursed attaches to its back. While attached, it moves with the target, cannot be targeted separately, and the target's speed is halved. At the start of the Accursed's turn, the target takes 3 (1d6) Psychic damage. The target can use its action to make a DC 11 Strength (Athletics) or Dexterity (Acrobatics) check to detach it; an adjacent creature can instead make a DC 8 Strength (Athletics) check",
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


class HaratCR1_2(ExtendedCombatantData):
    """Young dwarf warrior of Stonehill, son of Clan Leader Harald. Built on the
    official Tough (CR 1/2) -- a single sturdy melee attack, no multiattack --
    with dwarven resilience and a stubbornness trait. Wields Thunder
    (content/items/weapons/magic.py): +1 to attack and damage,
    Bludgeoning or Thunder per hit. Thunder's Storm Charges only come from
    hits with its twin, Lightning, so they're left off the stat block.
    First of three tiers that level up with the party: grows into
    HaratCR1 (CR 1) and HaratCR2 (CR 2)."""

    def __init__(self):
        super().__init__(
            combatant_type="Harat, Son of Harald",
            description="Young, headstrong heir of Harald, Clan Leader of the Stonehill dwarves. Too stubborn to retreat, too proud to ask for help.",
            hp=16,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 9,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Harat", use_article=False),
            alignment=Alignment.LAWFUL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="chain shirt",
            hp_formula="3d8 + 3",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 4},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Common, Dwarvish",
            traits=[
                MonsterAbility(
                    name="Stubborn as Stone",
                    description="Harat has Advantage on saving throws against the Charmed and Frightened conditions, and on Strength checks and saving throws made to resist being shoved, moved, or knocked Prone.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Thunder",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 3", DamageType.BLUDGEONING),),
                    additional_ruling="Harat can choose to deal Thunder damage instead of Bludgeoning damage.",
                    hit_notes=(
                        "Also: Harat can choose to deal Thunder damage instead of Bludgeoning damage",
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


class DwarfLifeCleric(ExtendedCombatantData):
    """Healer: a simplified level 3 Life Domain Cleric (Dwarf). Its healing
    numbers already include Disciple of Life (+3 Hit Points per heal)."""

    def __init__(self):
        super().__init__(
            combatant_type="Dwarf Life Cleric",
            hp=18,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 8,
                Ability.CONSTITUTION: 10,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf, Cleric",
            species=CreatureSpecies(Species.DWARF, "cleric"),
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="scale mail",
            hp_formula="4d8",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.INSIGHT: 3,
                Skill.MEDICINE: 3,
                Skill.RELIGION: 1,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 11",
            passive_perception=11,
            languages="Common, Dwarvish",
            traits=[],
            actions=[
                SavingThrowEffect(
                    name="Sacred Flame",
                    ability=Ability.DEXTERITY,
                    dc=11,
                    target="one creature the cleric can see within 60 feet",
                    damage=(CombatDamage("1d8", DamageType.RADIANT),),
                    success_effect="No damage.",
                ),
                MonsterAbility(
                    name="Life Domain Magic",
                    description="The cleric uses one of the following, each once per day. Cure Wounds: it touches a creature, which regains 13 (2d8 + 4) Hit Points. Bless: up to three creatures it can see within 30 feet add 1d4 to their attack rolls and saving throws for 1 minute (Concentration). Preserve Life: it presents its holy symbol and restores 15 Hit Points, divided as it chooses among any number of Bloodied creatures within 30 feet of it (which can include itself); a creature can't be restored to more than half its Hit Point maximum this way.",
                    combat_effects=(
                        CombatEffect(
                            name="Cure Wounds",
                            healing=CombatHitPoints("2d8 + 4"),
                            notes=("Once per day.",),
                        ),
                        CombatEffect(
                            name="Bless",
                            conditions=(CombatCondition("Bless", duration_seconds=60),),
                            concentration=True,
                            spell="Bless",
                            notes=(
                                "Once per day. Up to three creatures within 30 feet"
                                " add 1d4 to their attack rolls and saving throws.",
                            ),
                        ),
                        CombatEffect(
                            name="Preserve Life",
                            healing=CombatHitPoints(),  # 15 shared out as the cleric chooses
                            notes=(
                                "Once per day. 15 Hit Points shared among Bloodied"
                                " creatures within 30 feet, none above half its"
                                " Hit Point maximum: type each one's share, a"
                                " target at a time.",
                            ),
                        ),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Healing Word (2/Day)",
                    description="One creature the cleric can see within 60 feet regains 9 (2d4 + 4) Hit Points.",
                    per_day=2,
                    combat_effects=(
                        CombatEffect(healing=CombatHitPoints(dice="2d4 + 4")),
                    ),
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class ElfDruidOfTheLand(ExtendedCombatantData):
    """Control: a simplified level 3 Circle of the Land Druid (Elf, Polar
    land). Locks targets down with Hold Person and Entangle, slows with Ray of
    Frost, and spends Wild Shape on Land's Aid."""

    def __init__(self):
        super().__init__(
            combatant_type="Elf Druid of the Land",
            hp=18,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 10,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Elf, Druid",
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="leather armor",
            hp_formula="4d8",
            speed_ground_ft=35,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.NATURE: 1,
                Skill.PERCEPTION: 3,
                Skill.SURVIVAL: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 13",
            darkvision_ft=60,
            passive_perception=13,
            languages="Common, Druidic, Elvish",
            traits=[
                MonsterAbility(
                    name="Fey Ancestry",
                    description="The druid has Advantage on saving throws it makes to avoid or end the Charmed condition.",
                ),
            ],
            actions=[
                RangedAttack(
                    name="Ray of Frost",
                    attack_bonus=3,
                    range_ft=60,
                    damage=(CombatDamage("1d8", DamageType.COLD),),
                    additional_ruling="The target's Speed is reduced by 10 feet until the start of the druid's next turn.",
                    hit_notes=(
                        "Also: The target's Speed is reduced by 10 feet until the start of the druid's next turn",
                    ),
                ),
                MonsterAbility(
                    name="Circle of the Land Magic",
                    description="The druid uses one of the following. Hold Person (1/Day): one Humanoid it can see within 60 feet must succeed on a DC 11 Wisdom saving throw or have the Paralyzed condition for 1 minute (Concentration), repeating the save at the end of each of its turns and ending the effect on itself on a success. Entangle (1/Day): each creature in a 20-foot square of ground within 90 feet must succeed on a DC 11 Strength saving throw or have the Restrained condition for 1 minute (Concentration); a Restrained creature can take an action to make a DC 11 Strength (Athletics) check, ending the condition on itself on a success, and the area is Difficult Terrain for the duration. Land's Aid (2/Day): each creature of its choice in a 10-foot-radius Sphere centered on a point within 60 feet makes a DC 11 Constitution saving throw, taking 7 (2d6) Necrotic damage on a failure or half as much on a success, and one creature of its choice in the area regains 7 (2d6) Hit Points.",
                    combat_effects=(
                        CombatEffect(
                            healing=CombatHitPoints(dice="2d6"),
                            area=CombatArea(
                                CombatAreaShape.CUBE, 20, point_within_ft=60
                            ),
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


class Child(ExtendedCombatantData):
    """A young child travelling with the party as a noncombatant ally (Mira in
    the Time Loop PR oneshot). Scaled down from the official Commoner, with
    its Club taken away: it can't attack. monster_score.py still puts it at
    0.44 for CR 0."""

    def __init__(self):
        super().__init__(
            combatant_type="Child",
            description="A small, wide-eyed child who follows the party everywhere and is no use at all in a fight.",
            hp=3,
            ac=11,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 6,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 10,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="0",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="",
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="",
            hp_formula="1d6",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.STEALTH: 3},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Common",
            traits=[
                MonsterAbility(
                    name="Just a Child",
                    description="The child can't take the Attack action or make attack rolls. On its turn it can still move and take the Dash, Disengage, Dodge, Help, Hide or Search action.",
                ),
            ],
            actions=[],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class TyrDwarfOfStonehill(ExtendedCombatantData):
    """A dwarf of Stonehill who fights alongside the party. Not a warrior by
    trade: a single dagger, melee or thrown, and Pack Tactics to make the
    most of standing beside his friends."""

    def __init__(self):
        super().__init__(
            combatant_type="Tyr, Dwarf of Stonehill",
            description="A dwarf of the Stonehill clan and a friend of the party. No warrior, but he won't leave his companions to fight alone.",
            hp=16,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Tyr", use_article=False),
            alignment=Alignment.NEUTRAL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="leather armor",
            hp_formula="3d8 + 3",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Common, Dwarvish",
            traits=[
                PackTactics(creature_name="dwarf"),
            ],
            actions=[
                MeleeOrRangedAttack(
                    name="Dagger",
                    attack_bonus=4,
                    range_ft=20,
                    long_range_ft=60,
                    damage=(CombatDamage("1d4 + 2", DamageType.PIERCING),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class NutcrackerSoldier(ExtendedCombatantData):
    """A toy nutcracker from an old Christmas present, twisted by Krampus into
    a marching wooden soldier ("A Christmas Guest" one-shot)."""

    def __init__(self):
        super().__init__(
            combatant_type="Nutcracker Soldier",
            description="A painted wooden nutcracker in a red coat and tall black hat, its sabre raised. It marches in step with its comrades, and its great jaw snaps at anyone who comes close.",
            hp=13,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 6,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.CONSTRUCT,
            monster_type_note="",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="painted wood",
            hp_formula="3d6 + 3",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[
                DamageTypeEntry(damage_types=[DamageType.FIRE], note=""),
            ],
            damage_resistances=[],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.CHARMED,
                Condition.EXHAUSTION,
                Condition.POISONED,
            ],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="understands Common but can't speak",
            traits=[
                PackTactics(creature_name="nutcracker"),
            ],
            actions=[
                MeleeAttack(
                    name="Toy Sabre",
                    attack_bonus=5,
                    damage=(CombatDamage("2d6 + 3", DamageType.SLASHING),),
                ),
                RangedAttack(
                    name="Toy Musket",
                    attack_bonus=3,
                    range_ft=40,
                    long_range_ft=120,
                    damage=(CombatDamage("1d10 + 1", DamageType.PIERCING),),
                ),
            ],
            bonus_actions=[],
            reactions=[
                MonsterAbility(
                    name="Snapping Jaw",
                    description="Trigger: A creature the nutcracker can see enters a space within 5 feet of it. Response: Melee Attack Roll: +5, reach 5 ft. Hit: 5 (1d4 + 3) Piercing damage.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("1d4 + 3", DamageType.PIERCING),),
                            reach_ft=5,
                        ),
                    ),
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class PossessedTeddyBear(ExtendedCombatantData):
    """A stuffed bear from an old Christmas present, possessed by Krampus's
    twisted magic ("A Christmas Guest" one-shot). It wants a hug, and won't
    let go."""

    def __init__(self):
        super().__init__(
            combatant_type="Possessed Teddy Bear",
            description="A worn, much-loved teddy bear with stitched-on button eyes. Something else looks out through them now, and its soft arms squeeze far too hard.",
            hp=13,
            ac=10,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 6,
            },
            saving_throws={},
            spell_slots={},
            cr="1/4",
            monster_type=MonsterType.CONSTRUCT,
            monster_type_note="",
            alignment=Alignment.CHAOTIC_NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="",
            hp_formula="3d6 + 3",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=20,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.BLUDGEONING], note=""),
            ],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.CHARMED,
                Condition.EXHAUSTION,
                Condition.POISONED,
            ],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="",
            traits=[
                MonsterAbility(
                    name="False Appearance",
                    description="While the teddy bear is motionless, it is indistinguishable from an ordinary stuffed toy.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Creepy Hug",
                    attack_bonus=4,
                    damage=(CombatDamage("1d8 + 2", DamageType.BLUDGEONING),),
                    additional_ruling="If the target is a Medium or smaller creature, it has the Grappled condition (escape DC 11). Until the grapple ends, the teddy bear can't hug another creature, and it has Advantage on attack rolls against the grappled target.",
                    extra_effects=(
                        CombatEffect(
                            name="Creepy Hug: Grappled",
                            conditions=(CombatCondition(Condition.GRAPPLED),),
                            spends_use=False,
                            notes=("Escape DC 11.",),
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Creepy Hug",
                                largest_target=CreatureSize.MEDIUM,
                            ),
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


class MischievousChristmasElf(ExtendedCombatantData):
    """A little fey prankster that came out of an old Christmas present,
    its harmless mischief twisted mean by Krampus ("A Christmas Guest"
    one-shot)."""

    def __init__(self):
        super().__init__(
            combatant_type="Mischievous Christmas Elf",
            description="A grinning elf no taller than a child, in a green jerkin and a hat with a jingling bell. It darts in, jabs with a sharpened candy cane and is gone again, trailing tinsel.",
            hp=10,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 6,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 10,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="1/2",
            monster_type=MonsterType.FEY,
            monster_type_note="",
            alignment=Alignment.CHAOTIC_NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="",
            hp_formula="3d6",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.STEALTH: 5, Skill.SLEIGHT_OF_HAND: 5},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="Common, Sylvan",
            traits=[
                MonsterAbility(
                    name="Slippery Prankster",
                    description="The elf doesn't provoke Opportunity Attacks, and it can move through the space of any creature larger than it.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Candy-Cane Jab",
                    attack_bonus=5,
                    damage=(CombatDamage("1d10 + 3", DamageType.PIERCING),),
                ),
                SavingThrowEffect(
                    name="Tangling Tinsel",
                    ability=Ability.DEXTERITY,
                    dc=11,
                    target="one creature the elf can see within 30 feet",
                    failure_effect="The target has the Restrained condition until the end of its next turn.",
                    failure_conditions=(
                        CombatCondition(
                            Condition.RESTRAINED,
                            until=(TurnEdge.END, TurnOf.TARGET),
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


class WrappedPresent(ExtendedCombatantData):
    """An unopened Christmas present that rattles and shakes with the toy
    trapped inside ("A Christmas Guest" one-shot). The party breaks these
    before the toys get out."""

    def __init__(self):
        super().__init__(
            combatant_type="Wrapped Present",
            description="A box in faded wrapping paper and a dusty red ribbon, rattling and hopping as something inside scratches to get out.",
            hp=7,
            ac=11,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 8,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 5,
            },
            saving_throws={},
            spell_slots={},
            cr="0",
            monster_type=MonsterType.CONSTRUCT,
            monster_type_note="",
            alignment=Alignment.UNALIGNED,
            size=CreatureSize.SMALL,
            ac_note="",
            hp_formula="2d6",
            speed_ground_ft=15,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.BLINDED,
                Condition.CHARMED,
                Condition.EXHAUSTION,
                Condition.POISONED,
            ],
            senses="blindsight 10 ft. (blind beyond this radius), Passive Perception 10",
            blindsight_ft=10,
            blind_beyond=True,
            passive_perception=10,
            languages="",
            traits=[
                MonsterAbility(
                    name="Something Waiting Inside",
                    description="An enchanted toy waits inside the present. At the end of the present's third turn, the present tears open and the toy climbs out: the present is gone, and a Nutcracker Soldier, Possessed Teddy Bear or Mischievous Christmas Elf (the GM's choice) takes its place and rolls Initiative. If the present drops to 0 Hit Points before then, the toy inside is destroyed with it.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Jack-in-the-Box",
                    attack_bonus=3,
                    damage=(CombatDamage("1d4 + 1", DamageType.BLUDGEONING),),
                    additional_ruling="A spring-loaded fist bursts out of a slit in the paper and snaps back inside.",
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


MONSTERS: tuple[type[ExtendedCombatantData], ...] = (
    Accursed,
    ArmoredAccursed,
    BrainBloatedAccursed,
    Child,
    CurseHighAccursed,
    DwarfLifeCleric,
    ElfDruidOfTheLand,
    FreshAccursed,
    HaratCR1_2,
    MischievousChristmasElf,
    NutcrackerSoldier,
    PhysicalAccursed,
    PossessedTeddyBear,
    TyrDwarfOfStonehill,
    WrappedPresent,
)
