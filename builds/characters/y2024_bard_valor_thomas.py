"""
Build for Thomas, a level 3 College of Valor Bard.

Based on Clover's build (Y2024_Bard_Valor_Clover) with the species changed
from Human to Khoravar (the 2024 Eberron half-elf). Ability scores,
background and Skilled origin feat are unchanged; spells and armor/weapons
(Breastplate + Shield, Shortsword + Scimitar, Heavy Crossbow) were picked
for Thomas.

Species changes vs. Clover:
- Human's Skillful (Stealth) becomes Khoravar's Skill Versatility (Stealth).
- Human's bonus origin feat (Magic Initiate: Wizard) is dropped, since
  Khoravar has no bonus feat. Fey Gift (Friends cantrip, Charisma) is gained.
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2024.bard_valor import (
    BardValorCustomStarterClassArgs,
    BardValorLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import armor, items, weapons
from character_content.species import khoravar
from character_content.tool_proficiencies.proficiencies import Lute
from rules.abilities import Ability, Skill
from rules.creatures import CreatureSize
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells

# Tactics:
# - Prioritize control and support spells over weapon attacks when they can swing the encounter.
# - Use Faerie Fire against groups to give the party advantage on attacks.
# - Use Dissonant Whispers to damage and force an enemy to flee, potentially triggering allies' opportunity attacks.
# - Use Tasha's Hideous Laughter or Suggestion to take a single dangerous enemy out of the fight.
# - Cast Invisibility to scout ahead or get himself or an ally out of trouble.
# - Use Healing Word to revive fallen allies without sacrificing your action.
# - When no important spell is needed, attack with your shortsword and True Strike.
# - Stay at medium range when possible


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardValorCustomStarterClassArgs(
            skills=[
                Skill.NATURE,
                Skill.PERFORMANCE,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=15,
        ),
        # Background ability bonus/skills/tool: see module docstring - not
        # mechanically specified in chat, kept/adapted from the prior version.
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 1),
                (Ability.DEXTERITY, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.ANIMAL_HANDLING,
            ]
        ),
        add_default_equipment=False,
        # Skilled: proficiency in 3 skills of choice.
        origin_feat=origin_feats.Skilled(
            skills=[
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
                Skill.ACROBATICS,
            ]
        ),
        # No Starting Equipment: all his gear is issued by the Kingdom Saving
        # Agency instead (see __init__), so none of it is paid for out of his
        # starting gold.
        armor=[],
        weapons=[],
        tool_proficiencies=[
            Lute(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.ViciousMockery,
                    cantrip_2=Spells.TrueStrike,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.DissonantWhispers,
                    spell_3=Spells.TashasHideousLaughter,
                    spell_4=Spells.FaerieFire,
                ),
                2: BardLevel2(
                    # Only 1st-level slots at Bard 2, so Sleep is prepared
                    # here and swapped for Invisibility at level 3 (replace_spells).
                    spell=Spells.Sleep,
                    skill_expertise_1=Skill.PERSUASION,
                    skill_expertise_2=Skill.PERFORMANCE,
                ),
                3: BardLevel3(
                    spell=Spells.Suggestion,
                ),
            },
            subclass_features_by_level={
                3: BardValorLevel3(),
            },
        ),
        replace_spells={
            Spells.Sleep: Spells.Invisibility,
        },
    )


class Y2024BardValorThomasCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Thomas",
            starter_class_builder=get_starter_class_builder(),
            species_builder=khoravar.KhoravarSpeciesBuilder(
                size=CreatureSize.MEDIUM,
                skill_versatility=Skill.STEALTH,
                spell_casting_ability=Ability.CHARISMA,
            ),
        )
        # Kingdom Saving Agency mission issue (the agency that recruited the
        # party): Thomas is the party's negotiator. Issued, not bought, so
        # none of it comes out of his starting gold.
        #
        # Breastplate: the best medium armor without Stealth disadvantage
        # (keeps Skill Versatility's Stealth worth having), and doesn't
        # duplicate Dessie's Scale Mail. AC 14 + Dex (max +2) + Shield = 18.
        # Two light finesse weapons off his +3 Dex: Shortsword (Vex) + Shield
        # when he needs AC, or drop the shield and dual-wield with the
        # Scimitar (Nick) for a bonus-action attack. Heavy Crossbow requested
        # by the player: Martial (covered by Valor), and his 16 Dex clears
        # the Heavy property's Dex 13 requirement.
        #
        # Only gear that can matter on the adventure; tools and light are
        # left to Dessie, healing and maps to Maggie, climbing gear to Hanna.
        # Perfume (advantage on Persuasion vs. Indifferent creatures) gets
        # him through doors the others can't. A backpack to carry it all (10
        # of 10 slots; the Heavy Crossbow takes two), and a bigger purse than
        # the others' travel money for bribes and buying information.
        self.add_adventuring_gear(
            "Kingdom Saving Agency",
            armor=[
                armor.BreastplateArmor(),
                armor.ShieldArmor(),
            ],
            weapons=[
                weapons.Shortsword(),
                weapons.Scimitar(),
                weapons.HeavyCrossbow(),
            ],
            items=[
                (items.Backpack(), 1),
                (items.Lute(), 1),  # spellcasting focus
                (items.Quiver(), 1),  # ammunition isn't tracked in this campaign
                (items.Perfume(), 1),
            ],
            gold=25,  # travel expenses + bribe purse
        )
