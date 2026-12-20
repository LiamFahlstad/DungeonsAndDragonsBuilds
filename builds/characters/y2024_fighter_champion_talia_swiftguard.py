from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import (
    FighterLevel1,
    FighterLevel2,
    FighterLevel3,
    FighterLevel4,
    FighterLevel5,
)
from character_content.classes.subclasses_2024.fighter_champion import (
    FighterChampionCustomStarterClassArgs,
    FighterChampionLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons
from character_content.items import items
from character_content.species import dwarf
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterChampionCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
                Skill.ATHLETICS,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=12,
            constitution=13,
            intelligence=14,
            wisdom=8,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INVESTIGATION,
                Skill.ARCANA,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.Prestidigitation,
            cantrip_2=Spells.MinorIllusion,
            spell=Spells.DisguiseSelf,
            spell_casting_ability=Ability.INTELLIGENCE,
        ),
        armor=[
            armor.ArmorOfProtection(),
        ],
        weapons=[
            weapons.FlameTongueSword(),
            weapons.Longbow(),
        ],
        items=[(items.RingOfInvestigation(), 1)],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.FlameTongueSword(),
                    weapon_mastery_2=weapons.Scimitar(),
                    weapon_mastery_3=weapons.Longbow(),
                    fighting_style=fighting_styles.GreatWeaponFighting(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Handaxe(),
                    general_feat=general_feats.MountedCombatant(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    ),
                ),
                5: FighterLevel5(),
            },
            subclass_features_by_level={
                3: FighterChampionLevel3(),
            },
        ),
    )


class Y2024FighterChampionTaliaSwiftguardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Talia Swiftguard",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
        )
