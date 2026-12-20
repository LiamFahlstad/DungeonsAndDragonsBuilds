"""Build for Thomas, a level 3 College of Glamour Bard (Human, Entertainer)."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2024.bard_glamour import (
    BardGlamourCustomStarterClassArgs,
    BardGlamourLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import armor, items
from character_content.species import human
from character_content.tool_proficiencies.proficiencies import Lute
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardGlamourCustomStarterClassArgs(
            skills=[
                Skill.PERSUASION,
                Skill.DECEPTION,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        # Final: STR 8 / DEX 16 / CON 14 / INT 8 / WIS 10 / CHA 17
        # after the Entertainer bonuses (+2 CHA, +1 DEX).
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=10,
            charisma=15,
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
        armor=[armor.StuddedLeatherArmor()],
        weapons=[],
        items=[(items.Lute(), 1)],  # spellcasting focus
        tool_proficiencies=[Lute()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.ViciousMockery,
                    cantrip_2=Spells.MinorIllusion,
                    spell_1=Spells.DissonantWhispers,
                    spell_2=Spells.HealingWord,
                    spell_3=Spells.FaerieFire,
                    spell_4=Spells.Longstrider,
                ),
                2: BardLevel2(
                    # Only 1st-level slots at Bard 2: Sleep is a placeholder
                    # swapped for Shatter at level 3 (replace_spells).
                    spell=Spells.Sleep,
                    skill_expertise_1=Skill.PERSUASION,
                    skill_expertise_2=Skill.PERCEPTION,
                ),
                3: BardLevel3(
                    spell=Spells.Suggestion,
                ),
            },
            subclass_features_by_level={
                3: BardGlamourLevel3(),
            },
        ),
        replace_spells={
            Spells.Sleep: Spells.Shatter,
        },
    )


class Y2024BardGlamourThomasCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Thomas",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Alert(),
            ),
        )
