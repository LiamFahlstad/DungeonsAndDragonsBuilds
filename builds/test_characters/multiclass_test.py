import core.definitions as Definitions
from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import FighterLevel1
from character_content.classes.base_classes.wizard_base import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
    WizardLevel4,
)
from character_content.classes.subclasses_2024.fighter_battle_master import (
    FighterBattleMasterCustomStarterClassArgs,
)
from character_content.classes.subclasses_2024.wizard_bladesinger import (
    WizardBladesingerLevel3,
    WizardBladesingerMulticlassBuilder,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import elf
from model.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterBattleMasterCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.HISTORY,
            ],
        ),
        base_class_level=1,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=15,
            wisdom=10,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.STEALTH,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.Longsword(
                player_has_mastery=True,
                ability=Ability.INTELLIGENCE,
            ),
            weapons.Shortsword(
                player_has_mastery=True,
                ability=Ability.INTELLIGENCE,
            ),
            weapons.Scimitar(
                player_has_mastery=True,
                ability=Ability.INTELLIGENCE,
            ),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Scimitar(),
                    weapon_mastery_3=weapons.Shortsword(),
                    fighting_style=fighting_styles.TwoWeaponFighting(),
                ),
            },
            subclass_features_by_level={},
        ),
    )


def get_multiclass_builder():
    return WizardBladesingerMulticlassBuilder(
        wizard_level=3,
        wizard_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.MinorIllusion,
                    cantrip_2=Spells.MageHand,
                    cantrip_3=Spells.Prestidigitation,
                    spell_1=Spells.MageArmor,
                    spell_2=Spells.Shield,
                    spell_3=Spells.MagicMissile,
                    spell_4=Spells.Sleep,
                ),
                2: WizardLevel2(
                    skill_expertise=Skill.ARCANA,
                    spell=Spells.TashasHideousLaughter,
                ),
                3: WizardLevel3(
                    spell=Spells.MirrorImage,
                ),
                4: WizardLevel4(
                    general_feat=general_feats.DualWielder(
                        character_level=4, ability=Ability.DEXTERITY
                    ),
                    cantrip=Spells.TollTheDead,
                    spell=Spells.RopeTrick,
                ),
            },
            subclass_features_by_level={
                3: WizardBladesingerLevel3(),
            },
        ),
    )


class MulticlassTestCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Multiclass Test",
            starter_class_builder=get_starter_class_builder(),
            multiclass_builders=[get_multiclass_builder()],
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.WOOD_ELF,
                skill_proficiency=Definitions.Skill.PERCEPTION,
            ),
        )
