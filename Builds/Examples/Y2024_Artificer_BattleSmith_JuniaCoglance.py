"""Example build: Artificer Battle Smith. Adapted from an optimized reference build to demonstrate this subclass."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ArtificerBase import (
    ArtificerLevel1,
    ArtificerLevel2,
    ArtificerLevel3,
)
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.SubClasses2024.ArtificerBattleSmith import (
    ArtificerBattleSmithCustomStarterClassArgs,
    ArtificerBattleSmithLevel3,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import Backgrounds, OriginFeats
from CharacterContent.Items import Armor, Weapons
from CharacterContent.Species import Dwarf
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import (
    SmithsTools,
    ThievesTools,
    TinkersTools,
)
from CharacterContent.Spells import SpellClasses as Spells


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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.STRENGTH, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INVESTIGATION,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=OriginFeats.Alert(),
        armor=[
            Armor.StuddedLeatherArmor(),
            Armor.ShieldArmor(),
        ],
        weapons=[
            Weapons.Longsword(ability=Ability.INTELLIGENCE),
            Weapons.Dagger(),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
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
            species_builder=Dwarf.DwarfSpeciesBuilder(),
        )
