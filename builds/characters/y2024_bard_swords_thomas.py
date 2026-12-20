"""Build for Thomas, a level 3 College of Swords Bard (Human, Entertainer).

Adapted from a 2014 Variant Human build to the 2024 engine:
- Variant Human -> Human. War Caster is a level 4+ General feat in 2024, so
  Human's bonus origin feat is Lucky instead (advantage on a failed
  concentration save is the closest stand-in).
- Two shortswords -> two scimitars. The 2024 Bard only has Simple weapon
  proficiency and Swords grants the scimitar; damage is identical (1d6, Light,
  Finesse), and either scimitar doubles as a spellcasting focus.
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2014.bard_swords import (
    BardSwordsCustomStarterClassArgs,
    BardSwordsLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons
from character_content.species import human
from character_content.tool_proficiencies.proficiencies import Lute
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells

# Tactics:
# - Opening turn: Faerie Fire on a group, or Heat Metal on an armored foe.
# - Melee turns: attack with one scimitar, then Bonus Action off-hand attack.
# - Spend Bardic Inspiration on Defensive Flourish when expecting attacks.
# - Dissonant Whispers or Tasha's Hideous Laughter when disabling beats damage.
# - Keep the Bonus Action free for Healing Word when an ally drops.


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardSwordsCustomStarterClassArgs(
            skills=[
                Skill.PERSUASION,
                Skill.DECEPTION,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        # Final: STR 8 / DEX 16 / CON 14 / INT 8 / WIS 12 / CHA 14
        # after the Entertainer bonuses (+2 CHA, +1 DEX).
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=14,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        # Entertainer: Acrobatics + Performance.
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.PERFORMANCE,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Musician(),
        armor=[armor.ScaleMailArmor()],
        weapons=[
            weapons.Scimitar(player_has_mastery=False),
            weapons.Scimitar(player_has_mastery=False),
        ],
        tool_proficiencies=[Lute()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.ViciousMockery,
                    cantrip_2=Spells.MinorIllusion,
                    spell_1=Spells.DissonantWhispers,
                    spell_2=Spells.HealingWord,
                    spell_3=Spells.FaerieFire,
                    spell_4=Spells.TashasHideousLaughter,
                ),
                2: BardLevel2(
                    # Only 1st-level slots at Bard 2: Sleep is a placeholder
                    # swapped for Heat Metal at level 3 (replace_spells).
                    spell=Spells.Sleep,
                    skill_expertise_1=Skill.PERSUASION,
                    skill_expertise_2=Skill.PERCEPTION,
                ),
                3: BardLevel3(
                    spell=Spells.Shatter,
                ),
            },
            subclass_features_by_level={
                3: BardSwordsLevel3(
                    fighting_style=fighting_styles.TwoWeaponFighting(),
                ),
            },
        ),
        replace_spells={
            Spells.Sleep: Spells.HeatMetal,
        },
    )


class Y2024BardSwordsThomasCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Thomas",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Lucky(),
            ),
        )
