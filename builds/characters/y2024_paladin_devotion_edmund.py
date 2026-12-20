"""
Build for Edmund's Paladin (level 4, Oath of Devotion), based on the
2026-08-16 planning chat with the player.

The background's ability bonus is only pinned down as "+1 Strength" in that
chat; the other +2 of the required +3 total is assumed here as +1 Dexterity
/ +1 Wisdom (the Sailor background's ability triad, which also matches the
Navigator's Tools proficiency and the Perception skill pick). Confirm with
Edmund's player and adjust if that's not what they meant.
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
    PaladinLevel4,
)
from character_content.classes.subclasses_2024.paladin_devotion import (
    PaladinDevotionCustomStarterClassArgs,
    PaladinDevotionLevel3,
)
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, items, weapons
from character_content.species import tiefling
from character_content.tool_proficiencies.proficiencies import NavigatorsTools
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinDevotionCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=4,
        abilities=PointBuyAbilityScores(
            strength=15,
            dexterity=12,
            constitution=13,
            intelligence=8,
            wisdom=10,
            charisma=14,
        ),
        # See module docstring: only the +1 Strength is confirmed from chat.
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        # No default equipment, so armor/weapons are spelled out explicitly.
        armor=[armor.ChainMailArmor(), armor.ShieldArmor()],
        weapons=[weapons.Longsword(), weapons.Dagger()],
        items=[
            (items.HolySymbol(), 1),
            (items.Bedroll(), 1),
            (items.Tinderbox(), 1),
            (items.NavigatorsTools(), 1),
            (items.InkPen(), 1),
            (items.Paper(), 1),
            (items.Map(), 1),
            (items.Rations(), 3),
        ],
        tool_proficiencies=[NavigatorsTools()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    # Sap and Vex weapon masteries, both on weapons he
                    # actually carries: Longsword (Sap) and Handaxe (Vex,
                    # after the armory upgrade replaced his Dagger).
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Handaxe(),
                    spell_1=Spells.CureWounds,
                    spell_2=Spells.DivineFavor,
                ),
                2: PaladinLevel2(
                    # TODO: choose your Fighting Style (not mentioned in chat).
                    fighting_style=fighting_styles.Defense(),
                    spell=Spells.Ceremony,
                ),
                3: PaladinLevel3(
                    spell=Spells.Bless,
                ),
                4: PaladinLevel4(
                    # Placeholder ASI pick - confirm with the player (could be a feat instead).
                    general_feat=general_feats.Sentinel(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    ),
                    spell=Spells.Command,
                ),
            },
            subclass_features_by_level={
                3: PaladinDevotionLevel3(),
            },
        ),
    )


class Y2024PaladinDevotionEdmundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            # Not spoken in-fiction yet (a written/drawn nickname), but this
            # is the name used for the sheet and party-facing purposes.
            name="Edmund",
            starter_class_builder=get_starter_class_builder(),
            # Chthonic Tiefling: resistance to necrotic damage, the
            # Thaumaturgy cantrip (from Otherworldly Presence), plus the
            # Chill Touch cantrip and False Life spell from Fiendish Legacy.
            species_builder=tiefling.TieflingSpeciesBuilder(
                fiendish_lineage=tiefling.FiendishLineage.CHTHONIC,
            ),
        )
        # Stonehill Armory upgrade (gifted, not purchased): Chain Mail
        # traded up to Splint (his 17 Strength clears the 15 requirement)
        # for AC 17 instead of 16. Longsword+Shield stays - already the
        # best one-handed option - but the Dagger became a Handaxe for a
        # harder-hitting thrown backup. Also given a Greatsword so he can
        # drop the shield and go two-handed when the extra AC isn't worth
        # it, and a Longbow for a ranged option - full Martial proficiency
        # means it costs him nothing over a Light Crossbow, and it matches
        # its d8 die with double the range.
        self.drop_item(armor.ChainMailArmor)
        self.drop_item(weapons.Dagger)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[armor.SplintArmor()],
            weapons=[weapons.Handaxe(), weapons.Greatsword(), weapons.Longbow()],
        )
        # Adventure to Ashelm: A Hushed Bell, a bell-shaped mace forged by
        # the Yellow Capes to silence those who speak the Curse.
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            weapons=[weapons.AHushedBell()],
        )
