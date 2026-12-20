from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.artificer_base import (
    ArtificerLevel1,
    ArtificerLevel2,
    ArtificerLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import (
    FighterLevel1,
    FighterMulticlassBuilder,
)
from character_content.classes.subclasses_2024.artificer_cartographer import (
    ArtificerCartographerCustomStarterClassArgs,
    ArtificerCartographerLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, items, weapons
from character_content.species import dwarf
from character_content.tool_proficiencies.proficiencies import (
    CalligraphersSupplies,
    CartographersTools,
    MasonsTools,
    NavigatorsTools,
    ThievesTools,
    TinkersTools,
)
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ArtificerCartographerCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.HISTORY,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=PointBuyAbilityScores(
            strength=14,
            dexterity=12,
            constitution=13,
            intelligence=14,
            wisdom=12,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INVESTIGATION,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Skilled(
            skills=[
                Skill.ATHLETICS,
                Skill.PERSUASION,
                Skill.SURVIVAL,
            ]
        ),
        armor=[
            armor.StuddedLeatherArmor(),
            armor.ShieldArmor(),
        ],
        # Dagger and Spear are both Simple weapons, so Artificers
        # (weapon_proficiencies=[SIMPLE] in ArtificerBase) are proficient
        # with both - worked out automatically, no override needed. The
        # Spear is swapped for a Light Hammer at Stonehill - see __init__.
        weapons=[
            weapons.Dagger(),
            weapons.Spear(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ArtificerLevel1(
                    cantrip_1=Spells.MageHand,
                    cantrip_2=Spells.TrueStrike,
                    spell_1=Spells.FeatherFall,
                    spell_2=Spells.Grease,
                ),
                2: ArtificerLevel2(
                    spell=Spells.CureWounds,
                ),
                3: ArtificerLevel3(
                    spell=Spells.Longstrider,
                ),
            },
            subclass_features_by_level={
                3: ArtificerCartographerLevel3(),
            },
        ),
        tool_proficiencies=[
            ThievesTools(),
            TinkersTools(),
            CalligraphersSupplies(),
            CartographersTools(),
            MasonsTools(),
            NavigatorsTools(),
        ],
    )


def get_fighter_multiclass_builder():
    # Character level 4 is a Fighter 1 dip (Artificer 3 / Fighter 1). As a
    # multiclass Fighter he gains Light/Medium armor, Shields and Martial
    # weapons (which covers Sulvesburg's Folly), but no saving throws.
    return FighterMulticlassBuilder(
        fighter_level=1,
        # No Fighter subclass until Fighter 3.
        subclass="",
        fighter_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    # Placeholder picks - confirm with the player.
                    weapon_mastery_1=weapons.SulvesburgsFolly(),
                    weapon_mastery_2=weapons.LightHammer(),
                    weapon_mastery_3=weapons.Dagger(),
                    fighting_style=fighting_styles.Defense(),
                ),
            },
            subclass_features_by_level={},
        ),
    )


class Y2024ArtificerCartographerObmarStalskaggCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Obmar Stålskägg",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
            multiclass_builders=[
                get_fighter_multiclass_builder(),
            ],
        )
        # Stonehill Armory upgrade (gifted, not purchased): traded the
        # Studded Leather for a Breastplate (still medium, still
        # proficient) and swapped the Spear for a Light Hammer as a
        # harder-hitting thrown/melee backup. The Dagger is untouched.
        self.drop_item(armor.StuddedLeatherArmor)
        self.drop_item(weapons.Spear)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[armor.BreastplateArmor()],
            weapons=[weapons.LightHammer()],
        )
        # Adventure to Ashelm: Sulvesburg's Folly, a one-of-a-kind
        # Dual/Two-Handed Hammer & Segway weapon recovered from Clan
        # Sulvesburg's mining works.
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            weapons=[weapons.SulvesburgsFolly()],
        )
        # Wrath of Durmor: The Burning Cape (once per Long Rest, a Bonus
        # Action shower of embers that reveals hidden things or ends a
        # condition).
        self.add_adventuring_gear(
            "Wrath of Durmor",
            items=[(items.TheBurningCape(), 1)],
        )
