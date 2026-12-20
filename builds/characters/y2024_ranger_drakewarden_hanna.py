from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from character_content.classes.subclasses_2014.ranger_drakewarden import (
    RangerDrakewardenCustomStarterClassArgs,
    RangerDrakewardenLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, items, weapons
from character_content.species import human
from rules.abilities import Ability, Skill
from rules.damage import DamageType
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerDrakewardenCustomStarterClassArgs(
            skills=[
                Skill.NATURE,
                Skill.PERCEPTION,
                Skill.STEALTH,
            ],
        ),
        base_class_level=3,
        # Point buy: scores 8-15, total cost must equal 27.
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=14,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.WISDOM, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ATHLETICS,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.PortalJumper(damage_type=DamageType.PSYCHIC),
        armor=[
            armor.StuddedLeatherArmor(),
        ],
        weapons=[
            weapons.Longbow(),
            weapons.Shortsword(),
            weapons.Shortsword(),
        ],
        # One-shot party role: scout and climber. Only gear that can matter on
        # the adventure; tools are left to Dessie, healing and maps to Maggie.
        # Her slots are full (10 of 10 with the Backpack; the Heavy Longbow
        # takes two), so Maggie carries the tinderbox for Dessie's lantern.
        # No spellcasting focus: Longstrider's pinch of dirt is her only
        # material component.
        items=[
            (items.Backpack(), 1),
            (items.Arrows(), 1),  # one bundle of 20 arrows
            (items.Rope(), 1),
            (items.GrapplingHook(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.AbsorbElements,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.PERCEPTION,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.FogCloud,
                ),
                3: RangerLevel3(
                    spell=Spells.Longstrider,
                ),
            },
            subclass_features_by_level={
                3: RangerDrakewardenLevel3(
                    damage_type=DamageType.FIRE,
                    language="Draconic",
                ),
            },
        ),
        replace_spells={},
    )


class Y2024RangerDrakewardenHannaCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Hanna",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.INSIGHT,
                origin_feat=origin_feats.Alert(),
            ),
        )
        # Kingdom Saving Agency mission issue (the agency that recruited the
        # party): Hanna is the party's eyes. A spyglass for scouting ahead.
        self.add_adventuring_gear(
            "Kingdom Saving Agency",
            items=[
                (items.Spyglass(), 1),
            ],
            gold=10,  # travel expenses
        )
