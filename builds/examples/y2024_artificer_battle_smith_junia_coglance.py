"""Example build: Artificer Battle Smith. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from content.classes.base_classes import class_builder
from content.classes.base_classes.artificer_base import (
    ArtificerLevel1,
    ArtificerLevel2,
    ArtificerLevel3,
)
from content.classes.base_classes.class_builder import StarterClassBuilder
from content.classes.subclasses_2024.artificer_battle_smith import (
    ArtificerBattleSmithCustomStarterClassArgs,
    ArtificerBattleSmithLevel3,
)
from rules.abilities import Ability, Skill
from content.features.character_feats import backgrounds, origin_feats
from content.items import armor, weapons
from content.species import dwarf
from engine.character.ability_scores import StandardArrayAbilityScores
from content.tool_proficiencies import SmithsTools, ThievesTools, TinkersTools
from content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ArtificerBattleSmithCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.HISTORY,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=14,
            dexterity=12,
            constitution=15,
            intelligence=13,
            wisdom=10,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.STRENGTH, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INVESTIGATION,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.StuddedLeatherArmor(),
            armor.ShieldArmor(),
        ],
        weapons=[
            weapons.Longsword(ability=Ability.INTELLIGENCE),
            weapons.Dagger(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ArtificerLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.Guidance,
                    spell_1=Spells.FaerieFire,
                    spell_2=Spells.CureWounds,
                ),
                2: ArtificerLevel2(
                    spell=Spells.Catapult,
                ),
                3: ArtificerLevel3(
                    spell=Spells.TashasCausticBrew,
                ),
            },
            subclass_features_by_level={
                3: ArtificerBattleSmithLevel3(),
            },
        ),
        tool_proficiencies=[SmithsTools(), ThievesTools(), TinkersTools()],
    )


class Y2024ArtificerBattleSmithJuniaCoglanceCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Junia Coglance",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
        )
