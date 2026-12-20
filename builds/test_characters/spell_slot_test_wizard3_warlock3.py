from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.warlock_base import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
)
from character_content.classes.base_classes.wizard_base import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
)
from character_content.classes.subclasses_2024.warlock_archfey import (
    WarlockArchfeyLevel3,
    WarlockArchfeyMulticlassBuilder,
)
from character_content.classes.subclasses_2024.wizard_bladesinger import (
    WizardBladesingerCustomStarterClassArgs,
    WizardBladesingerLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import weapons
from character_content.invocations.definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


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
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CHARISMA, 1),
            ]  # CHA 13: Warlock multiclass prerequisite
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
        warlock_level_features=class_builder.BaseClassLevelFeatures(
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
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[Skill.INVESTIGATION, Skill.NATURE, Skill.SURVIVAL]
                ),
            ),
        )
