from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ArtificerBase import (
    ArtificerLevel1,
    ArtificerLevel2,
    ArtificerLevel3,
)
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.SubClasses2024.ArtificerReanimator import (
    ArtificerReanimatorCustomStarterClassArgs,
    ArtificerReanimatorLevel3,
)
from CharacterContent.Features.CharacterFeats import Backgrounds, OriginFeats
from CharacterContent.Items import Armor, Items, Weapons
from CharacterContent.Species import Halfling
from CharacterContent.ToolProficiencies.Proficiencies import (
    AlchemistsSupplies,
    CalligraphersSupplies,
    TinkersTools,
)
from core.definitions import Ability, Skill
from model.ability_scores import PointBuyAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ArtificerReanimatorCustomStarterClassArgs(
            skills=[
                Skill.INVESTIGATION,
                Skill.NATURE,
            ],
        ),
        base_class_level=3,
        # Point buy: scores 8-15, total cost must equal 27.
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=15,
            intelligence=14,
            wisdom=12,
            charisma=8,
        ),
        # Sage: +2 Intelligence, +1 Constitution.
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        # Sage skills.
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        # Sage origin feat.
        origin_feat=OriginFeats.MagicInitiateWizard(
            cantrip_1=Spells.TrueStrike,
            cantrip_2=Spells.MinorIllusion,
            spell=Spells.Shield,
            spell_casting_ability=Ability.INTELLIGENCE,
        ),
        armor=[
            Armor.ScaleMailArmor(),
            Armor.ShieldArmor(),
        ],
        weapons=[
            Weapons.LightCrossbow(),
            Weapons.Dagger(),
        ],
        # One-shot party role: light-bearer and tinkerer. Only gear that can
        # matter on the adventure; climbing gear is left to Hanna, healing and
        # maps to Maggie. Her slots are full (10 of 10 with the Backpack), so
        # Maggie carries the lantern's oil and the crowbar.
        items=[
            (Items.Backpack(), 1),
            (Items.Quiver(), 1),  # ammunition isn't tracked in this campaign
            (Items.TinkersTools(), 1),
            (Items.HoodedLantern(), 1),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ArtificerLevel1(
                    cantrip_1=Spells.Message,
                    cantrip_2=Spells.Guidance,
                    spell_1=Spells.Grease,
                    spell_2=Spells.FaerieFire,
                ),
                2: ArtificerLevel2(
                    spell=Spells.DisguiseSelf,
                ),
                3: ArtificerLevel3(
                    spell=Spells.FeatherFall,
                ),
            },
            subclass_features_by_level={
                3: ArtificerReanimatorLevel3(),
            },
        ),
        tool_proficiencies=[
            TinkersTools(),
            AlchemistsSupplies(),
            CalligraphersSupplies(),
        ],
    )


class Y2024ArtificerReanimatorDessieCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Dessie",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Halfling.HalflingSpeciesBuilder(),
        )
        # Kingdom Saving Agency mission issue (the agency that recruited the
        # party): Dessie is the party's investigator. A magnifying glass for
        # clues and evidence, alchemist's fire as her emergency answer to a
        # crowd closing in on her companion.
        self.add_adventuring_gear(
            "Kingdom Saving Agency",
            items=[
                (Items.MagnifyingGlass(), 1),
                (Items.AlchemistsFire(), 1),
            ],
            gold=10,  # travel expenses
        )
