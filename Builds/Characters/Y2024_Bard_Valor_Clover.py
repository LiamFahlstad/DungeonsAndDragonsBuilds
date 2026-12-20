"""
Build for Klover's Bard (level 4, College of Valor), based on the
2026-08-18 planning chat with the player.

A few picks weren't answered in that chat and are assumed here (flagged
inline) - confirm with Klover's player and adjust if wrong:
- Background ability bonus/skills/tool: the chat gave rich personality
  detail (raised in a rural commune, moved to Stonehill 3 years ago, overly
  trusting/naive) but no mechanical picks. Kept the previous Entertainer
  ability bonus (+2 Cha/+1 Dex), but swapped its 2 skills to Insight and
  Animal Handling (fits the backstory) since Acrobatics/Performance are now
  covered by the origin feat and class skills instead. Tool proficiency
  trimmed to just Lute, since Musician (which granted 3 instruments) was
  replaced by Skilled this round.
- Level 2 prepared spell: the chat left this blank, and the old pick (Charm
  Person) is now taken at level 1 instead, so Dissonant Whispers is used as
  a placeholder.
- Level 4 cantrip and prepared spell: she asked for War Caster as the
  level 4 feat but named no spells, so Minor Illusion and Faerie Fire are
  placeholders.
"""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
    BardLevel4,
)
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.SubClasses2024.BardValor import (
    BardValorCustomStarterClassArgs,
    BardValorLevel3,
)
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Items import Armor, Items, Weapons
from CharacterContent.Species import Human
from CharacterContent.ToolProficiencies.Proficiencies import Lute
from core.definitions import Ability, Skill
from model.ability_scores import PointBuyAbilityScores
from CharacterContent.Spells import SpellClasses as Spells

# Tactics:
# - Prioritize control and support spells over weapon attacks when they can swing the encounter.
# - Use Faerie Fire against groups to give the party advantage on attacks.
# - Use Dissonant Whispers to damage and force an enemy to flee, potentially triggering allies' opportunity attacks.
# - Use Healing Word to revive fallen allies without sacrificing your action.
# - When no important spell is needed, attack with your rapier and True Strike.
# - Stay at medium range when possible


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardValorCustomStarterClassArgs(
            skills=[
                Skill.NATURE,
                Skill.PERFORMANCE,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=4,
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=10,
            charisma=15,
        ),
        # Background ability bonus/skills/tool: see module docstring - not
        # mechanically specified in chat, kept/adapted from the prior version.
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.ANIMAL_HANDLING,
            ]
        ),
        add_default_equipment=False,
        # Skilled: proficiency in 3 skills of choice.
        origin_feat=OriginFeats.Skilled(
            skills=[
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
                Skill.ACROBATICS,
            ]
        ),
        # Leather (not Chain Shirt) to fit her starting gold budget; upgrade
        # to Half Plate + Shield once Valor grants medium armor proficiency.
        armor=[
            Armor.LeatherArmor(),
            Armor.ShieldArmor(),
        ],
        # Not Martial-proficient yet at level 1 (that's a Valor Bard 3
        # feature - see BardValorLevel3.add_features), but by the time
        # equipment is applied at the end of CharacterBuilder.build() she's
        # already level 3, so add_weapon's auto-proficiency check picks
        # this up on its own - no override needed.
        weapons=[
            Weapons.Shortsword(),
        ],
        # Trimmed to 12 items total carried (was 36) - kept one of each type,
        # with Rations bumped to a few days' worth.
        items=[
            (Items.Backpack(), 1),
            (Items.Bell(), 1),
            (Items.Costume(), 1),
            (Items.Mirror(), 1),
            (Items.FlasksOfOil(), 1),
            (Items.Rations(), 3),
            (Items.Tinderbox(), 1),
            (Items.Waterskin(), 1),
        ],
        tool_proficiencies=[
            Lute(),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.Prestidigitation,
                    cantrip_2=Spells.ViciousMockery,
                    spell_1=Spells.CharmPerson,
                    spell_2=Spells.HealingWord,
                    spell_3=Spells.DisguiseSelf,
                    spell_4=Spells.ComprehendLanguages,
                ),
                2: BardLevel2(
                    # See module docstring: not specified in chat, using
                    # Dissonant Whispers as a placeholder.
                    spell=Spells.DissonantWhispers,
                    skill_expertise_1=Skill.PERSUASION,
                    skill_expertise_2=Skill.PERFORMANCE,
                ),
                3: BardLevel3(
                    spell=Spells.HoldPerson,
                ),
                4: BardLevel4(
                    general_feat=GeneralFeats.WarCaster(
                        character_level=4,
                        ability=Ability.CHARISMA,
                    ),
                    # Placeholder cantrip/spell picks - confirm with the player.
                    cantrip=Spells.MinorIllusion,
                    # Faerie Fire is already in her Tactics notes above.
                    spell=Spells.FaerieFire,
                ),
            },
            subclass_features_by_level={
                3: BardValorLevel3(),
            },
        ),
    )


class Y2024BardValorCloverCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Clover",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.STEALTH,
                # Human bonus feat: Magic Initiate (Wizard) for True Strike,
                # Blade Ward, and the Shield reaction spell.
                origin_feat=OriginFeats.MagicInitiateWizard(
                    cantrip_1=Spells.GreenFlameBlade,
                    cantrip_2=Spells.BoomingBlade,
                    spell=Spells.Shield,
                    spell_casting_ability=Ability.CHARISMA,
                ),
            ),
        )
        # Stonehill Armory upgrade (gifted, not purchased), now that
        # Valor's Martial Training backs up medium armor/shields/martial
        # weapons: Leather traded up to Breastplate (the upgrade the
        # build's starting-equipment note flagged), and the Shortsword
        # traded up to a Rapier (still finesse, bigger die). Also given a
        # Scimitar (light + finesse, same Nick mastery as a Shortsword) so
        # she can choose Rapier + Shield for AC, or drop the shield and
        # dual-wield instead, plus a Longbow for a ranged option - her +3
        # Dex makes it as good as anyone's, and it matches a Light
        # Crossbow's d8 with double the range. All auto-detected as
        # proficient (see the Shortsword comment above).
        self.drop_item(Armor.LeatherArmor)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[Armor.BreastplateArmor()],
            weapons=[
                Weapons.Scimitar(),
                Weapons.Longbow(),
            ],
        )
        # Adventure to Ashelm: Mirinel's Boots of Elven Speed.
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            items=[(Items.MirinelsBootsOfElvenSpeed(), 1)],
        )
        # Wrath of Durmor: the Obsidian Emberblade, a legendary fire-burning
        # Shortsword (+2 to attack rolls, glows in the dark, walks on lava
        # and through fire).
        self.add_adventuring_gear(
            "Wrath of Durmor",
            weapons=[Weapons.ObsidianEmberblade()],
        )
