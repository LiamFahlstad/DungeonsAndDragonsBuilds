"""Anton's Plös Smörficka. Choices marked TODO are not Anton's own: confirm them."""

from building.character_builder import CharacterBuilder
from content import backgrounds
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.sorcerer.metamagic_options import QuickenedSpell, SubtleSpell
from content.classes.sorcerer.sorcerer import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
    SorcererLevel4,
    SorcererLevel5,
)
from content.classes.sorcerer.subclasses.sorcerer_wild_magic import (
    SorcererWildMagicCustomStarterClassArgs,
    SorcererWildMagicLevel3,
)
from content.feats import general_feats, origin_feats
from content.items import gear, packs, weapons
from content.species import halfling
from content.spells import spell_classes as Spells
from content.tool_proficiencies import CooksUtensils
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin
from rules.abilities import Ability, Skill


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=SorcererWildMagicCustomStarterClassArgs(
            # TODO: confirm.
            skills=[
                Skill.ARCANA,
                Skill.DECEPTION,
            ],
        ),
        base_class_level=5,
        # TODO: confirm (27 points).
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=15,
            intelligence=8,
            wisdom=10,
            charisma=15,
        ),
        # TODO: confirm. Merchant, with Cook's Utensils for Navigator's Tools.
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.MEDICINE,
                Skill.PERSUASION,
            ]
        ),
        origin_feat=origin_feats.Lucky(),
        tool_proficiencies=[CooksUtensils()],
        # The class's default gear, listed out so the staff can be the spoon.
        add_default_equipment=False,
        weapons=[
            weapons.Quarterstaff(
                weapon_improvements=[
                    Reskin(
                        "Rune-Carved Wooden Spoon",
                        "A staff-sized wooden spoon. Serves as an Arcane Focus.",
                    )
                ]
            ),
            weapons.Dagger(),
        ],
        items=[
            *packs.DungeoneersPack().get_items(),
            (gear.CooksUtensils(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: SorcererLevel1(
                    cantrip_1=Spells.Prestidigitation,
                    cantrip_2=Spells.MindSliver,
                    cantrip_3=Spells.ShockingGrasp,
                    cantrip_4=Spells.SorcerousBurst,
                    spell_1=Spells.Shield,
                    spell_2=Spells.MageArmor,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.ChaosBolt,
                    spell_2=Spells.Sleep,  # becomes Slow at level 5
                    metamagic_1=QuickenedSpell(),
                    metamagic_2=SubtleSpell(),
                ),
                3: SorcererLevel3(
                    spell_1=Spells.Suggestion,
                    spell_2=Spells.MirrorImage,
                ),
                4: SorcererLevel4(
                    general_feat=general_feats.FeyTouched(
                        character_level=4,
                        ability=Ability.CHARISMA,
                        spell=Spells.SilveryBarbs,
                    ),
                    cantrip=Spells.Light,  # TODO: Anton only picked four.
                    spell=Spells.TashasMindWhip,
                ),
                5: SorcererLevel5(
                    spell_1=Spells.Fireball,
                    spell_2=Spells.Counterspell,
                ),
            },
            subclass_features_by_level={
                3: SorcererWildMagicLevel3(),
            },
        ),
        replace_spells={
            Spells.Sleep: Spells.Slow,
        },
    )


class Y2024SorcererWildMagicPlosSmorfickaCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Plös Smörficka",
            starter_class_builder=get_starter_class_builder(),
            species_builder=halfling.HalflingSpeciesBuilder(),
        )
