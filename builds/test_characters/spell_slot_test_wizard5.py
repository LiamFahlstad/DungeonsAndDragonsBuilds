from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.wizard_base import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
    WizardLevel4,
    WizardLevel5,
)
from character_content.classes.subclasses_2024.wizard_bladesinger import (
    WizardBladesingerCustomStarterClassArgs,
    WizardBladesingerLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


# Wizard 5 (full caster).
# Expected spell slots: {1: 4, 2: 3, 3: 2}
def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardBladesingerCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.HISTORY,
            ],
        ),
        base_class_level=5,
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=15,
            wisdom=10,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [(Ability.INTELLIGENCE, 2), (Ability.DEXTERITY, 1)]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [Skill.ACROBATICS, Skill.STEALTH]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[weapons.Longsword(ability=Ability.INTELLIGENCE)],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.TrueStrike,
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
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.INTELLIGENCE, 2)]
                    ),
                    cantrip=Spells.TollTheDead,
                    spell=Spells.RopeTrick,
                ),
                5: WizardLevel5(
                    spell_1=Spells.Fireball,
                    spell_2=Spells.Counterspell,
                ),
            },
            subclass_features_by_level={
                3: WizardBladesingerLevel3(),
            },
        ),
    )


class SpellSlotTestWizard5CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Spell Slot Test Wizard 5",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[Skill.INVESTIGATION, Skill.NATURE, Skill.SURVIVAL]
                ),
            ),
        )
