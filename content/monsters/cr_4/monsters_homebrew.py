from rules.abilities import Ability, Skill
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.creatures.combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from rules.species import Species
from engine.creatures.monster_abilities import (
    AttackSet,
    CreatureSpecies,
    MeleeAttack,
    MonsterAbility,
    MonsterCast,
    Multiattack,
)
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from combat_effects.modifiers import ArmorClass, D20Mode, D20Test, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent


class MarshalVirel(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Marshal Virel",
            hp=78,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 11,
                Ability.WISDOM: 13,
                Ability.CHARISMA: 11,
            },
            saving_throws={
                Ability.CONSTITUTION: 3,
                Ability.WISDOM: 2,
            },
            spell_slots={},
            cr="4",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Yellow Cape",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="breastplate",
            hp_formula="12d8 + 24",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 5,
                Skill.INSIGHT: 5,
                Skill.STEALTH: 6,
                Skill.ATHLETICS: 4,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 15",
            passive_perception=15,
            languages="Common (rarely speaks; communicates primarily through hand signs)",
            traits=[
                MonsterAbility(
                    name="Kill the Scream",
                    description="Virel has Advantage on attack rolls against any creature that, since the end of its last turn, has spoken, cast a spell with a Verbal component, or made any vocal sound.",
                ),
                MonsterAbility(
                    name="Wordless Coordination",
                    description="At the start of each of his turns, Virel can silently direct up to two allies within 30 feet of him that can see him. Each of them has Advantage on the next attack roll or saving throw it makes before the start of Virel's next turn.",
                    at_turn_start="At the start of each of his turns, Virel can silently direct up to two allies within 30 feet of him that can see him.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Virel",
                    attacks=(AttackSet(2, ("Duelist's Rapier",)),),
                    use_article=False,
                ),
                MonsterAbility(
                    name="Duelist's Rapier",
                    description="Melee Attack Roll: +6, reach 5 ft. Hit: 11 (1d8 + 6) Piercing damage. If this attack is a critical hit, the target must succeed on a DC 13 Constitution saving throw or have the Silenced condition (it can't speak or cast spells that require a Verbal component) until the end of its next turn.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=6,
                            damage=(CombatDamage("1d8 + 6", DamageType.PIERCING),),
                            notes=(
                                "Also: If this attack is a critical hit, the target must succeed on a DC 13 Constitution saving throw or have the Silenced condition (it can't speak or cast spells that require a Verbal component) until the end of its next turn",
                            ),
                            reach_ft=5,
                        ),
                    ),
                ),
                MeleeAttack(
                    name="Throat Strike (Recharge 5-6)",
                    attack_bonus=6,
                    reach_ft=5,
                    damage=(CombatDamage("2d8 + 9", DamageType.PIERCING),),
                    additional_ruling="The target must succeed on a DC 13 Constitution saving throw or have the Silenced condition (it can't speak or cast spells that require a Verbal component) and can't take Reactions until the end of its next turn.",
                    recharge=5,
                    hit_notes=(
                        "Also: The target must succeed on a DC 13 Constitution saving throw or have the Silenced condition (it can't speak or cast spells that require a Verbal component) and can't take Reactions until the end of its next turn",
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Signal to Strike",
                    description="Virel makes a silent hand signal to one ally within 30 feet that can see him. That ally can immediately use its Reaction to make one weapon attack.",
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Parry",
                    description="Virel adds 2 to his AC against one melee attack that would hit him, potentially causing it to miss, provided he can see the attacker and is wielding a weapon.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GoblinKingCR4(ExtendedCombatantData):
    """The Goblin King's second tier (CR 4), grown from GoblinKingCR1.
    Scaled-up take on the official Goblin Boss (CR 1): Scimitar kit pushed to
    CR 4 with a third attack, more HP, and a Royal Command bonus action (in
    place of Nimble Escape) that spends his allies' Reactions.

    Fights alongside ManifestationOfDurmor (Wrath of Durmor), the two of them
    alone: Durmor's Chosen lets him walk the lava it leaves, shields him in a
    heat shimmer while he stands in it, and punishes the creatures its Slams
    knock Prone; Royal Command spends the manifestation's Reaction on a
    Molten Strike."""

    def __init__(self):
        super().__init__(
            combatant_type="Goblin King",
            hp=71,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 12,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 11,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 14,
            },
            saving_throws={},
            spell_slots={},
            cr="4",
            monster_type=MonsterType.FEY,
            monster_type_note="Goblinoid",
            alignment=Alignment.CHAOTIC_NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="leather armor, shield",
            hp_formula="11d6 + 33",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.INTIMIDATION: 4, Skill.STEALTH: 7},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="Common, Goblin",
            traits=[
                MonsterAbility(
                    name="Durmor's Chosen",
                    description="Durmor's blessing lets the goblin walk on lava and molten rock as if it were solid ground: it isn't Difficult Terrain for the goblin, and the goblin takes no damage from it. While the goblin stands in lava, its shimmering heat gives the goblin a +2 bonus to AC. Once per turn, when the goblin hits a creature that has the Prone condition, the target takes an extra 7 (2d6) damage of the weapon's type.",
                    combat_effects=(
                        CombatEffect(
                            name="Durmor's Chosen: Strike the Fallen",
                            damage=(CombatDamage("2d6", DamageType.SLASHING),),
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                once_per_turn=True,
                                when="the target has the Prone condition",
                            ),
                            notes=(
                                "Once per turn, on a hit against a Prone creature.",
                            ),
                        ),
                        CombatEffect(
                            name="Durmor's Chosen: Heat Shimmer",
                            targets_self=True,
                            conditions=(
                                CombatCondition(
                                    "Heat Shimmer", modifiers=(ArmorClass(2),)
                                ),
                            ),
                            notes=(
                                "While the goblin stands in lava: take the badge"
                                " off when it leaves the lava or the lava cools.",
                            ),
                        ),
                    ),
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="goblin",
                    attacks=(AttackSet(3, ("Scimitar",)),),
                ),
                MeleeAttack(
                    name="Scimitar",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 3", DamageType.SLASHING),),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Royal Command",
                    description="The goblin barks an order at up to two allies within 60 feet of it that can hear it: allied goblins or the Manifestation of Durmor. A goblin can take a Reaction to move up to half its Speed and make one weapon attack. The manifestation can take a Reaction to make one Molten Strike attack, melee or ranged.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class BraudTheBroad(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Braud the Broad",
            description="A friend of the party, turned into an Accursed. The curse has left his broad frame and his strength, and one last habit: he still stands between Marda and harm.",
            hp=85,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 19,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 18,
                Ability.INTELLIGENCE: 5,
                Ability.WISDOM: 11,
                Ability.CHARISMA: 8,
            },
            saving_throws={Ability.STRENGTH: 6},
            spell_slots={},
            cr="4",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="natural armor",
            hp_formula="10d8+40",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[Condition.EXHAUSTION, Condition.POISONED],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="understands Common but can't speak, save for Marda's name",
            traits=[
                MonsterAbility(
                    name="Marda's Keeper",
                    description="While Braud can see Marda within 30 feet of him, he can't be Frightened. If Marda drops to 0 Hit Points, Braud howls with grief: until the end of his next turn, he has Advantage on attack rolls, and his Haymaker deals an extra 4 (1d8) Bludgeoning damage.",
                    combat_effects=(
                        CombatEffect(
                            name="Marda's Keeper: Grief",
                            damage=(CombatDamage("1d8", DamageType.BLUDGEONING),),
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                when="Marda dropped to 0 Hit Points since the end of Braud's last turn",
                            ),
                            notes=(
                                "Extra Haymaker damage until the end of Braud's next turn after Marda drops to 0 Hit Points; he also has Advantage on attack rolls.",
                            ),
                        ),
                    ),
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Braud",
                    attacks=(AttackSet(2, ("Haymaker",)),),
                    use_article=False,
                ),
                MeleeAttack(
                    name="Haymaker",
                    attack_bonus=6,
                    reach_ft=5,
                    damage=(CombatDamage("2d8 + 4", DamageType.BLUDGEONING),),
                    additional_ruling="If the target is Large or smaller, it must succeed on a DC 14 Strength saving throw or be pushed up to 10 feet straight away from Braud and have the Prone condition.",
                    extra_effects=(
                        CombatEffect(
                            name="Haymaker: Strength save",
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.STRENGTH,
                            dc=14,
                            conditions=(CombatCondition(Condition.PRONE),),
                            spends_use=False,
                            notes=(
                                "Large or smaller only. On a failure the target is also pushed up to 10 feet straight away from Braud",
                            ),
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Haymaker",
                            ),
                        ),
                    ),
                ),
            ],
            bonus_actions=[],
            reactions=[
                MonsterAbility(
                    name="Shoulder Between",
                    description="Trigger: A creature Braud can see targets Marda with an attack while she is within 5 feet of him. Response: Braud steps into the way, and the attack targets Braud instead.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class VoldWarlordOfTheBlackTongues(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Vold, Warlord of the Black Tongues",
            description="Orc warlord of the Black Tongues, the cult spreading the curse of Noc'tra, and the one who poured the curse into Harald, Clan Leader of Stonehill. He leads from the front with Clan Ender, a black-rusted two-handed axe, and keeps a few binding prayers to the lich for those who get too close. In the fight for Stonehill he holds the front beside Harald while his Curse Channelers keep the curse flowing into the clan leader.",
            hp=82,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 17,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 16,
            },
            saving_throws={Ability.CONSTITUTION: 5},
            spell_slots={},
            cr="4",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Orc",
            species=CreatureSpecies(Species.ORC, "Vold", use_article=False),
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="chain mail",
            hp_formula="11d8 + 33",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 5, Skill.INTIMIDATION: 5},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            spell_save_dc=13,
            spell_attack_bonus=5,
            languages="Common, Orc",
            traits=[
                MonsterAbility(
                    name="Warlord's Fury",
                    description="While Bloodied, Vold has Advantage on attack rolls, the orc's battle fury burning hotter with every wound.",
                    combat_effects=(
                        CombatEffect(
                            name="Warlord's Fury",
                            targets_self=True,
                            conditions=(
                                CombatCondition(
                                    "Warlord's Fury",
                                    modifiers=(
                                        D20Mode(
                                            (D20Test.ATTACK_ROLL,),
                                            RollMode.ADVANTAGE,
                                        ),
                                    ),
                                ),
                            ),
                            trigger=CombatTrigger(
                                TriggerEvent.BLOODIED,
                                optional=False,
                            ),
                            notes=(
                                "Take the badge off if Vold is healed above half"
                                " his Hit Points.",
                            ),
                        ),
                    ),
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Vold",
                    attacks=(AttackSet(2, ("Clan Ender",)),),
                    extra_ruling="He can replace one attack with a use of Spellcasting to cast Command.",
                    use_article=False,
                    casts=(MonsterCast("Command"),),
                ),
                MeleeAttack(
                    name="Clan Ender",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(
                        CombatDamage("1d12 + 3", DamageType.SLASHING),
                        CombatDamage("1d6", DamageType.NECROTIC),
                    ),
                ),
                MonsterAbility(
                    name="Spellcasting",
                    description="Vold casts one of the following spells, using Charisma as the spellcasting ability (spell save DC 13, +5 to hit with spell attacks): 2/Day each: Bane, Command. 1/Day: Blindness/Deafness.",
                    casts=(
                        MonsterCast("Bane", per_day=2),
                        MonsterCast("Command", per_day=2),
                        MonsterCast("Blindness/Deafness", per_day=1),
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


MONSTERS: tuple[type[ExtendedCombatantData], ...] = (
    BraudTheBroad,
    GoblinKingCR4,
    MarshalVirel,
    VoldWarlordOfTheBlackTongues,
)
