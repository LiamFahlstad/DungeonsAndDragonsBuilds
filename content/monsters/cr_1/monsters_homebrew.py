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
    Flyby,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    RangedAttack,
    SavingThrowEffect,
)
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
from rules.species import Species
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.modifiers import ArmorClass
from combat_effects.action_type import ActionType
from combat_effects.triggers import CombatTrigger, TriggerAim, TriggerEvent


class CommonCultist(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Common Cultist",
            hp=28,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 11,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 9,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Cultist",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="scavenged padding",
            hp_formula="5d8+5",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.RELIGION: 1,
                Skill.INTIMIDATION: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Common",
            traits=[
                MonsterAbility(
                    name="Zealous Communion",
                    description="While a Priest of the Black Tongues or a Cantor of the Black Choir is within 30 feet of the cultist, the cultist fights with the reckless fervor of the newly converted and has Advantage on attack rolls.",
                ),
                MonsterAbility(
                    name="Strength of the Faithful Mob",
                    description="The cultist has Advantage on an attack roll against a creature if at least one of the cultist's allies is within 5 feet of that creature and the ally doesn't have the Incapacitated condition.",
                ),
                MonsterAbility(
                    name="Marked for the Choir",
                    description="Ritual scarring rings the cultist's throat, and its vestments are stitched shut at the collar in imitation of the silence to come. The sight unsettles the faithless, and the cultist has Advantage on Charisma (Intimidation) checks against any creature that can see these markings.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Scavenged Sickle",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
                ),
                RangedAttack(
                    name="Scavenged Sling",
                    attack_bonus=4,
                    range_ft=30,
                    long_range_ft=120,
                    damage=(CombatDamage("1d4 + 2", DamageType.BLUDGEONING),),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Fanatic's Surge",
                    description="The cultist recites a fragment of the Black Choir's litany, gaining Advantage on its next attack roll before the end of its turn.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class AccursedGroupOf3(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Accursed Group (3)",
            hp=30,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 11,
                Ability.CHARISMA: 5,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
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
                    description="30-21: 3 attacks, 20-11: 2 attacks, 10-1: 1 attack. An attack can be either a Smash or a Grab.",
                    attacks=(AttackSet(3, ("Smash", "Grab"), hp_each=10),),
                ),
                MeleeAttack(
                    name="Smash",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 1", DamageType.BLUDGEONING),),
                ),
                MonsterAbility(
                    name="Grab",
                    description="reach 5 ft. If the target is a Medium or smaller creature, it has the Grappled condition (escape DC 12).",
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


class CurseCracked(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Curse Cracked",
            hp=26,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 14,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="unnaturally cracked hide",
            hp_formula="5d8+5",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[
                DamageTypeEntry(
                    damage_types=[DamageType.BLUDGEONING],
                    note="",
                ),
            ],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.FORCE], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="understands Common but can barely speak, its jaw held together by glowing cracks",
            traits=[
                MonsterAbility(
                    name="Unstable Vessel",
                    description="Whenever the Curse Cracked takes 5 or more Bludgeoning, Piercing, or Slashing damage from a single attack, the fractures spread across its body flare and destabilize. Until the end of its next turn, its Curse Bolt attack has Disadvantage and deals only half damage.",
                ),
            ],
            actions=[
                RangedAttack(
                    name="Curse Bolt",
                    attack_bonus=5,
                    range_ft=60,
                    damage=(CombatDamage("2d6 + 2", DamageType.FORCE),),
                ),
                MonsterAbility(
                    name="Cracking Surge (Recharge 5-6)",
                    description="The cracks across the Curse Cracked's body flare with searing light. Each creature within 10 feet of it must make a DC 12 Dexterity saving throw, taking 10 (3d6) Force damage on a failed save, or half as much damage on a successful one.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.EMANATION, 10)),
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Fractured Step",
                    description="The Curse Cracked dissolves into a spray of glowing cracks and reforms in an unoccupied space it can see within 15 feet. This movement doesn't provoke Opportunity Attacks.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class CurseBodyBroken(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Curse Body Broken",
            hp=32,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 6,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 6,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="grotesquely warped bone and hide",
            hp_formula="5d8+10",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[
                DamageTypeEntry(damage_types=[DamageType.PSYCHIC], note=""),
            ],
            damage_resistances=[
                DamageTypeEntry(
                    damage_types=[
                        DamageType.BLUDGEONING,
                        DamageType.PIERCING,
                        DamageType.SLASHING,
                    ],
                    note="",
                ),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., Passive Perception 10",
            darkvision_ft=60,
            passive_perception=10,
            languages="understands Common and can speak, though only through Scream of the Trapped",
            traits=[
                MonsterAbility(
                    name="Impossible Anatomy",
                    description="The curse has broken the victim's body into an eldritch shape with no fixed physiology: bones jut at wrong angles and pieces of flesh float apart from one another. Blows that would fell an ordinary creature glance from its disjointed form, granting it Resistance to Bludgeoning, Piercing, and Slashing damage.",
                ),
                MonsterAbility(
                    name="Still Me",
                    description="Whenever the Curse Body Broken takes Psychic damage or fails a saving throw against an effect that would Frighten, Charm, or Stun it, the trapped victim's own will claws its way to the surface for an instant, wrestling control from the curse. It loses its next action and reaction.",
                ),
            ],
            actions=[
                Multiattack(
                    creature_name="Curse Body Broken",
                    attacks=(AttackSet(2, ("Eldritch Strike",)),),
                ),
                MonsterAbility(
                    name="Eldritch Strike",
                    description="Melee Attack Roll: +5, reach 10 ft. Hit: 7 (1d8 + 3) Bludgeoning damage, and the target must succeed on a DC 12 Strength saving throw or have the Prone condition as the impossibly bent limb wrenches it off balance.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("1d8 + 3", DamageType.BLUDGEONING),),
                            conditions=(CombatCondition(Condition.PRONE),),
                            notes=(
                                "Also: and the target must succeed on a DC 12 Strength saving throw or have the Prone condition as the impossibly bent limb wrenches it off balance",
                            ),
                            reach_ft=10,
                        ),
                    ),
                ),
                MonsterAbility(
                    name="Scream of the Trapped (Recharge 5-6)",
                    description="For one horrible instant, the victim's own voice tears free from the curse's grip in a scream of agony. Each creature within 20 feet that can hear the Curse Body Broken must succeed on a DC 12 Wisdom saving throw or have the Frightened condition until the end of the Curse Body Broken's next turn.",
                    recharge=5,
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Grasping Mutation",
                    description="Melee Attack Roll: +5, reach 15 ft. Hit: 5 (1d6 + 3) Bludgeoning damage, and the target has the Grappled condition (escape DC 13) if the Curse Body Broken doesn't have another creature grappled with this action.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.ATTACK,
                            attack_bonus=5,
                            damage=(CombatDamage("1d6 + 3", DamageType.BLUDGEONING),),
                            conditions=(CombatCondition(Condition.GRAPPLED),),
                            notes=(
                                "Also: and the target has the Grappled condition (escape DC 13) if the Curse Body Broken doesn't have another creature grappled with this action",
                            ),
                            reach_ft=15,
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


class CurseMindBroken(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Curse Mind Broken",
            hp=27,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 11,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 14,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="curse-flesh where a face should be",
            hp_formula="5d8+5",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.PSYCHIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.CHARMED, Condition.FRIGHTENED],
            senses="darkvision 60 ft., Passive Perception 6",
            darkvision_ft=60,
            passive_perception=6,
            languages="none, save for a ceaseless overlapping whisper of borrowed voices",
            traits=[
                MonsterAbility(
                    name="Leaking Curse",
                    description="Immediately after a creature hits the Curse Mind Broken with a melee attack, raw curse-energy lashes out from the wound. That creature takes 3 (1d6) Psychic damage.",
                ),
                MonsterAbility(
                    name="Broken Mind",
                    description="There is no longer a mind here to break. The Curse Mind Broken can't be Charmed or Frightened, and it has Advantage on saving throws against any other effect that targets the mind.",
                ),
            ],
            actions=[
                RangedAttack(
                    name="Mind Lash",
                    attack_bonus=5,
                    range_ft=30,
                    damage=(CombatDamage("2d6 + 2", DamageType.PSYCHIC),),
                ),
                MonsterAbility(
                    name="Memory Shatter (Recharge 5-6)",
                    description="One creature the Curse Mind Broken can see within 30 feet must succeed on a DC 12 Wisdom saving throw or have the Stunned condition until the end of its next turn, as fragments of stolen memory overwhelm its mind.",
                    recharge=5,
                ),
                MonsterAbility(
                    name="Whispering Madness",
                    description="Each creature within 15 feet of the Curse Mind Broken that can hear its ceaseless whispering has Disadvantage on Concentration saving throws and can't speak or cast spells with a Verbal component clearly enough to be understood.",
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.EMANATION, 15)),
                    ),
                ),
                MonsterAbility(
                    name="Curse Discharge (Recharge 5-6)",
                    description="Raw curse-magic bursts outward in a wave. Each creature within 15 feet of the Curse Mind Broken must make a DC 12 Dexterity saving throw, taking 16 (3d10) Force damage on a failed save, or half as much damage on a successful one.",
                    recharge=5,
                    combat_effects=(
                        CombatEffect(area=CombatArea(CombatAreaShape.EMANATION, 15)),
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


class HaratCR1(ExtendedCombatantData):
    """Harat's second tier (CR 1), between HaratCR1_2 (CR 1/2, built on
    the official Tough) and HaratCR2 (CR 2, built toward the
    official Berserker). New at this tier: a shield, Multiattack with Thunder,
    and the Shield of Stonehill reaction to protect adjacent allies."""

    def __init__(self):
        super().__init__(
            combatant_type="Harat, Shield of Stonehill",
            description="Harald's son has started to earn his place in the clan: still stubborn, but now he plants himself in front of his friends instead of charging ahead.",
            hp=26,
            ac=15,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 15,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 9,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Dwarf",
            species=CreatureSpecies(Species.DWARF, "Harat", use_article=False),
            alignment=Alignment.LAWFUL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="chain shirt, shield",
            hp_formula="4d8 + 8",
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
                Multiattack(
                    creature_name="Harat",
                    attacks=(AttackSet(2, ("Thunder",)),),
                    use_article=False,
                ),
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
            reactions=[
                MonsterAbility(
                    name="Shield of Stonehill",
                    description="Trigger: A creature Harat can see makes an attack roll against an ally within 5 feet of him. Response: Harat interposes his shield, imposing Disadvantage on the attack roll.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GreypawCR1(ExtendedCombatantData):
    """Greypaw's first tier (CR 1), built on the official Dire Wolf (CR 1):
    a single prone-free Bite and the tracker's senses. Grows into GreypawCR2
    (CR 2) and then GreypawCR3 (CR 3, cr_3/monsters_homebrew.py)."""

    def __init__(self):
        super().__init__(
            combatant_type="Greypaw (Young)",
            hp=30,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 13,
                Ability.CONSTITUTION: 15,
                Ability.INTELLIGENCE: 3,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 5,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.BEAST,
            monster_type_note="Mutated",
            alignment=Alignment.UNALIGNED,
            size=CreatureSize.LARGE,
            ac_note="Thick Hide",
            hp_formula="4d10 + 8",
            speed_ground_ft=40,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.PERCEPTION: 3,
                Skill.SURVIVAL: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 60 ft., keen smell, Passive Perception 13",
            darkvision_ft=60,
            passive_perception=13,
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
                MeleeAttack(
                    name="Bite",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("1d10 + 3", DamageType.PIERCING),),
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class GoblinKingCR1(ExtendedCombatantData):
    """The Goblin King's first tier (CR 1), before he grows into GoblinKingCR4.
    The official Goblin Boss (CR 1) stat block -- Scimitar/Shortbow
    Multiattack and Redirect Attack -- with Royal Command (one goblin) in
    place of Nimble Escape."""

    def __init__(self):
        super().__init__(
            combatant_type="Goblin King (Upstart)",
            hp=21,
            ac=17,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 15,
                Ability.CONSTITUTION: 10,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 8,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.FEY,
            monster_type_note="Goblinoid",
            alignment=Alignment.CHAOTIC_NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="chain shirt, shield",
            hp_formula="6d6",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.INTIMIDATION: 3, Skill.STEALTH: 6},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 9",
            darkvision_ft=60,
            passive_perception=9,
            languages="Common, Goblin",
            traits=[],
            actions=[
                Multiattack(
                    creature_name="goblin",
                    attacks=(AttackSet(2, ("Scimitar", "Shortbow")),),
                ),
                MeleeAttack(
                    name="Scimitar",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
                    additional_ruling="If the attack roll had Advantage, the target takes an extra 2 (1d4) Slashing damage.",
                    hit_notes=(
                        "Also: If the attack roll had Advantage, the target takes an extra 2 (1d4) Slashing damage",
                    ),
                ),
                RangedAttack(
                    name="Shortbow",
                    attack_bonus=4,
                    range_ft=80,
                    long_range_ft=320,
                    damage=(CombatDamage("1d6 + 2", DamageType.PIERCING),),
                    additional_ruling="If the attack roll had Advantage, the target takes an extra 2 (1d4) Piercing damage.",
                    hit_notes=(
                        "Also: If the attack roll had Advantage, the target takes an extra 2 (1d4) Piercing damage",
                    ),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Royal Command",
                    description="The goblin barks an order at one allied goblin within 30 feet of it that can hear it. That goblin can take a Reaction to move up to half its Speed and make one weapon attack.",
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Redirect Attack",
                    description="Trigger: A creature the goblin can see makes an attack roll against it. Response: The goblin chooses a Medium or Small ally within 5 feet of itself. The goblin and that ally swap places, and the ally becomes the target of the attack instead.",
                ),
            ],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class HumanPaladinOfDevotion(ExtendedCombatantData):
    """Tank: a simplified level 3 Oath of Devotion Paladin (Human). Taunts
    with Compelled Duel, smites with a radiant longsword and patches itself up
    with Lay on Hands."""

    def __init__(self):
        super().__init__(
            combatant_type="Human Paladin of Devotion",
            hp=38,
            ac=16,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 10,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 12,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Human, Paladin",
            alignment=Alignment.LAWFUL_GOOD,
            size=CreatureSize.MEDIUM,
            ac_note="scale mail, shield",
            hp_formula="7d8 + 7",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.ATHLETICS: 4,
                Skill.INTIMIDATION: 3,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 10",
            passive_perception=10,
            languages="Common, Dwarvish",
            traits=[
                MonsterAbility(
                    name="Divine Smite (2/Day)",
                    description="Immediately after the paladin hits a creature with a melee weapon, the target takes an extra 9 (2d8) Radiant damage.",
                    combat_effects=(
                        CombatEffect(
                            damage=(CombatDamage("2d8", DamageType.RADIANT),),
                            notes=(
                                "Right after a melee weapon hit: target the creature it hit.",
                            ),
                        ),
                    ),
                    per_day=2,
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Sacred Longsword",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(CombatDamage("1d8 + 2", DamageType.RADIANT),),
                ),
                MonsterAbility(
                    name="Compelled Duel (1/Day)",
                    description="The paladin challenges one creature it can see within 30 feet. The target must succeed on a DC 11 Wisdom saving throw or, for 1 minute (Concentration), have Disadvantage on attack rolls against creatures other than the paladin, and must succeed on a DC 11 Wisdom saving throw to willingly move more than 30 feet away from it. The effect ends early if the paladin attacks or casts a spell at another creature.",
                    combat_effects=(
                        CombatEffect(
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.WISDOM,
                            dc=11,
                            conditions=(
                                CombatCondition("Compelled Duel", duration_seconds=60),
                            ),
                            concentration=True,
                            notes=(
                                "It has Disadvantage on attack rolls against"
                                " creatures other than the paladin, and needs a"
                                " DC 11 Wisdom save to willingly move more than"
                                " 30 feet away from it.",
                                "It ends early if the paladin attacks or casts a"
                                " spell at another creature.",
                            ),
                        ),
                    ),
                    per_day=1,
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Lay on Hands",
                    description="The paladin touches itself or another creature and restores Hit Points from a pool of 15 that refills when it finishes a Long Rest, or spends 5 from the pool to end the Poisoned condition on the creature.",
                    combat_effects=(
                        CombatEffect(
                            healing=CombatHitPoints(),  # what it spends from the pool
                            notes=(
                                "Type the Hit Points it spends from its pool of 15"
                                " (refilled on a Long Rest).",
                                "Or 5 from the pool ends the Poisoned condition:"
                                " take it off by hand.",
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


class OrcAssassin(ExtendedCombatantData):
    """DPS: a simplified level 3 Assassin Rogue (Orc). Strikes first with
    Assassinate, darts in and out with Cunning Action, and shrugs off its
    first killing blow with Relentless Endurance."""

    def __init__(self):
        super().__init__(
            combatant_type="Orc Assassin",
            hp=22,
            ac=14,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 10,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 10,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Orc, Rogue",
            species=CreatureSpecies(Species.ORC, "assassin"),
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="leather armor",
            hp_formula="4d8 + 4",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={
                Skill.ACROBATICS: 5,
                Skill.PERCEPTION: 2,
                Skill.STEALTH: 7,
            },
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Passive Perception 12",
            passive_perception=12,
            languages="Common, Orc, Thieves' Cant",
            traits=[
                MonsterAbility(
                    name="Assassinate and Sneak Attack",
                    description="The assassin has Advantage on Initiative rolls, and during the first round of combat it has Advantage on attack rolls against any creature that hasn't taken a turn yet. Once per turn, it deals an extra 7 (2d6) damage when it hits with a weapon attack that has Advantage, or when the target is within 5 feet of one of its allies that doesn't have the Incapacitated condition.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Shortsword",
                    attack_bonus=5,
                    reach_ft=5,
                    damage=(CombatDamage("1d6 + 3", DamageType.PIERCING),),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Cunning Action",
                    description="The assassin takes the Dash, Disengage, or Hide action.",
                ),
            ],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class Marda(ExtendedCombatantData):
    def __init__(self):
        super().__init__(
            combatant_type="Marda",
            description="A friend of the party, turned into an Accursed. Far frailer than Braud, she keeps to his side, and the curse speaks through her in the voice the party remembers.",
            hp=27,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 9,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 13,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.UNDEAD,
            monster_type_note="",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="",
            hp_formula="6d8",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.POISON], note=""),
            ],
            condition_immunities=[Condition.EXHAUSTION, Condition.POISONED],
            senses="darkvision 60 ft., Passive Perception 11",
            darkvision_ft=60,
            passive_perception=11,
            languages="understands Common; speaks only in fragments of things she once said",
            traits=[
                MonsterAbility(
                    name="Braud's Shadow",
                    description="Marda has Advantage on attack rolls against any creature within 5 feet of Braud.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Raking Nails",
                    attack_bonus=4,
                    reach_ft=5,
                    damage=(
                        CombatDamage("1d6 + 2", DamageType.SLASHING),
                        CombatDamage("1d6", DamageType.NECROTIC),
                    ),
                ),
                SavingThrowEffect(
                    name="Familiar Voice (Recharge 5-6)",
                    recharge=5,
                    ability=Ability.WISDOM,
                    dc=12,
                    target="one creature Marda can see within 30 feet that can hear her",
                    damage=(CombatDamage("2d8", DamageType.PSYCHIC),),
                    half_on_success=True,
                    save_notes=(
                        "On a failure the target also can't make attack rolls against Marda or Braud until the start of Marda's next turn",
                    ),
                    failure_effect="and the target can't make attack rolls against Marda or Braud until the start of Marda's next turn",
                ),
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class CurseChannelerOfTheBlackTongues(ExtendedCombatantData):
    """Cultist of the Curse of the Lich fight "Cursed Harald": three of them
    stand back and boost Harald (HaraldCursed, CR 7): each spends its Bonus
    Action to raise his AC by 1 and its Reaction to heal him when he's
    attacked (after the Warding Flare trigger, "a creature makes an attack
    roll"). It bursts with the curse when it dies
    (after the Death Burst of the official mephits and Gas Spore Fungus).
    Fragile on purpose: a priority target. CR 1."""

    def __init__(self):
        super().__init__(
            combatant_type="Curse Channeler of the Black Tongues",
            description="A cultist whose black tongue murmurs Noc'tra without end. Each one that chants toward Harald raises his AC, and each one knits his wounds shut when he's attacked, so the party should want to kill them first, but the curse in them bursts out when they die.",
            hp=22,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 9,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 12,
                Ability.INTELLIGENCE: 10,
                Ability.WISDOM: 12,
                Ability.CHARISMA: 10,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.HUMANOID,
            monster_type_note="Cultist",
            alignment=Alignment.NEUTRAL_EVIL,
            size=CreatureSize.MEDIUM,
            ac_note="leather vestments",
            hp_formula="5d8",
            speed_ground_ft=30,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.RELIGION: 2},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.NECROTIC], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[Condition.FRIGHTENED],
            senses="Darkvision 60 ft., Passive Perception 11",
            darkvision_ft=60,
            passive_perception=11,
            languages="Common, Deep Speech",
            traits=[
                MonsterAbility(
                    name="Curse Burst",
                    description="The channeler bursts when it dies, the curse in it spilling out. Constitution Saving Throw: DC 12, each creature in a 10-foot Emanation originating from the channeler. Failure: 7 (2d6) Necrotic damage. Success: Half damage.",
                    combat_effects=(
                        CombatEffect(
                            name="Curse Burst",
                            roll=EffectRoll.SAVE,
                            save_ability=Ability.CONSTITUTION,
                            dc=12,
                            half_on_success=True,
                            damage=(CombatDamage("2d6", DamageType.NECROTIC),),
                            area=CombatArea(CombatAreaShape.EMANATION, 10),
                            trigger=CombatTrigger(
                                TriggerEvent.DROPS_TO_ZERO,
                                optional=False,
                                aim=TriggerAim.OTHERS,
                            ),
                            notes=(
                                "Each creature within 10 feet of the channeler"
                                " as it dies, its allies too.",
                            ),
                        ),
                    ),
                ),
            ],
            actions=[
                RangedAttack(
                    name="Black Whisper",
                    attack_bonus=4,
                    range_ft=60,
                    damage=(CombatDamage("1d8 + 2", DamageType.NECROTIC),),
                ),
            ],
            bonus_actions=[
                MonsterAbility(
                    name="Chorus of Noc'tra",
                    description="The channeler chants Noc'tra toward Harald. If he is within 60 feet of the channeler and it can see him, Harald gains a +1 bonus to AC until the start of the channeler's next turn. This bonus stacks with the bonus from other Curse Channelers' Chorus of Noc'tra, to a maximum of +3.",
                    combat_effects=tuple(
                        CombatEffect(
                            name=f"Chorus of Noc'tra: {bonus:+d} AC",
                            conditions=(
                                CombatCondition(
                                    f"Chorus of Noc'tra {bonus:+d}",
                                    modifiers=(ArmorClass(bonus),),
                                ),
                            ),
                            notes=(
                                f"On Harald, while {bonus} of the Curse Channelers"
                                " have chanted since the start of their last"
                                " turns. Keep one Chorus badge on him, and swap"
                                " it as that number changes.",
                            ),
                        )
                        for bonus in (1, 2, 3)
                    ),
                ),
            ],
            reactions=[
                MonsterAbility(
                    name="Black Mending",
                    description="Trigger: A creature the channeler can see makes an attack roll against Harald while he is within 60 feet of the channeler. Response: The channeler hisses Noc'tra at Harald's wounds, and he regains 5 (1d6 + 2) Hit Points.",
                    combat_effects=(
                        CombatEffect(
                            name="Black Mending",
                            action_type=ActionType.REACTION,
                            healing=CombatHitPoints("1d6 + 2"),
                            trigger=CombatTrigger(
                                TriggerEvent.ATTACKS,
                                enemy_only=True,
                                sees=True,
                                when="the attack roll is against Harald, within 60 feet of the channeler",
                                aim=TriggerAim.ANOTHER,
                            ),
                            notes=(
                                "Pick Harald: the heal goes on him, not the attacker.",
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


class PresentMimic(ExtendedCombatantData):
    """A mimic that has taken the shape of a Christmas present, waiting among
    the real ones in the attic ("A Christmas Guest" one-shot)."""

    def __init__(self):
        super().__init__(
            combatant_type="Present Mimic",
            description="A large gift box in green-and-gold paper with a fat red bow. When someone reaches for it, the lid yawns open on rows of teeth and the sticky paper clings to their hands.",
            hp=22,
            ac=12,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 16,
                Ability.DEXTERITY: 12,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 5,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 8,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.MONSTROSITY,
            monster_type_note="",
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="natural armor",
            hp_formula="4d8 + 4",
            speed_ground_ft=20,
            speed_fly_ft=None,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.STEALTH: 4},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[
                DamageTypeEntry(damage_types=[DamageType.ACID], note=""),
            ],
            condition_immunities=[Condition.PRONE],
            senses="darkvision 60 ft., Passive Perception 12",
            darkvision_ft=60,
            passive_perception=12,
            languages="",
            traits=[
                MonsterAbility(
                    name="False Appearance",
                    description="While the mimic is motionless, it is indistinguishable from an ordinary wrapped Christmas present.",
                ),
                MonsterAbility(
                    name="Sticky Wrapping",
                    description="A Medium or smaller creature that touches the mimic or hits it with a melee attack has the Grappled condition (escape DC 13) and is stuck to its wrapping paper. Ability checks made to escape this grapple have Disadvantage.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Lid Bite",
                    attack_bonus=5,
                    attack_bonus_note="(with Advantage against a creature grappled by the mimic)",
                    damage=(
                        CombatDamage("2d8 + 3", DamageType.PIERCING),
                        CombatDamage("1d4", DamageType.ACID),
                    ),
                ),
                MeleeAttack(
                    name="Ribbon Lash",
                    attack_bonus=5,
                    reach_ft=10,
                    damage=(CombatDamage("1d10 + 3", DamageType.BLUDGEONING),),
                    additional_ruling="The mimic pulls the target up to 5 feet straight toward it.",
                    extra_effects=(
                        CombatEffect(
                            name="Ribbon Lash: Pull",
                            spends_use=False,
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Ribbon Lash",
                            ),
                            push=CombatPush(5, up_to=True, toward=True),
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


class CoalCrow(ExtendedCombatantData):
    """One of the two crows that fly with Krampus in "A Christmas Guest":
    they mob whoever stands next to him and blind whoever pins him down,
    so the party can't lock the boss down alone."""

    def __init__(self):
        super().__init__(
            combatant_type="Coal Crow",
            description="A crow as big as a dog, with soot falling from its feathers and eyes that glow like embers. Krampus's crows sit on the roofs on Christmas Eve and watch the children through the windows, and they caw the names of the naughty ones to their master.",
            hp=33,
            ac=13,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 8,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 14,
                Ability.INTELLIGENCE: 7,
                Ability.WISDOM: 10,
                Ability.CHARISMA: 10,
            },
            saving_throws={},
            spell_slots={},
            cr="1",
            monster_type=MonsterType.FIEND,
            monster_type_note="",
            alignment=Alignment.LAWFUL_EVIL,
            size=CreatureSize.SMALL,
            ac_note="",
            hp_formula="6d6 + 12",
            speed_ground_ft=10,
            speed_fly_ft=50,
            speed_climb_ft=None,
            speed_special_rules="",
            skills={Skill.PERCEPTION: 2},
            damage_vulnerabilities=[],
            damage_resistances=[
                DamageTypeEntry(damage_types=[DamageType.FIRE], note=""),
            ],
            damage_immunities=[],
            condition_immunities=[],
            senses="darkvision 120 ft., Passive Perception 12",
            darkvision_ft=120,
            passive_perception=12,
            languages="understands Abyssal and Common but can't speak",
            traits=[
                Flyby(creature_name="crow"),
                MonsterAbility(
                    name="Mobbing",
                    description="The crow has Advantage on attack rolls against a creature within 5 feet of Krampus.",
                ),
            ],
            actions=[
                MeleeAttack(
                    name="Beak",
                    attack_bonus=5,
                    damage=(
                        CombatDamage("1d10 + 3", DamageType.PIERCING),
                        CombatDamage("1d4", DamageType.FIRE),
                    ),
                ),
                SavingThrowEffect(
                    name="Soot Burst (Recharge 5-6)",
                    ability=Ability.DEXTERITY,
                    dc=12,
                    target="each creature other than Krampus and his crows in a 10-foot Emanation originating from the crow",
                    damage=(CombatDamage("2d4", DamageType.FIRE),),
                    failure_effect="and the creature has the Blinded condition until the end of its next turn.",
                    half_on_success=True,
                    failure_conditions=(
                        CombatCondition(
                            Condition.BLINDED, until=(TurnEdge.END, TurnOf.TARGET)
                        ),
                    ),
                    area=CombatArea(CombatAreaShape.EMANATION, 10),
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
    AccursedGroupOf3,
    CoalCrow,
    CommonCultist,
    CurseBodyBroken,
    CurseChannelerOfTheBlackTongues,
    CurseCracked,
    CurseMindBroken,
    GoblinKingCR1,
    GreypawCR1,
    HaratCR1,
    HumanPaladinOfDevotion,
    Marda,
    OrcAssassin,
    PresentMimic,
)
