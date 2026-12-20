"""Example build: Fighter Champion outfitted with one of every WeaponImprovement demo
weapon (see character_content/items/weapons), a plain weapon with its ability
overridden via SetWeaponAbility, and a couple of magic weapons that modify the
wielder rather than the weapon (via `improvements=`), so all of it is visible
together on one character sheet."""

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
from character_content.species import dwarf
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterChampionCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.ANIMAL_HANDLING,
            ],
        ),
        base_class_level=4,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=14,
            constitution=13,
            intelligence=8,
            wisdom=12,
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
                Skill.INTIMIDATION,
                Skill.ATHLETICS,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.SavageAttacker(),
        armor=[
            armor.LeatherArmor(),
        ],
        weapons=[
            # -- WeaponImprovement showcase: one of each improvement --
            weapons.UnerringBlade(),  # SetAttackRollBonus
            weapons.MarksmansLongbow(),  # AddAttackRollBonus
            weapons.Skullcrusher(),  # SetDamageRollBonus
            weapons.VenomfangDagger(),  # AddDamageRollBonus
            weapons.Colossustrike(),  # SetDamageDie
            weapons.FrostbrandBlade(),  # SetDamageType
            weapons.LungingLongsword(),  # AddWeaponProperty
            weapons.LoremastersRapier(),  # AddWeaponDescription
            weapons.StormcallerMace(),  # AddExtraDamage
            # -- SetWeaponAbility showcase: a plain Shortbow using Wisdom instead
            # of Dexterity, e.g. a "guided by instinct" reskin --
            weapons.Shortbow(ability=Ability.WISDOM),
            # -- Character-affecting improvement showcase: magic weapons that
            # modify the wielder (via `improvements=`), not the weapon itself --
            weapons.SkirmishersShortsword(),  # SkillBonus
            weapons.VanguardsSpear(),  # InitiativeRollCondition
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.UnerringBlade(),
                    weapon_mastery_2=weapons.MarksmansLongbow(),
                    weapon_mastery_3=weapons.VenomfangDagger(),
                    fighting_style=fighting_styles.Archery(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Skullcrusher(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.STRENGTH, 2)]
                    ),
                ),
                5: FighterLevel5(),
            },
            subclass_features_by_level={
                3: FighterChampionLevel3(),
            },
        ),
    )


class Y2024FighterChampionVanceBladewrightCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vance Bladewright",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
        )
