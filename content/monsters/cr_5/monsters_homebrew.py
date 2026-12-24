from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.abilities import Skill, Ability
from engine.creatures.combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from engine.creatures.monster_abilities import (
    CreatureSpecies,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    RangedAttack,
    SavingThrowEffect,
)
from rules.species import Species
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    CombatPush,
    EffectRoll,
    TurnEdge,
    TurnOf,
)
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.triggers import CombatTrigger, TriggerEvent


class TheChoirmasterOfHollowHymns(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="The Choirmaster of Hollow Hymns",
            hp=84,
            ac=14,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 12,
                Ability.WISDOM: 16,
                Ability.CHARISMA: 12,
            },
            saving_throws={
                Ability.CONSTITUTION: 5,
                Ability.WISDOM: 3,
            },
            spell_slots={},
            cr="5",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Cultist",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="ragged vestments and a bone gorget",
            hp_formula="13d8 + 26",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERFORMANCE: 6,
                Skill.RELIGION: 4,
                Skill.PERCEPTION: 6,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(
                    damage_types=[DamageType.NECROTIC],
                    note="from the curse's lingering touch",
                ),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.FRIGHTENED],
            senses="darkvision 60 ft., Passive Perception 16",
            darkvision_ft=60,
            passive_perception=16,
            languages="Common, Deep Speech (cannot speak any language aloud)",
            traits=[
                MonsterAbility(
                    name="Legendary Resistance (1/Day)",
                    description="If the Choirmaster fails a saving throw, he can choose to succeed instead.",
                    per_day=1,
                ),
                MonsterAbility(
                    name="Curse-Marked",
                    description="The Choirmaster's throat was carved open by his own hand the night he first mimicked Noc'tra and lived. He has Resistance to Necrotic damage and cannot be Frightened.",
                ),
                MonsterAbility(
                    name="Throat-Strain",
                    description="The Choirmaster's voice is an instrument played upon his own ruined throat, and every note costs him blood. Each time he uses Warding Rasp or Hollow Hymn, he gains one stack of Throat-Strain (maximum 5 stacks). At the start of each of his turns, he takes 1d6 Necrotic damage per stack of Throat-Strain he has, and while he has 3 or more stacks he has Disadvantage on Constitution saving throws as the wound threatens to tear open fully. If this damage would reduce the Choirmaster to 0 Hit Points, he instead drops to 1 Hit Point, loses all stacks of Throat-Strain, and can't use Warding Rasp or Hollow Hymn again until he finishes a Short or Long Rest, his instrument silenced along with his throat.",
                    at_turn_start="At the start of each of his turns, he takes 1d6 Necrotic damage per stack of Throat-Strain he has, and while he has 3 or more stacks he has Disadvantage on Constitution saving throws as the wound threatens to tear open fully.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Choirmaster",
                    attacks_text="two Hooked Bow attacks",
                ),
                MonsterAbility(
                    name="Hooked Bow",
                    description="Melee Attack Roll: +6, reach 5 ft. Hit: 10 (1d8 + 3) Slashing damage plus 4 (1d8) Necrotic damage as the curse bleeds from his own throat into the wound.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=6,
                            damage=(
                                CombatDamage("1d8 + 3", DamageType.SLASHING),
                                CombatDamage("1d8", DamageType.NECROTIC),
                            ),
                            notes=(
                                "Also: as the curse bleeds from his own throat into the wound",
                            ),
                            reach_ft=5,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Warding Rasp (Recharge 5-6)",
                    description="The Choirmaster drags the hooked bow across his throat, and a broken fragment of Noc'tra tears free in a 20-foot Cone. Each creature in the area must make a DC 14 Wisdom saving throw, taking 17 (5d6) Psychic damage and gaining the Frightened condition until the end of the Choirmaster's next turn on a failed save, or half as much damage only on a successful one. The Choirmaster then gains one stack of Throat-Strain (see Throat-Strain).",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.CONE, 20)),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Hollow Hymn",
                    description="The Choirmaster draws his hooked bow across his own ruined throat, producing a warped, layered tone woven from fragments of Noc'tra that carries far beyond any living voice. Every Accursed within 120 feet that can hear the tone joins the choir: the Choirmaster chooses any number of them, and for each he can either have it move up to its Speed to a point he designates and then make one melee attack, or simply reposition it up to its Speed toward a point he designates, reshaping the choir's formation exactly as he wills, per the Accursed's Directed by the Faithful trait. Until the start of the Choirmaster's next turn, every Accursed he directed this way has Advantage on attack rolls, their broken bodies moving in perfect, horrible unison to his voice. The Choirmaster then gains one stack of Throat-Strain (see Throat-Strain).",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=1,
            lair_actions=[],
            mythic_actions=[],
        )


class MiraPrincessOfTheLoop(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Mira, Princess of the Loop",
            description="A princess who dabbled in power and ancient magic beyond imagination, and the reason the kingdom is trapped in a time loop. She fights beside the Warrior (Mirelle's stat block): she marks a target for its greatsword, teleports it into reach, and rewinds the blows it takes, recharging its Golden Arc. A boss exception to the 4-ability house rule: Multiattack, Eldritch Blast and Stutter Time are separate actions so the combat UI rolls each.",
            hp=99,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 18,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 14,
            },
            saving_throws={},
            spell_slots={},
            cr="5",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Wizard",
            alignment=Alignment.CHAOTIC_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="a gown of frozen moments",
            hp_formula="18d8 + 18",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.ARCANA: 10,
                Skill.INSIGHT: 5,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(
                    damage_types=[DamageType.PSYCHIC],
                    note="",
                ),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.CHARMED],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="Common and most other languages",
            traits=[
                MonsterAbility(
                    name="Fractured Timeline",
                    description="If Mira fails a saving throw, she rewinds to the moment before and succeeds instead (Legendary Resistance, 2/Day). The first time she is Bloodied, two illusory duplicates of her from other loops appear in unoccupied spaces she can see within 30 feet of her. Each has AC 15 and 1 Hit Point, and vanishes when it takes damage or when Mira dies. At the end of each of Mira's turns, each duplicate makes one Eldritch Blast attack.",
                    uses_ability="Eldritch Blast",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Mira",
                    attacks_text="two attacks, using Eldritch Blast or Stutter Time in any combination",
                    use_article=False,
                ),
                RangedAttack(
                    name="Eldritch Blast",
                    attack_bonus=7,
                    range_ft=120,
                    damage=(CombatDamage("2d6 + 4", DamageType.FORCE),),
                ),
                SavingThrowEffect(
                    name="Stutter Time",
                    ability=Ability.WISDOM,
                    dc=15,
                    target="one creature Mira can see within 60 feet",
                    damage=(CombatDamage("2d8", DamageType.PSYCHIC),),
                    failure_conditions=(CombatCondition("Stutter Time"),),
                    save_notes=(
                        "Slowed: its Speed is halved, it can't take Bonus"
                        " Actions or Reactions, and it takes 3 (1d6)"
                        " Psychic damage each time it takes an action.",
                        "Another creature can end it early by touching it"
                        " as an action.",
                    ),
                    repeat_save=True,
                    failure_effect="and the target is slowed: its Speed is halved, it can't take Bonus Actions or Reactions, and it takes 3 (1d6) Psychic damage each time it takes an action",
                    success_effect="No effect.",
                    extra_ruling="A slowed target repeats the save at the end of each of its turns, ending the effect on a success, and another creature can end it early by touching it as an action.",
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Temporal Shift",
                    description="Mira marks one creature she can see within 120 feet until the start of her next turn; attack rolls against it have Advantage. She can then teleport herself, or one willing ally she can see within 60 feet of her, up to 30 feet to an unoccupied space she can see.",
                    combat_effects=(
                        CombatEffect(
                            conditions=(
                                CombatCondition(
                                    "Temporal Shift",
                                    until=(TurnEdge.START, TurnOf.SOURCE),
                                ),
                            ),
                            notes=(
                                "Attack rolls against it have Advantage.",
                                "Then Mira can teleport herself, or a willing ally"
                                " within 60 feet, up to 30 feet: move them by hand.",
                            ),
                        ),
                    ),
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Rewind (2/Day)",
                    description="Trigger: Mira or an ally she can see within 60 feet of her takes damage. Response: Mira turns the moment back. The creature has Resistance to that damage and gains 10 Temporary Hit Points, and one of its abilities with a Recharge recharges.",
                    combat_effects=(
                        CombatEffect(
                            temp_hp=CombatHitPoints("10"),
                            notes=(
                                "It has Resistance to the damage that set this"
                                " off: heal back half of it by hand.",
                                "One of its abilities with a Recharge recharges.",
                            ),
                        ),
                    ),
                    per_day=2,
                ),
            ],
            legendary_actions=[],
            legendary_resistances=2,
            lair_actions=[],
            mythic_actions=[],
        )


class HaragrimCR5(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Haragrim, Old Wall of Stonehill",
            description="Haragrim led Stonehill before his son Harald, and is still its strongest warrior. Grey-bearded and slow to anger, he fights beside the party against Harald, his own son, now swollen with the cultists' cursed energy, and keeps his grandson Harat behind the head of his great axe.",
            hp=102,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 20,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 18,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="5",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Haragrim", use_article=False),
            alignment=Alignment.LAWFUL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="chain mail",
            hp_formula="12d8 + 48",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 8, Skill.PERCEPTION: 4},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 14",
            passive_perception=14,
            languages="Common, Dwarvish",
            traits=[
                MonsterAbility(
                    name="Old Stone of Stonehill",
                    description="Haragrim has Advantage on saving throws he makes to avoid or end the Charmed or Frightened condition. The curse that took his son finds no purchase in him.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Haragrim",
                    attacks_text="two Greataxe attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Greataxe",
                    attack_bonus=8,
                    reach_ft=5,
                    damage=(CombatDamage("2d12 + 5", DamageType.SLASHING),),
                ),
            ],
            bonus_actions=[],
            reactions=[
                MonsterAbility(
                    name="Old Wall of Stonehill",
                    description="Trigger: A creature Haragrim can see makes an attack roll against an ally within 5 feet of him. Response: Haragrim sweeps the haft of his axe across the blow, imposing Disadvantage on the attack roll.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class Krampus(ExtendedCombatantData):
    """The final boss of the one-shot "A Christmas Guest": a Large fiend who
    pulls one victim in with his chains, stuffs it into his sack and hunts
    the one on his Naughty List, stepping between the house's shadows. The
    GM runs his darkness phase with the house's lights, outside the stat
    block."""

    def __init__(self):
        super().__init__(
            combatant_type="Krampus",
            description="The king of deception, the dark Christmas spirit who punishes the naughty. Tomten, the real Santa, trapped him in the portal between the spirit world and the human world; he tricked the players into destroying the three Christmas heirlooms that held the barrier, and now steps out of the fireplace in black flames. Goat-like horns, a long tongue, rattling chains and bells, a birch switch in his hand and a sack on his back.",
            hp=93,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 18,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 9,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 14,
            },
            saving_throws={},
            spell_slots={},
            cr="5",
            monster_type=MonsterType.FIEND,
            monster_type_note="",
            alignment=Alignment.LAWFUL_EVIL,
            size=CreatureSize.LARGE,
            ac_note="natural armor",
            hp_formula="11d10 + 33",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=30,
            speed_special_rules="",
            skills={
                Skill.DECEPTION: 8,
                Skill.PERCEPTION: 4,
                Skill.STEALTH: 4,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.COLD], note=""),
            ],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.CHARMED,
            ],
            senses="darkvision 120 ft., Passive Perception 14",
            darkvision_ft=120,
            passive_perception=14,
            languages="Abyssal, Common",
            traits=[
                MonsterAbility(
                    name="Shadow Step",
                    description="Once on each of his turns, while Krampus is in Dim Light or Darkness, he can use 10 feet of movement to teleport up to 60 feet to an unoccupied space he can see that is also in Dim Light or Darkness. A creature in his Christmas Sack goes with him.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Chain Whip",
                    attack_bonus=7,
                    damage=(CombatDamage("2d8 + 4", DamageType.SLASHING),),
                    reach_ft=15,
                    additional_ruling="If the target is Large or smaller, Krampus pulls it up to 10 feet straight toward him.",
                    extra_effects=(
                        CombatEffect(
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Chain Whip",
                                largest_target=CreatureSize.LARGE,
                            ),
                            push=CombatPush(
                                10,
                                up_to=True,
                                toward=True,
                                largest=CreatureSize.LARGE,
                            ),
                            spends_use=False,
                        ),
                    ),
                ),
                SavingThrowEffect(
                    name="Christmas Sack",
                    ability=Ability.DEXTERITY,
                    dc=14,
                    target="one Medium or smaller creature within 5 feet of Krampus",
                    failure_effect="Krampus stuffs the target into his sack. While inside, it has the Blinded and Restrained conditions and Total Cover against attacks and effects from outside the sack.",
                    failure_conditions=(
                        CombatCondition(Condition.BLINDED),
                        CombatCondition(Condition.RESTRAINED),
                    ),
                    extra_ruling="The sack holds one creature at a time, and Krampus can't use this action while it's full. The creature inside, or another creature within 5 feet of Krampus, can take an action to make a DC 14 Strength (Athletics) check, freeing the creature on a success. The creature is also freed if the sack (AC 12, 20 Hit Points, Immunity to Poison and Psychic damage) is destroyed or Krampus dies. A freed creature lands in an unoccupied space within 5 feet of Krampus.",
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Naughty List",
                    description="Krampus points his birch switch at one creature he can see within 60 feet and writes it on his Naughty List, striking any other creature off it. Krampus has Advantage on attack rolls against the creature on his Naughty List. If the creature is already on the list, Krampus instead makes one Chain Whip attack against it.",
                    uses_ability="Chain Whip",
                    combat_effects=(
                        CombatEffect(
                            conditions=(CombatCondition("Naughty List"),),
                            notes=(
                                "Krampus has Advantage on attack rolls against"
                                " this creature until he puts another creature"
                                " on his Naughty List.",
                            ),
                        ),
                    ),
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


MONSTERS: tuple[type[ExtendedCombatantData], ...] = (
    HaragrimCR5,
    Krampus,
    MiraPrincessOfTheLoop,
    TheChoirmasterOfHollowHymns,
)
