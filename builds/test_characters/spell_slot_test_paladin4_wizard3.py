from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
    PaladinLevel4,
)
from character_content.classes.base_classes.wizard_base import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
)
from character_content.classes.subclasses_2024.paladin_glory import (
    PaladinGloryCustomStarterClassArgs,
    PaladinGloryLevel3,
)
from character_content.classes.subclasses_2024.wizard_bladesinger import (
    WizardBladesingerLevel3,
    WizardBladesingerMulticlassBuilder,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


# Paladin 4 / Wizard 3 multiclass (the PHB example scenario).
# Expected spell slots: {1: 4, 2: 3, 3: 2}
#   effective caster level = floor(4/2) + 3 = 2 + 3 = 5 → full caster level 5
def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinGloryCustomStarterClassArgs(
            skills=[
                Skill.INTIMIDATION,
                Skill.RELIGION,
            ],
        ),
        base_class_level=4,
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=10,
            constitution=14,
            intelligence=15,
            wisdom=8,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [(Ability.INTELLIGENCE, 2), (Ability.CHARISMA, 1)]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [Skill.ARCANA, Skill.HISTORY]
        ),
        # No armor so Wizard Bladesinger subclass check passes.
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[weapons.Longsword()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Javelin(),
                    spell_1=Spells.DetectPoisonAndDisease,
                    spell_2=Spells.DivineFavor,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Defense(),
                    spell=Spells.ShieldOfFaith,
                ),
                3: PaladinLevel3(
                    spell=Spells.Bless,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    spell=Spells.CureWounds,
                ),
            },
            subclass_features_by_level={
                3: PaladinGloryLevel3(),
            },
        ),
    )


def get_multiclass_builder():
    return WizardBladesingerMulticlassBuilder(
        wizard_level=3,
        wizard_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.MageHand,
                    cantrip_2=Spells.Prestidigitation,
                    cantrip_3=Spells.TrueStrike,
                    spell_1=Spells.MageArmor,
                    spell_2=Spells.Shield,
                    spell_3=Spells.MagicMissile,
                    spell_4=Spells.Alarm,
                ),
                2: WizardLevel2(
                    skill_expertise=Skill.ARCANA,
                    spell=Spells.BurningHands,
                ),
                3: WizardLevel3(
                    spell=Spells.MirrorImage,
                ),
            },
            subclass_features_by_level={
                3: WizardBladesingerLevel3(),
            },
        ),
    )


class SpellSlotTestPaladin4Wizard3CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Spell Slot Test Paladin 4 Wizard 3",
            starter_class_builder=get_starter_class_builder(),
            multiclass_builders=[get_multiclass_builder()],
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[Skill.INVESTIGATION, Skill.NATURE, Skill.SURVIVAL]
                ),
            ),
        )
