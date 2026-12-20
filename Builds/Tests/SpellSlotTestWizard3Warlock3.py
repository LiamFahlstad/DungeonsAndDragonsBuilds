from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
)
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
)
from CharacterContent.Classes.SubClasses2024.WarlockArchfey import (
    WarlockArchfeyLevel3,
    WarlockArchfeyMulticlassBuilder,
)
from CharacterContent.Classes.SubClasses2024.WizardBladesinger import (
    WizardBladesingerCustomStarterClassArgs,
    WizardBladesingerLevel3,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import Backgrounds, OriginFeats
from CharacterContent.Items import Weapons
from CharacterContent.Invocations.Definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
)
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


# Wizard 3 / Warlock 3 multiclass — two separate spell pools.
# Expected spell slots:    {1: 4, 2: 2}   (Wizard 3 full caster → level 3)
# Expected pact magic:     {2: 2}          (Warlock 3 → level 3 warlock table)
#
# Cantrips and spells are chosen to avoid any name collisions between the two classes.
def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardBladesingerCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.HISTORY,
            ],
        ),
        base_class_level=3,
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=15,
            wisdom=10,
            charisma=12,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CHARISMA, 1),
            ]  # CHA 13: Warlock multiclass prerequisite
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [Skill.ACROBATICS, Skill.STEALTH]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Alert(),
        armor=[],
        weapons=[Weapons.Longsword(ability=Ability.INTELLIGENCE)],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    # Safe cantrips: not in WarlockLevel0Spells
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.ShockingGrasp,
                    cantrip_3=Spells.RayOfFrost,
                    # Safe spells: not in WarlockLevel1Spells, not added by Archfey subclass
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
                    spell=Spells.Blur,
                ),
            },
            subclass_features_by_level={
                3: WizardBladesingerLevel3(),
            },
        ),
    )


def get_multiclass_builder():
    return WarlockArchfeyMulticlassBuilder(
        warlock_level=3,
        warlock_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    # Safe cantrips: not used by Wizard above
                    cantrip_1=Spells.EldritchBlast,
                    cantrip_2=Spells.ChillTouch,
                    # Safe spells: not in WizardLevel1Spells
                    spell_1=Spells.Hex,
                    spell_2=Spells.ArmorOfAgathys,
                    eldritch_invocation=InvocationsLevel0.ELDRITCH_MIND,
                ),
                2: WarlockLevel2(
                    spell=Spells.TashasHideousLaughter,
                    eldritch_invocation_1=InvocationsLevel2.AGONIZING_BLAST,
                    eldritch_invocation_2=InvocationsLevel2.REPELLING_BLAST,
                ),
                3: WarlockLevel3(
                    # Safe: not in Wizard spells; MISTY_STEP is added by Archfey subclass
                    spell=Spells.SpiderClimb,
                ),
            },
            subclass_features_by_level={
                3: WarlockArchfeyLevel3(),
            },
        ),
    )


class SpellSlotTestWizard3Warlock3CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Spell Slot Test Wizard 3 Warlock 3",
            starter_class_builder=get_starter_class_builder(),
            multiclass_builders=[get_multiclass_builder()],
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=OriginFeats.Skilled(
                    skills=[Skill.INVESTIGATION, Skill.NATURE, Skill.SURVIVAL]
                ),
            ),
        )
