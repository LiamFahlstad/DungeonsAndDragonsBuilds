"""
Comparison build for Klover's Bard: what if the character level currently
spent on Bard 3 (see y2024_bard_valor_clover.py) were instead a 1-level
Fighter dip, with the remaining levels taken as Valor Bard? A STARTING class
grants its full proficiencies (all armor, all weapons, 3 weapon masteries,
a Fighting Style), unlike multiclassing into Fighter later, which grants
none of that - so Fighter has to be the starting class for this comparison
to be meaningful. This is a sandbox for evaluating the trade-off, not a
character anyone is actually playing - not tracked in players.py.

Deliberately kept identical to y2024_bard_valor_clover.py wherever the class
swap doesn't force a difference: same ability scores/background/species/
spells/cantrips/subclass. The differences, all consequences of Fighter
being the starting class instead of Bard:
- Armor: Fighter grants Heavy armor proficiency, so this swaps the Breastplate
  for Ring Mail (Heavy, no Strength requirement - her Strength is only 8, so
  Chain Mail/Splint/Plate would all impose the -10ft speed penalty for not
  meeting their Strength requirement). NOTE this is NOT actually an upgrade:
  Ring Mail is flat AC 14, while Breastplate (medium, Dex-based) gives her
  AC 14 + her +3 Dex mod capped at +2 = 16, since Fighter doesn't fix her
  poor Strength. Heavy armor access mostly matters for Str-based builds.
- Weapons: same Rapier + 2x Scimitar, all auto-proficient now (no more
  player_is_proficient overrides - Fighter's Martial proficiency covers them,
  as would Valor's Martial Training). Added a Longsword purely so all 3
  of Fighter's weapon-mastery slots (Bards/Paladins/Rogues only get 2) have a
  distinct owned weapon type to apply to.
- Fighting Style: Dueling (+2 damage with a one-handed melee weapon and
  nothing in the other hand - fits Rapier + Shield).
- Skills: Fighter's class-skill list doesn't include Nature or Performance,
  so those are gone; Persuasion survives (on both lists) alongside Athletics
  picked from Fighter's list instead. BardLevel2's Expertise picks moved
  from Persuasion/Performance to Persuasion/Athletics accordingly (Expertise
  requires the skill proficiency to already exist).
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import (
    FighterCustomStarterClassArgs,
    FighterLevel1,
)
from character_content.classes.subclasses_2024.bard_valor import (
    BardValorLevel3,
    BardValorMulticlassBuilder,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, items, weapons
from character_content.species import human
from character_content.tool_proficiencies.proficiencies import Lute
from rules.abilities import Ability, Skill
from rules.classes import FighterSubclass
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells

# Tactics: same as the pure-Bard version (y2024_bard_valor_clover.py) -
# control/support spells first, weapon attacks (now with Dueling's +2)
# otherwise. This build exists to compare AC/weapon proficiency/mastery
# access, not to explore different tactics.


def get_fighter_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterCustomStarterClassArgs(
            # Fighter subclass (chosen at Fighter level 3) is never actually
            # reached here - this placeholder is immediately overwritten by
            # BardValorMulticlassBuilder's "Valor" subclass once it's granted
            # (see ClassLevels.character_subclass).
            subclass=FighterSubclass.CHAMPION.value,
            # Nature and Performance aren't on Fighter's skill list, unlike
            # Bard's - see module docstring. Persuasion survives; Athletics
            # fills the second slot instead of Performance.
            skills=[
                Skill.PERSUASION,
                Skill.ATHLETICS,
            ],
        ),
        base_class_level=1,
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=10,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.ANIMAL_HANDLING,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Skilled(
            skills=[
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
                Skill.ACROBATICS,
            ]
        ),
        # Heavy armor now that Fighter grants it - see module docstring for
        # why Ring Mail (not Chain Mail/Splint) is the only heavy option
        # that doesn't hurt her with only 8 Strength.
        armor=[
            armor.RingMailArmor(),
            armor.ShieldArmor(),
        ],
        weapons=[
            weapons.Rapier(),
            weapons.Scimitar(),
            weapons.Scimitar(),
            weapons.Longsword(),
        ],
        items=[
            (items.Backpack(), 1),
            (items.Bell(), 1),
            (items.Costume(), 1),
            (items.Mirror(), 1),
            (items.FlasksOfOil(), 1),
            (items.Rations(), 3),
            (items.Tinderbox(), 1),
            (items.Waterskin(), 1),
        ],
        tool_proficiencies=[
            Lute(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Rapier(),
                    weapon_mastery_2=weapons.Scimitar(),
                    weapon_mastery_3=weapons.Longsword(),
                    fighting_style=fighting_styles.Dueling(),
                ),
            },
            subclass_features_by_level={},
        ),
    )


def get_bard_valor_multiclass_builder():
    return BardValorMulticlassBuilder(
        bard_level_features=class_builder.BaseClassLevelFeatures(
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
                    spell=Spells.DissonantWhispers,
                    # Moved from Persuasion/Performance - see module
                    # docstring (Performance isn't a proficiency here).
                    skill_expertise_1=Skill.PERSUASION,
                    skill_expertise_2=Skill.ATHLETICS,
                ),
                3: BardLevel3(
                    spell=Spells.HoldPerson,
                ),
            },
            subclass_features_by_level={
                3: BardValorLevel3(),
            },
        ),
        bard_level=3,
    )


class Y2024FighterBardValorCloverCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Clover (Fighter 1 / Bard Valor 3 comparison)",
            starter_class_builder=get_fighter_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.STEALTH,
                # Human bonus feat: Magic Initiate (Wizard) for True Strike,
                # Blade Ward, and the Shield reaction spell.
                origin_feat=origin_feats.MagicInitiateWizard(
                    cantrip_1=Spells.GreenFlameBlade,
                    cantrip_2=Spells.BoomingBlade,
                    spell=Spells.Shield,
                    spell_casting_ability=Ability.CHARISMA,
                ),
            ),
            multiclass_builders=[
                get_bard_valor_multiclass_builder(),
            ],
        )
