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
    AttackSet,
    CreatureSpecies,
    MonsterCast,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    SavingThrowEffect,
)
from rules.species import Species
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatPush,
    EffectRoll,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import D20Mode, D20Test, RollMode
from combat_effects.action_type import ActionType
from combat_effects.triggers import CombatTrigger, TriggerEvent


class PriestOfTheBlackTongues(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Priest of the Black Tongues",
            hp=44,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 13,
                Ability.CHARISMA: 9,
            },
            saving_throws={Ability.WISDOM: 3},
            spell_slots={},
            cr="2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Cultist",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="leather vestments",
            hp_formula="8d8+8",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.RELIGION: 2,
                Skill.INTIMIDATION: 3,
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
            senses="darkvision 60 ft., Passive Perception 13",
            darkvision_ft=60,
            passive_perception=13,
            spell_save_dc=12,
            spell_attack_bonus=3,
            languages="Common, Deep Speech",
            traits=[
                MonsterAbility(
                    name="Black Tongue",
                    description="The priest's tongue and teeth were charred black the moment it spoke Noc'tra aloud during the Utterance Ritual and lived. Its voice now cracks and rasps like grinding stone, and it has Advantage on Charisma (Intimidation) checks against any creature that can hear it speak.",
                ),
                MonsterAbility(
                    name="Curse-Marked",
                    description="Having survived a taste of the Great Lich's whisper, the priest's nerves are already broken to the sound of oblivion. It has Resistance to Necrotic damage and cannot be Frightened.",
                ),
            ],
            actions=[
                MonsterAbility(
                    name="Curse-Etched Stave",
                    description="Melee Attack Roll: +4, reach 5 ft. Hit: 5 (1d6 + 2) Bludgeoning damage plus 7 (2d6) Necrotic damage as curse-fire crawls from the wood into the wound.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=4,
                            damage=(
                                CombatDamage("1d6 + 2", DamageType.BLUDGEONING),
                                CombatDamage("2d6", DamageType.NECROTIC),
                            ),
                            notes=(
                                "Also: as curse-fire crawls from the wood into the wound",
                            ),
                            reach_ft=5,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Curse-Throat Wail (Recharge 5-6)",
                    description="The priest looses a rasping shout amplified by the brass throat-tube lashed across its ruined mouth. Each creature in a 15-foot cone must make a DC 12 Wisdom saving throw, taking 10 (3d6) Psychic damage and gaining the Frightened condition until the end of the priest's next turn on a failed save, or half as much damage only on a successful one.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.CONE, 15)),
                    ),
                ),
                MonsterAbility(
                    name="Spellcasting",
                    description="The priest casts one of the following spells, using Wisdom as the spellcasting ability (spell save DC 12, +3 to hit with spell attacks): At will: Thaumaturgy, Toll the Dead. 2/Day each: Hold Person, Silence. 1/Day: Bestow Curse.",
                    casts=(
                        MonsterCast("Thaumaturgy"),
                        MonsterCast("Toll the Dead"),
                        MonsterCast("Hold Person", per_day=2),
                        MonsterCast("Silence", per_day=2),
                        MonsterCast("Bestow Curse", per_day=1),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Command the Accursed",
                    description="The priest chooses any number of Accursed it can see within 30 feet of it. Each chosen Accursed can immediately take the Attack action or move up to its Speed toward a point the priest designates, per the Accursed's Directed by the Faithful trait.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class SisterLumenBellWardenOfStillChoirs(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Sister Lumen, Bell-Warden of Still Choirs",
            hp=44,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 9,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 9,
            },
            saving_throws={
                Ability.WISDOM: 3,
                Ability.CONSTITUTION: 2,
            },
            spell_slots={},
            cr="2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Yellow Cape",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="muffling wraps and leather vestments",
            hp_formula="8d8+8",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.STEALTH: 5,
                Skill.PERCEPTION: 5,
                Skill.INSIGHT: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 15",
            passive_perception=15,
            languages="Common (cannot speak; communicates only through hand signs)",
            traits=[
                MonsterAbility(
                    name="Vow of the Cut Tongue",
                    description="Sister Lumen's tongue was cut in her own order's rite and she cannot speak. She is immune to any effect that requires her to speak, such as a spell with a Verbal component she must recite aloud or a compulsion that demands she answer.",
                ),
                MonsterAbility(
                    name="Attuned to the Choir",
                    description="Sister Lumen has Advantage on Wisdom (Perception) checks that rely on hearing, and she can pinpoint the location of any creature within 60 feet of her that has spoken, chanted, or cast a spell with a Verbal component within the last minute.",
                ),
            ],
            actions=[
                MonsterAbility(
                    name="Chime-Rod",
                    description="Melee Attack Roll: +5, reach 5 ft. Hit: 6 (1d6 + 3) Bludgeoning damage to the throat. The target must succeed on a DC 12 Constitution saving throw or be unable to speak or make sound, including casting spells with a Verbal component, until the end of its next turn.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("1d6 + 3", DamageType.BLUDGEONING),),
                            notes=(
                                "Also: to the throat. The target must succeed on a DC 12 Constitution saving throw or be unable to speak or make sound, including casting spells with a Verbal component, until the end of its next turn",
                            ),
                            reach_ft=5,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Peal of Still Choirs (Recharge 5-6)",
                    description="Sister Lumen rings her cluster of harmonic bells. Each creature of her choice within 20 feet of her must make a DC 12 Wisdom saving throw. On a failed save, a creature takes 7 (2d6) Thunder damage, can't speak or cast spells with a Verbal component until the end of Sister Lumen's next turn, and a creature that was Concentrating on a spell must succeed on a Concentration saving throw or lose Concentration on that spell. On a successful save, a creature takes half as much damage only and suffers no other effect.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.EMANATION, 20)),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Sign of the Covered Mouth",
                    description="Sister Lumen directs up to three willing Yellow Cape allies she can see within 30 feet of her using silent hand signs. Each of them can immediately move up to their Speed or make one weapon attack, without provoking Opportunity Attacks for the movement.",
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Interrupting Chime (1/Day)",
                    description="When a creature Sister Lumen can see within 30 feet of her begins casting a spell with a Verbal component, she can ring a warning bell. The creature must succeed on a DC 12 Wisdom saving throw or its spell fails and has no effect.",
                    per_day=1,
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class AccursedGroupOf5(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Accursed Group (5)",
            hp=50,
            ac=14,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 15,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 7,
                Ability.WISDOM: 11,
                Ability.CHARISMA: 7,
            },
            saving_throws={},
            spell_slots={},
            cr="2",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.LARGE,
            ac_note="",
            hp_formula="8d6+4",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[Condition.GRAPPLED, Condition.RESTRAINED],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="Understands the languages its bodies knew in life but can't speak",
            traits=[],
            actions=[
                MonsterAbility(
                    name="Multiattack",
                    description="50-41: 5 attacks, 40-31: 4 attacks, 30-21: 3 attacks, 20-11: 2 attacks, 10-1: 1 attack. An attack can be either a Smash or a Grab.",
                    attacks=(AttackSet(5, ("Smash", "Grab"), hp_each=10),),
                ),
                MeleeAttack(
                    name="Smash",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.BLUDGEONING),),
                ),
                MonsterAbility(
                    name="Grab",
                    description="reach 5 ft. If the target is a Medium or smaller creature, it has the Grappled condition (escape DC 13).",
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Rush",
                    description="The Accursed Group of 3 can dash as a bonus action on it's first turn of combat.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class HaratCR2(ExtendedCombatantData):
    """Harat's third tier (CR 2), built toward the official Berserker (CR 2)'s
    durability while keeping his shield. Keeps everything from
    HaratCR1 (CR 1) and adds Thunderclap (a recharge area
    shove that finally taps Thunder's namesake damage) and Too Stubborn to
    Fall."""

    def __init__(self):
        super().__init__(
            combatant_type="Harat, Thunder of Stonehill",
            description="Harat has grown into the hammer his father entrusted him with. When Thunder strikes the ground, the whole battle line hears it.",
            hp=32,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 9,
                Ability.WISDOM: 11,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="2",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Harat", use_article=False),
            alignment=Alignment.LAWFUL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="chain shirt, shield",
            hp_formula="5d8 + 10",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 5},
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
                MonsterAbility(
                    name="Too Stubborn to Fall (1/Day)",
                    description="If Harat would be reduced to 0 Hit Points but not killed outright, he drops to 1 Hit Point instead.",
                    per_day=1,
                    combat_effects=(
                        CombatEffect(
                            name="Too Stubborn to Fall",
                            targets_self=True,
                            trigger=CombatTrigger(
                                TriggerEvent.DROPS_TO_ZERO, optional=False
                            ),
                            drops_to=1,
                        ),
                    ),
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Harat",
                    attacks=(AttackSet(2, ("Thunder",)),),
                    use_article=False,
                ),
                MeleeAttack(
                    name="Thunder",
                    attack_bonus=6,
                    reach_ft=5,
                    damage=(
                        CombatDamage(
                            "1d6 + 4",
                            None,
                            (DamageType.BLUDGEONING, DamageType.THUNDER),
                        ),
                    ),
                    additional_ruling="Harat chooses the damage type.",
                ),
                SavingThrowEffect(
                    name="Thunderclap (Recharge 5-6)",
                    ability=Ability.CONSTITUTION,
                    dc=12,
                    target="each creature of Harat's choice in a 10-foot Emanation originating from him",
                    damage=(CombatDamage("2d8", DamageType.THUNDER),),
                    half_on_success=True,
                    failure_conditions=(CombatCondition(Condition.PRONE),),
                    save_notes=(
                        "A target that fails is also pushed 10 feet straight"
                        " away from Harat and has the Prone condition.",
                        "Only the creatures of Harat's choice in the area:"
                        " leave his allies out.",
                    ),
                    area=CombatArea(CombatAreaShape.EMANATION, 10),
                    push=CombatPush(10),
                    failure_effect="and the target is pushed 10 feet straight away from Harat and has the Prone condition",
                    recharge=5,
                ),
            ],
            bonus_actions=[],
            reactions=[
                MonsterAbility(
                    name="Shield of Stonehill",
                    description="Trigger: A creature Harat can see makes an attack roll against an ally within 5 feet of him. Response: Harat interposes his shield, imposing Disadvantage on the attack roll.",
                    combat_effects=(
                        CombatEffect(
                            name="Shield of Stonehill",
                            action_type=ActionType.REACTION,
                            conditions=(
                                CombatCondition(
                                    "Shield of Stonehill",
                                    until=(TurnEdge.END, TurnOf.TARGET),
                                    modifiers=(
                                        D20Mode(
                                            (D20Test.ATTACK_ROLL,),
                                            RollMode.DISADVANTAGE,
                                            once=True,
                                        ),
                                    ),
                                ),
                            ),
                            trigger=CombatTrigger(
                                TriggerEvent.ATTACKS,
                                enemy_only=True,
                                sees=True,
                                when="the attack roll is against an ally of Harat's within 5 feet of him",
                            ),
                            notes=(
                                "Picked by hand, pick the attacker before its"
                                " roll: the badge gives that roll Disadvantage.",
                            ),
                        ),
                    ),
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GreypawCR2(ExtendedCombatantData):
    """Greypaw's second tier (CR 2), between GreypawCR1 (CR 1, built on the
    official Dire Wolf) and GreypawCR3 (CR 3). New at this tier: Multiattack
    (two Bites) and the Bite's knock-Prone rider, the Hold for the Axe bonus
    action that pins a creature the Bite knocked Prone, and the Stonehill
    Guardian reaction that takes a dwarf ally's damage. Bloodied Frenzy and
    the heavier 2d8 Bite come at CR 3. Greypaw is a party ally, so he is
    allowed more than the usual 4 abilities (the user, 2026-12-16)."""

    def __init__(self):
        super().__init__(
            combatant_type="Greypaw (Grown)",
            hp=52,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 17,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 13,
                Ability.CHARISMA: 5,
            },
            saving_throws={
                Ability.STRENGTH: 5,
            },
            spell_slots={},
            cr="2",
            monster_type=MonsterType.BEAST,
            monster_type_note="Mutated",
            alignment=Alignment.UNALIGNED,
            size=CreatureSize.LARGE,
            ac_note="Thick Hide",
            hp_formula="7d10 + 14",
            speed_ground_ft=40,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 5,
                Skill.SURVIVAL: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., keen smell, Passive Perception 15",
            darkvision_ft=60,
            passive_perception=15,
            languages="None",
            traits=[
                MonsterAbility(
                    name="Keen Hearing and Smell",
                    description="Greypaw has advantage on Wisdom (Perception) checks that rely on hearing or smell.",
                ),
                MonsterAbility(
                    name="Relentless Tracker",
                    description="Greypaw has advantage on Wisdom (Survival) checks made to track creatures. It can identify a creature by scent after smelling something it touched or wore.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Greypaw",
                    attacks=(AttackSet(2, ("Bite",)),),
                    use_article=False,
                ),
                MeleeAttack(
                    name="Bite",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("1d8 + 3", DamageType.PIERCING),),
                    additional_ruling="If the target is a Medium or smaller creature, it must succeed on a DC 12 Strength saving throw or be knocked Prone.",
                    extra_effects=(
                        CombatEffect(
                            name="Bite: Strength save",
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.STRENGTH,
                            dc=12,
                            conditions=(CombatCondition(Condition.PRONE),),
                            spends_use=False,
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Bite",
                                largest_target=CreatureSize.MEDIUM,
                            ),
                        ),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Hold for the Axe",
                    description="Strength Saving Throw: DC 12, one Medium or smaller creature within 5 feet of Greypaw that has the Prone condition. Failure: The target has the Grappled condition (escape DC 12).",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.STRENGTH,
                            dc=12,
                            conditions=(CombatCondition(Condition.GRAPPLED),),
                            notes=(
                                "Only a Medium or smaller creature within 5 feet"
                                " of Greypaw that has the Prone condition.",
                                "Escape DC 12.",
                            ),
                        ),
                    ),
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Stonehill Guardian",
                    description="Trigger: An attack roll hits a Dwarf ally within 5 feet of Greypaw. Response: Greypaw throws himself into the blow and takes all of the attack's damage instead of the ally. Any other effect of the hit still applies to the ally.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class RunawayToyTrain(ExtendedCombatantData):
    """A clockwork toy locomotive from an old Christmas present, grown large
    and wild by Krampus's twisted magic ("A Christmas Guest" one-shot)."""

    def __init__(self):
        super().__init__(
            combatant_type="Runaway Toy Train",
            description="A painted tin locomotive, once small enough to fit under a tree, now as big as a pony. Its key spins in its back, sparks fly from its wheels and its whistle shrieks as it rushes at anyone in its way.",
            hp=37,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 18,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 1,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 3,
            },
            saving_throws={},
            spell_slots={},
            cr="2",
            monster_type=MonsterType.CONSTRUCT,
            monster_type_note="",
            alignment=Alignment.UNALIGNED,
            size=CreatureSize.MEDIUM,
            ac_note="painted tin",
            hp_formula="5d8 + 15",
            speed_ground_ft=50,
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
                Condition.CHARMED,
                Condition.EXHAUSTION,
                Condition.FRIGHTENED,
                Condition.PARALYZED,
                Condition.PETRIFIED,
                Condition.POISONED,
            ],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="",
            traits=[
                MonsterAbility(
                    name="Runaway Charge",
                    description="If the train moves at least 20 feet straight toward a creature and then hits it with Ram on the same turn, the target takes an extra 10 (3d6) Bludgeoning damage. If the target is Large or smaller, it has the Prone condition.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Ram",
                    attack_bonus=6,
                    damage=(CombatDamage("2d8 + 4", DamageType.BLUDGEONING),),
                ),
                MonsterAbility(
                    name="Full Steam Ahead (Recharge 5-6)",
                    description="The train moves up to its Speed in a straight line, its whistle shrieking, and it can move through the spaces of Medium or smaller creatures. Dexterity Saving Throw: DC 13, each creature whose space the train enters during this move. Failure: 17 (5d6) Bludgeoning damage, and the target has the Prone condition. Success: Half damage only.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.DEXTERITY,
                            dc=13,
                            half_on_success=True,
                            damage=(CombatDamage("5d6", DamageType.BLUDGEONING),),
                            conditions=(CombatCondition(Condition.PRONE),),
                        ),
                    ),
                    recharge=5,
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
    AccursedGroupOf5,
    GreypawCR2,
    HaratCR2,
    PriestOfTheBlackTongues,
    RunawayToyTrain,
    SisterLumenBellWardenOfStillChoirs,
)
