from Core.Definitions import Condition, CreatureSize, DamageType, Skill
from Model.Creatures.Combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from Model.Creatures.MonsterAbilities import (
    CreatureSpecies,
    LegendaryResistance,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    NamedAttackAction,
    SavingThrowEffect,
)
from Core.Definitions import Ability, Species
from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    EffectRoll,
)


class TheCrownWithoutAKing(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="The Crown Without a King",
            hp=130,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 6,
                Ability.DEXTERITY: 18,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 14,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 20,
            },
            saving_throws={},
            spell_slots={},
            cr="7",
            size=CreatureSize.TINY,
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.LAWFUL_EVIL,
            ac_note="natural armor",
            hp_formula="20d8+40",
            speed_ground_ft=30,
            speed_fly_ft=30,
            speed_climb_ft=None,
            speed_special_rules="hover",
            hover=True,
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
                DamageTypeEntry(damage_types=[DamageType.PSYCHIC], note=""),
            ],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.CHARMED,
                Condition.FRIGHTENED,
                Condition.PARALYZED,
                Condition.PETRIFIED,
                Condition.POISONED,
                Condition.PRONE,
                Condition.RESTRAINED,
            ],
            senses="Truesight 30 ft., Passive Perception 11",
            truesight_ft=30,
            passive_perception=11,
            languages="telepathy 60 ft., understands all languages known by its current or most recent host",
            traits=[
                LegendaryResistance(
                    creature_name="crown",
                    per_day=1,
                ),
                MonsterAbility(
                    name="Discorporate",
                    description="If the crown is reduced to 0 Hit Points while worn, it is instead knocked from its host's head and rendered inert for 1 minute, reverting to its dormant floating form when that time expires with all Hit Points restored.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Crown Spike",
                    attack_bonus=7,
                    reach_ft=5,
                    damage=(CombatDamage("2d6 + 2", DamageType.PIERCING),),
                ),
                MonsterAbility(
                    name="Coronation (Recharge 5-6)",
                    description="The crown flings itself at a creature it can see within 5 feet, attempting to seize their head. The target must succeed on a DC 16 Charisma saving throw or become the crown's Host: for the next 24 hours, the target is Charmed by the crown and treats the crown's telepathic commands as though they came from a trusted ally, and the crown can take control of the Host's actions on the crown's turn. If the saving throw fails by 5 or more, the Host's own personality is suppressed entirely and it becomes a loyal servant of the Cult of the Curse until the crown is forcibly removed (requires a successful DC 16 Strength check as an action, dealing 10 Force damage to the crown to knock it free).",
                    recharge=5,
                ),
                MonsterAbility(
                    name="Command the Accursed",
                    description="The crown issues a telepathic command to all Undead creatures within 120 feet that are loyal to the Cult of the Curse, granting them advantage on their next attack roll before the end of their next turn.",
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=1,
            lair_actions=[],
            mythic_actions=[],
        )


class TheRoadChoir(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="The Road Choir",
            hp=152,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 20,
                Ability.DEXTERITY: 6,
                Ability.CONSTITUTION: 18,
                Ability.INTELLIGENCE: 4,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 20,
            },
            saving_throws={
                Ability.CONSTITUTION: 7,
                Ability.WISDOM: 4,
            },
            spell_slots={},
            cr="7",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.HUGE,
            ac_note="matted, overlapping husks of flesh, bone, and scavenged plates of armor",
            hp_formula="16d10 + 64",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=20,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 4,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
                DamageTypeEntry(damage_types=[DamageType.BLUDGEONING], note=""),
                DamageTypeEntry(damage_types=[DamageType.SLASHING], note=""),
            ],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[
                Condition.EXHAUSTION,
                Condition.POISONED,
                Condition.PRONE,
            ],
            senses="darkvision 60 ft., tremorsense 30 ft., Passive Perception 14",
            darkvision_ft=60,
            tremorsense_ft=30,
            passive_perception=14,
            languages="understands Common and Undercommon but speaks only in the overlapping, mismatched voices of the dozens fused within it",
            traits=[
                LegendaryResistance(
                    creature_name="Road Choir",
                    flavor_note="the fragments of a hundred stubborn wills refusing to let this body fall to a single failure",
                    per_day=1,
                ),
                MonsterAbility(
                    name="A Hundred Anchors",
                    description="The Road Choir was once a hunter who broke the law of the list, and Noc'tra twisted that punishment into monstrous scale rather than a single death. The Road Choir has Advantage on saving throws against being Frightened and against any effect that would move it against its will, its dozens of fused bodies far too heavy and far too numerous to easily be turned aside or overwhelmed.",
                ),
                MonsterAbility(
                    name="Endless Reknitting",
                    description="The Road Choir regains 15 Hit Points at the start of its turn if it has at least 1 Hit Point, its many corpses shifting and knitting fresh wounds shut with borrowed flesh. If the Road Choir takes Radiant damage or damage from a Critical Hit, this trait doesn't function at the start of the Road Choir's next turn.",
                    at_turn_start="The Road Choir regains 15 Hit Points at the start of its turn if it has at least 1 Hit Point, its many corpses shifting and knitting fresh wounds shut with borrowed flesh.",
                ),
                MonsterAbility(
                    name="The Long List",
                    description="The Road Choir remembers scraps of a hundred lives fused into its flesh: half-true directions to safehouses, the names of the dead, and roads Noc'tra has not yet claimed. A creature that spends an action to question the Road Choir, or that remains within 40 feet of it and can hear it without attacking it or moving away for a full turn, hears an answer that may or may not be true. At the end of that creature's turn, it must succeed on a DC 16 Wisdom saving throw or gain 1 stack of Corrupted Hope (maximum 5 stacks). While a creature has 3 or more stacks of Corrupted Hope, it has Disadvantage on Wisdom and Charisma saving throws; while it has 5 stacks, it also has the Frightened condition against every creature except the Road Choir, having learned to trust nothing but the voices that lied to it so sweetly. A creature loses 1 stack of Corrupted Hope whenever it finishes a Long Rest away from the Road Choir's presence.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Road Choir",
                    attacks_text="three Grasping Limb attacks",
                    extra_ruling="It can replace one of these attacks with a use of Swallowed Into the Mass.",
                ),
                MonsterAbility(
                    name="Grasping Limb",
                    description="Melee Attack Roll: +8, reach 10 ft. Hit: 12 (2d6 + 5) Bludgeoning damage plus 5 (1d8) Necrotic damage.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=8,
                            damage=(
                                CombatDamage("2d6 + 5", DamageType.BLUDGEONING),
                                CombatDamage("1d8", DamageType.NECROTIC),
                            ),
                            reach_ft=10,
                        ),
                    ),
                ),
                SavingThrowEffect(
                    name="Swallowed Into the Mass",
                    ability=Ability.STRENGTH,
                    dc=16,
                    target="one Large or smaller creature within 10 feet",
                    failure_effect="The target is dragged into the writhing mass of bodies and has the Grappled condition (escape DC 16). Until the grapple ends, the target has the Restrained condition and takes 9 (2d8) Necrotic damage at the start of each of its turns as dozens of dead hands claw at it from every side. The Road Choir can have up to two creatures Grappled by this action at a time.",
                    failure_conditions=(CombatCondition(Condition.GRAPPLED),),
                    save_notes=(
                        "Also: The target is dragged into the writhing mass of bodies and has the Grappled condition (escape DC 16). Until the grapple ends, the target has the Restrained condition and takes 9 (2d8) Necrotic damage at the start of each of its turns as dozens of dead hands claw at it from every side. The Road Choir can have up to two creatures Grappled by this action at a time",
                    ),
                ),
                MonsterAbility(
                    name="Directions to Salvation (Recharge 5-6)",
                    description="The Road Choir calls out in a chorus of overlapping voices, offering true-sounding directions to shelter, safety, or someone the target lost long ago. One creature the Road Choir can see within 90 feet that can hear it must succeed on a DC 16 Wisdom saving throw or have the Charmed condition until the end of its next turn. While Charmed in this way, the target must use its movement on its turn to move as close to the Road Choir as it can by the safest route available to it, and it can't willingly move away from the Road Choir. A creature that succeeds on this saving throw is immune to this Road Choir's Directions to Salvation for the next 24 hours, having caught the lie beneath the layered voices.",
                    recharge=5,
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=1,
            lair_actions=[],
            mythic_actions=[],
        )


class HaraldCursed(ExtendedCombatantData):
    """Harald, Clan Leader of the Stonehill dwarves (father of Harat, son of
    Haragrim), pumped full of the curse by the Black Tongues. Boss of the
    Curse of the Lich fight "Cursed Harald", where Vold, Warlord of the Black
    Tongues (CR 3), fights beside him and feeds his Vessel of Noc'tra trait."""

    def __init__(self):
        super().__init__(
            combatant_type="Harald, Cursed Clan Leader",
            description="Clan Leader of the Stonehill dwarves, father of Harat and son of Haragrim. The Black Tongues have poured the curse into him until his veins run black, and Vold, their orc warlord, fights at his side chanting Noc'tra to keep it flowing, while Curse Channelers prop him up: each one that chants toward him with its Bonus Action raises his AC by 1 (see their stat block). He still fights like the warlord of Stonehill, only harder, swinging Lightning, the twin of the hammer Thunder that his son Harat carries. Harald can take 3 legendary actions per round, one at a time, each immediately after another creature's turn; he regains them at the start of his turn.",
            hp=119,
            ac=17,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 20,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 18,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 16,
            },
            saving_throws={
                Ability.CONSTITUTION: 6,
                Ability.WISDOM: 5,
            },
            spell_slots={},
            cr="7",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Harald", use_article=False),
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="splint armor",
            hp_formula="14d8 + 56",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 8, Skill.INTIMIDATION: 6},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.CHARMED, Condition.FRIGHTENED],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="Common, Dwarvish",
            traits=[
                MonsterAbility(
                    name="Legendary Resistance (2/Day)",
                    description="If Harald fails a saving throw, he can choose to succeed instead, as the curse in his veins forces his body to obey.",
                    per_day=2,
                ),
                MonsterAbility(
                    name="Vessel of Noc'tra",
                    description="While Vold, Warlord of the Black Tongues, is within 60 feet of Harald and doesn't have the Incapacitated condition, the curse pours into him and this trait is active. While it is active, Harald regains 10 Hit Points at the start of each of the clan leader's turns, and his hammer, Lightning, deals an extra 7 (2d6) Necrotic damage on a hit. When Vold falls, is Incapacitated or is farther away, the black light in his veins gutters and the trait stops working until Vold is back.",
                    combat_effects=(
                        CombatEffect(
                            name="Vessel of Noc'tra",
                            healing=CombatHitPoints("10"),
                            targets_self=True,
                            notes=(
                                "Only while Vold, Warlord of the Black Tongues, is"
                                " within 60 feet of Harald and isn't Incapacitated.",
                            ),
                        ),
                    ),
                    at_turn_start="While it is active, Harald regains 10 Hit Points at the start of each of the clan leader's turns, and his hammer, Lightning, deals an extra 7 (2d6) Necrotic damage on a hit.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Harald",
                    attacks_text="two Lightning attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Lightning",
                    attack_bonus=9,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 6", DamageType.BLUDGEONING),),
                    additional_ruling="Harald can choose to deal Lightning damage instead of Bludgeoning damage. While Vessel of Noc'tra is active, the target also takes 7 (2d6) Necrotic damage.",
                    hit_notes=(
                        "Also: Harald can choose to deal Lightning damage instead of Bludgeoning damage",
                    ),
                    extra_effects=(
                        CombatEffect(
                            name="Lightning (Vessel active)",
                            roll=EffectRoll.ATTACK,
                            attack_bonus=9,
                            damage=(
                                CombatDamage("1d6 + 6", DamageType.BLUDGEONING),
                                CombatDamage("2d6", DamageType.NECROTIC),
                            ),
                            notes=("While Vessel of Noc'tra is active.",),
                        ),
                    ),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[
                NamedAttackAction(
                    name="Lightning (Costs 1 Action)",
                    creature_name="Harald",
                    attack_name="Lightning",
                    use_article=False,
                ),
                MonsterAbility(
                    name="Guard the Warlord (Costs 2 Actions)",
                    description="Harald moves up to his Speed to a space within 5 feet of Vold without provoking Opportunity Attacks, and he makes one Lightning attack. The attack has Advantage if its target damaged Vold since the end of Harald's last turn.",
                    uses_ability="Lightning",
                    moves_first=True,
                    legendary_cost=2,
                ),
            ],
            legendary_resistances=2,
            lair_actions=[],
            mythic_actions=[],
        )
