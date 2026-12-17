from Core.Definitions import Condition, CreatureSize, DamageType, Skill
from Model.Creatures.Combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from Model.Creatures.MonsterAbilities import (
    MeleeAttack,
    MonsterAbility,
    MonsterCast,
    Multiattack,
    SavingThrowEffect,
)
from Core.Definitions import Ability
from Model.Content.CombatEffect import (
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from Model.Content.CombatArea import CombatArea, CombatAreaShape
from Model.Content.CombatEffect import (
    CombatCondition,
    CombatHitPoints,
    TurnEdge,
    TurnOf,
)


class CantorOfTheBlackChoir(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Cantor of the Black Choir",
            hp=65,
            ac=14,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 12,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 13,
            },
            saving_throws={},
            spell_slots={},
            cr="3",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Curse-Touched",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="voice-amplifying horn and ritual wrappings",
            hp_formula="10d8 + 20",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 3,
                Skill.RELIGION: 3,
                Skill.DECEPTION: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.FRIGHTENED],
            senses="darkvision 60 ft., Passive Perception 13",
            darkvision_ft=60,
            passive_perception=13,
            languages="Common, Undercommon (speaks only in broken, layered echoes)",
            traits=[
                MonsterAbility(
                    name="Blackened Choir",
                    description="Veins of curse-blackened blood lace the Cantor's throat and chest, drawing necrotic energy inward: the Cantor has Resistance to Necrotic damage and is immune to being Frightened, having spoken past death often enough that it no longer holds any terror for it.",
                ),
                MonsterAbility(
                    name="Brink of the Accursed",
                    description="While Bloodied, the curse strains against the Cantor's failing throat: at the start of each of its turns, the Cantor takes 3 (1d6) Necrotic damage as Noc'tra claws its way outward, but until the start of its next turn, its Curseward Lash and Speak Noc'tra deal an extra 3 (1d6) Necrotic damage and the save DC of Speak Noc'tra increases by 1. If this damage would reduce the Cantor to 0 Hit Points, it instead drops to 1 Hit Point as its ruined throat finally gives out: for the rest of the encounter it can no longer speak, and it loses access to Speak Noc'tra and Conduct the Choir, the last of its will consumed by the curse it served.",
                    at_turn_start="While Bloodied, the curse strains against the Cantor's failing throat: at the start of each of its turns, the Cantor takes 3 (1d6) Necrotic damage as Noc'tra claws its way outward, but until the start of its next turn, its Curseward Lash and Speak Noc'tra deal an extra 3 (1d6) Necrotic damage and the save DC of Speak Noc'tra increases by 1.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Cantor",
                    attacks_text="two Curseward Lash attacks",
                ),
                MonsterAbility(
                    name="Curseward Lash",
                    description="Melee or Ranged Attack Roll: +5, reach 5 ft. or range 30 ft. Hit: 11 (2d8 + 2) Necrotic damage, and the target has Disadvantage on the next saving throw it makes against a Wisdom- or Charisma-based effect before the start of the Cantor's next turn, its will already fraying at the edge of the Cantor's voice.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("2d8 + 2", DamageType.NECROTIC),),
                            notes=(
                                "Also: and the target has Disadvantage on the next saving throw it makes against a Wisdom- or Charisma-based effect before the start of the Cantor's next turn, its will already fraying at the edge of the Cantor's voice",
                            ),
                            reach_ft=5,
                            range_ft=30,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Speak Noc'tra (Recharge 5-6)",
                    description="The Cantor tears a fragment of the black word from its ruined throat in a 30-foot Cone. Each creature in the area makes a DC 11 Wisdom saving throw. Failure: 14 (4d6) Psychic damage, and the target has the Frightened condition until the end of the Cantor's next turn. Success: Half damage only. A half-second later, the word catches up to itself: at the start of the Cantor's next turn, each creature that failed the save must succeed on a DC 11 Wisdom saving throw or take 7 (2d6) Necrotic damage as the echo arrives. Whether or not the word strikes any target, the toll is real: the Cantor takes 3 (1d6) Necrotic damage as it passes through, one utterance closer to its own undoing.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.WISDOM,
                            dc=11,
                            half_on_success=True,
                            damage=(CombatDamage("4d6", DamageType.PSYCHIC),),
                            conditions=(
                                CombatCondition(
                                    Condition.FRIGHTENED,
                                    until=(TurnEdge.END, TurnOf.SOURCE),
                                ),
                            ),
                            notes=(
                                "At the start of the Cantor's next turn, each"
                                " creature that failed makes a DC 11 Wisdom save"
                                " or takes 7 (2d6) Necrotic damage.",
                                "The Cantor takes 3 (1d6) Necrotic damage.",
                            ),
                            area=CombatArea(CombatAreaShape.CONE, 30),
                        ),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Conduct the Choir",
                    description="The Cantor lets out a wordless, layered command audible to every Accursed creature within 40 feet that can hear it. Each commanded Accursed can immediately move up to its Speed and make one attack, their bodies moving in eerie unison to the Cantor's voice.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GarronTheKindly(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Garron the Kindly",
            hp=65,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="3",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Goliath",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.LARGE,
            ac_note="hide armor, natural bulk",
            hp_formula="10d10 + 10",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.MEDICINE: 5,
                Skill.INTIMIDATION: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[Condition.FRIGHTENED],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="understands Common and Goliath but can't speak; communicates by hand signs and a chalkboard he carries strapped to his back",
            traits=[
                MonsterAbility(
                    name="Field Surgeon",
                    description="Garron carries a satchel of anesthetics, clean tools, and stitched bandages, and is proficient with healer's kits. He has Advantage on Wisdom (Medicine) checks, and any creature he tends for at least 1 minute outside combat regains all of its missing Hit Points, so long as it permits the treatment.",
                ),
                MonsterAbility(
                    name="Unshaken Conviction",
                    description="Garron's certainty that he is saving the world is absolute and untouched by doubt: he can't be Frightened, and no plea, scream, or accusation slows his steady hands.",
                ),
                MonsterAbility(
                    name="The Reliquary of Voices",
                    description="Strung along Garron's belt are dozens of small glass jars, each labeled in careful handwriting with a name and a date, every one a tongue he has removed. He keeps them not as trophies but as a record of everyone he believes he has saved. Should a creature realize what the jars hold, Garron has Advantage on the Intimidation check that follows, though he intends it as reassurance, never as a threat.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Garron",
                    attacks_text="two Surgeon's Maul attacks",
                    use_article=False,
                ),
                MonsterAbility(
                    name="Surgeon's Maul",
                    description="Melee Attack Roll: +5, reach 10 ft. Hit: 14 (2d10 + 3) Bludgeoning damage.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("2d10 + 3", DamageType.BLUDGEONING),),
                            reach_ft=10,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Precise Incision",
                    description="Melee Attack Roll: +5, reach 10 ft. Hit: 9 (2d6 + 2) Slashing damage, and the target must succeed on a DC 12 Constitution saving throw or Garron's blade finds the throat with surgical precision: until the end of the target's next turn, it can't speak and can't cast spells that require a Verbal component.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("2d6 + 2", DamageType.SLASHING),),
                            notes=(
                                "Also: and the target must succeed on a DC 12 Constitution saving throw or Garron's blade finds the throat with surgical precision: until the end of the target's next turn, it can't speak and can't cast spells that require a Verbal component",
                            ),
                            reach_ft=10,
                        ),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Field Dressing (Recharge 5-6)",
                    description="Garron tends to his own wounds or those of one creature within 5 feet of him. The chosen creature regains 13 (2d8 + 4) Hit Points.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(healing=CombatHitPoints(dice="2d8 + 4")),
                    ),
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class SerCaldusTheVowOfSilence(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Ser Caldus, the Vow of Silence",
            hp=67,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 13,
            },
            saving_throws={},
            spell_slots={},
            cr="3",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Orc",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="half plate armor",
            hp_formula="9d8 + 27",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.INSIGHT: 4,
                Skill.RELIGION: 2,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="understands Common and Orc but speaks only in hand signs, honoring his order's vow",
            traits=[
                MonsterAbility(
                    name="Vow of Silence",
                    description="A hush clings to Ser Caldus and carries to his allies: each creature of his choice within 10 feet of him has Advantage on saving throws against being Frightened or Charmed by an effect that requires the source to speak or make sound.",
                ),
                MonsterAbility(
                    name="Names Unspoken",
                    description="Every tongue Ser Caldus has taken is recorded as a tattooed name on his forearm, so that someone still remembers what its owner can no longer say. He has Advantage on any Wisdom (Insight) or Intelligence (History) check made to recall the identity or history of a creature he has silenced.",
                ),
                MonsterAbility(
                    name="Undying Vow (1/Day)",
                    description="If damage would reduce Ser Caldus to 0 Hit Points, he instead drops to 1 Hit Point, his vow unwilling to let him fall before a rite is complete.",
                    per_day=1,
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Ser Caldus",
                    attacks_text="two Silencing Blade attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Silencing Blade",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("2d6 + 3", DamageType.SLASHING),),
                ),
                MonsterAbility(
                    name="Rite of Silence (3/Day)",
                    description="Immediately after hitting a creature with Silencing Blade, Ser Caldus kneels into the strike and calls the rite complete: the target takes an extra 9 (2d8) Psychic damage. If this damage reduces the target to 0 Hit Points, it dies without a sound, and each other creature within 10 feet that witnessed the kill must succeed on a DC 11 Wisdom saving throw or have the Frightened condition until the end of Ser Caldus's next turn.",
                    per_day=3,
                ),
            ],
            bonus_actions=[],
            reactions=[
                MonsterAbility(
                    name="Silent Guard",
                    description="Trigger: An allied creature within 10 feet of Ser Caldus is about to make a saving throw against an effect with a Verbal component or one that relies on sound, such as a scream or a shouted command. Response: That ally has Advantage on the saving throw, Ser Caldus's vow standing between his allies and the voice of the curse.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GreypawCR3(ExtendedCombatantData):
    """Greypaw's third and strongest tier (CR 3). Grows from GreypawCR1
    (CR 1) and GreypawCR2 (CR 2), keeping CR 2's Hold for the Axe and
    Stonehill Guardian; new at this tier: Bloodied Frenzy and the heavier
    2d8 Bite. Greypaw is a party ally, so he is allowed more than the usual
    4 abilities (the user, 2026-12-16)."""

    def __init__(self):
        super().__init__(
            combatant_type="Greypaw",
            hp=75,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 18,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 5,
            },
            saving_throws={
                Ability.STRENGTH: 5,
            },
            spell_slots={},
            cr="3",
            monster_type=MonsterType.BEAST,
            monster_type_note="Mutated",
            alignment=Alignment.UNALIGNED,
            size=CreatureSize.LARGE,
            ac_note="Thick Hide",
            hp_formula="10d10 + 20",
            speed_ground_ft=40,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 6,
                Skill.SURVIVAL: 4,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., keen smell, Passive Perception 16",
            darkvision_ft=60,
            passive_perception=16,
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
                MonsterAbility(
                    name="Bloodied Frenzy",
                    description="Greypaw has advantage on attacking bloodied creatures.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Greypaw",
                    attacks_text="two Bite attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Bite",
                    attack_bonus=6,
                    reach_ft=5,
                    damage=(CombatDamage("2d8 + 4", DamageType.PIERCING),),
                    additional_ruling="If the target is a Medium or smaller creature, it must succeed on a DC 12 Strength saving throw or be knocked Prone.",
                    hit_notes=(
                        "Also: If the target is a Medium or smaller creature, it must succeed on a DC 12 Strength saving throw or be knocked Prone",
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
                                "Only a Medium or smaller creature that has the Prone condition",
                                "Also: The target has the Grappled condition (escape DC 12)",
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


class MirelleTheGildedKnight(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Mirelle, the Gilded Knight",
            description="A princess cursed into a towering knight of living gold, wielding a sword as tall as she is.",
            hp=68,
            ac=17,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 10,
            },
            saving_throws={},
            spell_slots={},
            cr="3",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Cursed",
            alignment=Alignment.LAWFUL_NEUTRAL,
            size=CreatureSize.LARGE,
            ac_note="golden plate",
            hp_formula="8d10 + 24",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[
                Condition.CHARMED,
            ],
            senses="Passive Perception 11",
            passive_perception=11,
            languages="Common",
            traits=[
                MonsterAbility(
                    name="Royal Resolve (1/Day)",
                    description="If Mirelle fails a saving throw, she can choose to succeed instead (Legendary Resistance). When she does, the gold cracks for a moment, and the princess beneath speaks a few words in her own voice before the curse takes her back.",
                    per_day=1,
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Mirelle",
                    attacks_text="two Gilded Greatsword attacks",
                    use_article=False,
                ),
                MeleeAttack(
                    name="Gilded Greatsword",
                    attack_bonus=5,
                    reach_ft=10,
                    damage=(CombatDamage("2d6 + 3", DamageType.SLASHING),),
                    additional_ruling="Once per turn, if Mirelle had Advantage on the attack roll and the target is Medium or smaller, the target also has the Prone condition.",
                    # Its text would read as Prone on every hit: it's only
                    # with Advantage, so it's the GM's to add.
                    hit_notes=(
                        "Once per turn, with Advantage on the attack roll,"
                        " a Medium or smaller target also has the Prone"
                        " condition: add it by hand.",
                    ),
                ),
                SavingThrowEffect(
                    name="Golden Arc (Recharge 5-6)",
                    ability=Ability.STRENGTH,
                    dc=12,
                    target="each creature in a 15-foot Cone",
                    damage=(CombatDamage("2d8 + 3", DamageType.SLASHING),),
                    half_on_success=True,
                    failure_conditions=(CombatCondition(Condition.PRONE),),
                    save_notes=("Also: and the target has the Prone condition",),
                    area=CombatArea(CombatAreaShape.CONE, 15),
                    failure_effect="and the target has the Prone condition",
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


class VoldWarlordOfTheBlackTongues(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Vold, Warlord of the Black Tongues",
            description="Orc warlord of the Black Tongues, the cult spreading the curse of Noc'tra, and the one who poured the curse into Harald, Clan Leader of Stonehill. He leads from the front with a black-rusted greataxe and keeps a few binding prayers to the lich for those who get too close. Vold is the anchor of Harald's Vessel of Noc'tra: while Vold is within 60 feet of Harald and isn't Incapacitated, Harald heals each turn and hits harder, so killing or incapacitating Vold shuts the Vessel off.",
            hp=82,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 16,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 14,
            },
            saving_throws={},
            spell_slots={},
            cr="3",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Orc",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="chain mail",
            hp_formula="11d8 + 33",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.ATHLETICS: 5, Skill.INTIMIDATION: 4},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            spell_save_dc=12,
            spell_attack_bonus=4,
            languages="Common, Orc",
            traits=[
                MonsterAbility(
                    name="Relentless (1/Day)",
                    description="If Vold is reduced to 0 Hit Points but not killed outright, he drops to 1 Hit Point instead, the curse in his black tongue refusing to let its anchor fall.",
                    per_day=1,
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Vold",
                    attacks_text="two Noc'tra Greataxe attacks",
                    extra_ruling="He can replace one attack with a use of Spellcasting to cast Command.",
                    use_article=False,
                    casts=(MonsterCast("Command"),),
                ),
                MeleeAttack(
                    name="Noc'tra Greataxe",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(
                        CombatDamage("1d12 + 3", DamageType.SLASHING),
                        CombatDamage("1d6", DamageType.NECROTIC),
                    ),
                ),
                MonsterAbility(
                    name="Spellcasting",
                    description="Vold casts one of the following spells, using Charisma as the spellcasting ability (spell save DC 12, +4 to hit with spell attacks): 2/Day each: Bane, Command. 1/Day: Blindness/Deafness.",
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
