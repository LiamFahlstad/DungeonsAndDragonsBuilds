from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.rogue_base import (
    RogueLevel1,
    RogueLevel2,
    RogueLevel3,
    RogueLevel4,
)
from character_content.classes.subclasses_2024.rogue_arcane_trickster import (
    RogueArcaneTricksterCustomStarterClassArgs,
    RogueArcaneTricksterLevel3,
    RogueArcaneTricksterLevel4,
)
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import armor, items, weapons
from character_content.items.weapons.martial_melee import Scimitar, Shortsword
from character_content.items.weapons.ranged import HandCrossbow
from character_content.items.weapons.simple_melee import Dagger
from character_content.species import dwarf
from character_content.tool_proficiencies.proficiencies import ThievesTools
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RogueArcaneTricksterCustomStarterClassArgs(
            skills=[
                Skill.INTIMIDATION,
                Skill.INVESTIGATION,
                Skill.SLEIGHT_OF_HAND,
                Skill.STEALTH,
            ],
        ),
        base_class_level=4,
        # Point buy: scores 8-15, total cost must equal 27.
        abilities=PointBuyAbilityScores(
            strength=11,
            dexterity=15,
            constitution=12,
            intelligence=15,
            wisdom=10,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.INTELLIGENCE, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Skilled(
            skills=[Skill.INSIGHT, Skill.NATURE, Skill.MEDICINE]
        ),
        armor=[
            armor.LeatherArmor(),
        ],
        weapons=[
            Dagger(),
            Shortsword(),
        ],
        items=[
            (items.Backpack(), 1),
            (items.Map(), 1),
            (items.Rations(), 1),
            (items.Gold(), 38),
            (items.Silver(), 5),
        ],
        tool_proficiencies=[ThievesTools()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RogueLevel1(
                    skill_expertise_1=Skill.INVESTIGATION,
                    skill_expertise_2=Skill.SLEIGHT_OF_HAND,
                    # Nick (Scimitar, after the armory upgrade replaced the
                    # Dagger) and Vex (Shortsword) - both weapons he
                    # actually carries.
                    weapon_mastery_1=Scimitar(),
                    weapon_mastery_2=Shortsword(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
                4: RogueLevel4(
                    # Placeholder ASI pick - confirm with the player (could be a feat instead).
                    general_feat=general_feats.FeyTouched(
                        character_level=4,
                        ability=Ability.INTELLIGENCE,
                        spell=Spells.DetectMagic,
                    ),
                ),
            },
            subclass_features_by_level={
                3: RogueArcaneTricksterLevel3(
                    cantrip_2=Spells.MinorIllusion,
                    cantrip_3=Spells.BoomingBlade,
                    spell_1=Spells.Sleep,
                    spell_2=Spells.SilentImage,
                    spell_3=Spells.FogCloud,
                ),
                4: RogueArcaneTricksterLevel4(
                    spell=Spells.DisguiseSelf,
                ),
            },
        ),
    )


class Y2024RogueArcaneTricksterThumSchtockCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Thum Schtock",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
        )
        # Stonehill Armory upgrade (gifted, not purchased): Leather traded
        # up to Studded Leather (still light, still proficient, AC 12 base
        # instead of 11). The Dagger became a Scimitar - same Nick mastery,
        # bigger die (d6 instead of d4) - while the Shortsword stays,
        # already tied for the best light/finesse martial weapon he's
        # proficient with. Also given a Hand Crossbow for a ranged Sneak
        # Attack option - it's light (matches his Martial proficiency and
        # keeps a hand free, unlike the two-handed Light Crossbow/Longbow)
        # and it's a real weapon type either way, since Sneak Attack works
        # off any ranged weapon regardless of finesse.
        self.drop_item(armor.LeatherArmor)
        self.drop_item(Dagger)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[armor.StuddedLeatherArmor()],
            weapons=[Scimitar(), HandCrossbow(), HandCrossbow()],
        )
        # Adventure to Ashelm: Halfling's Trick, a shortsword that can be
        # hidden within a sleeve for silent attacks.
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            weapons=[weapons.HalflingssTrick()],
        )
