from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.artificer_base import (
    ArtificerLevel1,
    ArtificerLevel2,
    ArtificerLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2024.artificer_reanimator import (
    ArtificerReanimatorCustomStarterClassArgs,
    ArtificerReanimatorLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import armor, items, weapons
from character_content.species import halfling
from character_content.tool_proficiencies.proficiencies import (
    AlchemistsSupplies,
    CalligraphersSupplies,
    TinkersTools,
)
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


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
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        # Sage skills.
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        # Sage origin feat.
        origin_feat=origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.TrueStrike,
            cantrip_2=Spells.MinorIllusion,
            spell=Spells.Shield,
            spell_casting_ability=Ability.INTELLIGENCE,
        ),
        armor=[
            armor.ScaleMailArmor(),
            armor.ShieldArmor(),
        ],
        weapons=[
            weapons.LightCrossbow(),
            weapons.Dagger(),
        ],
        # One-shot party role: light-bearer and tinkerer. Only gear that can
        # matter on the adventure; climbing gear is left to Hanna, healing and
        # maps to Maggie. Her slots are full (10 of 10 with the Backpack), so
        # Maggie carries the lantern's oil and the crowbar.
        items=[
            (items.Backpack(), 1),
            (items.Quiver(), 1),  # ammunition isn't tracked in this campaign
            (items.TinkersTools(), 1),
            (items.HoodedLantern(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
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
            species_builder=halfling.HalflingSpeciesBuilder(),
        )
        # Kingdom Saving Agency mission issue (the agency that recruited the
        # party): Dessie is the party's investigator. A magnifying glass for
        # clues and evidence, alchemist's fire as her emergency answer to a
        # crowd closing in on her companion.
        self.add_adventuring_gear(
            "Kingdom Saving Agency",
            items=[
                (items.MagnifyingGlass(), 1),
                (items.AlchemistsFire(), 1),
            ],
            gold=10,  # travel expenses
        )
