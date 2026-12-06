from Core.Definitions import Ability, Condition, CreatureSize, DamageType, Skill
from Model.Creatures.Combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from Model.Creatures.MonsterAbilities import (
    DiceType,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    NamedAttackAction,
)
from Model.Content.CombatEffect import (
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    EffectRoll,
)


class HaraldCursed(ExtendedCombatantData):
    """Harald, Clan Leader of the Stonehill dwarves (father of Harat, son of
    Haragrim), pumped full of the curse by the Black Tongues. Boss of the
    Curse of the Lich fight "Cursed Harald", where three Curse Channelers of
    the Black Tongues (CR 2) feed his Vessel of Noc'tra trait."""

    def __init__(self):
        super().__init__(
            combatant_type="Harald, Cursed Clan Leader",
            description="Clan Leader of the Stonehill dwarves, father of Harat and son of Haragrim. The Black Tongues have poured the curse into him until his veins run black, and three Curse Channelers stand back chanting Noc'tra to keep it flowing. He still fights like the warlord of Stonehill, only harder. Harald can take 3 legendary actions per round, one at a time, each immediately after another creature's turn; he regains them at the start of his turn.",
            hp=153,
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
                Ability.CONSTITUTION: 7,
                Ability.WISDOM: 5,
            },
            spell_slots={},
            cr="8",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="splint armor",
            hp_formula="18d8 + 72",
            speed_ground_ft=25,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 8, Skill.INTIMIDATION: 6},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.CHARMED, Condition.FRIGHTENED],
            senses="Darkvision 60 ft., Passive Perception 12",
            darkvision_ft=60,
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
                    description="While at least one Curse Channeler of the Black Tongues within 60 feet of Harald doesn't have the Incapacitated condition, the curse pours into him and this trait is active. While it is active, Harald regains 10 Hit Points at the start of each of the clan leader's turns, and his Clanbreaker Axe deals an extra 7 (2d6) Necrotic damage on a hit. When no such channeler remains, the black light in his veins gutters and the trait stops working until one does.",
                    combat_effects=(
                        CombatEffect(
                            name="Vessel of Noc'tra",
                            healing=CombatHitPoints("10"),
                            targets_self=True,
                            notes=(
                                "Only while a Curse Channeler of the Black Tongues"
                                " within 60 feet of Harald isn't Incapacitated.",
                            ),
                        ),
                    ),
                    at_turn_start="While it is active, Harald regains 10 Hit Points at the start of each of the clan leader's turns, and his Clanbreaker Axe deals an extra 7 (2d6) Necrotic damage on a hit.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Harald",
                    attacks_text="two Clanbreaker Axe attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Clanbreaker Axe",
                    attack_bonus=8,
                    reach_ft=5,
                    dice_count=1,
                    dice_type=DiceType.D12,
                    damage_bonus=5,
                    damage_type=DamageType.SLASHING,
                    additional_ruling="While Vessel of Noc'tra is active, the target also takes 7 (2d6) Necrotic damage.",
                    combat_effects=(
                        CombatEffect(
                            name="Clanbreaker Axe",
                            roll=EffectRoll.ATTACK,
                            attack_bonus=8,
                            damage=(CombatDamage("1d12 + 5", DamageType.SLASHING),),
                        ),
                        CombatEffect(
                            name="Clanbreaker Axe (Vessel active)",
                            roll=EffectRoll.ATTACK,
                            attack_bonus=8,
                            damage=(
                                CombatDamage("1d12 + 5", DamageType.SLASHING),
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
                    name="Clanbreaker Axe (Costs 1 Action)",
                    creature_name="Harald",
                    attack_name="Clanbreaker Axe",
                    use_article=False,
                    uses_ability="Clanbreaker Axe",
                ),
                MonsterAbility(
                    name="Guard the Channelers (Costs 2 Actions)",
                    description="Harald moves up to his Speed to a space within 5 feet of a Curse Channeler of the Black Tongues without provoking Opportunity Attacks, and he makes one Clanbreaker Axe attack. The attack has Advantage if its target damaged a Curse Channeler since the end of Harald's last turn.",
                    uses_ability="Clanbreaker Axe",
                    moves_first=True,
                    legendary_cost=2,
                ),
            ],
            legendary_resistances=2,
            lair_actions=[],
            mythic_actions=[],
        )
