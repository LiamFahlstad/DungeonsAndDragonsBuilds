# Creating a New D&D 5e Character Build

This directory contains character build definitions for the D&D 5e character sheet builder. This guide walks you through creating a new build from scratch.

## Directory layout

| Path | Purpose |
|---|---|
| `characters/` | The real character builds (one file per build) |
| `test_characters/` | Test builds (spell slots, multiclassing) |
| `examples/` | `_template.py` and a worked example |
| `generated_builds/` | Output of the Character Creator UI |
| `character_creator/` | The Character Creator UI implementation |
| `character_builder.py` | Base class every build subclasses |

## Easiest way: the Character Creator UI

Run from the repo root (entry point is `run_character_creator_ui.py`):

```bash
python run_character_creator_ui.py
```

Pick a class, subclass, level, species, ability scores, skills, feats, spells
and equipment in the form. **Preview code** shows the build file it will
write; **Generate** writes it to `builds/generated_builds/<Name>.py` and
verifies it by running `.build()`.

To start from an existing build and tweak it, either click **Load build…**
or pass it on the command line:

```bash
python run_character_creator_ui.py --load-build builds/characters/y2024_barbarian_berserker_ymira_skullcrusher.py
```

Notes:
- Every dropdown is discovered from the codebase, so new subclasses, feats,
  spells and species show up automatically.
- Values the UI cannot represent structurally can always be entered as raw
  Python via the `«code»` choice or the Advanced tab.
- Multiclass builds are not supported by the UI yet; loading one keeps only
  the starter class.

To register a generated build in `run_character_creator.py`, import it from
`builds.generated_builds.<Name>` and add it to `BuildSelector.builds()` like
any other build.

## Quick Start

1. **Copy the template**: `examples/_template.py` → `characters/my_new_build.py`
2. **Edit your build**: Follow the inline TODO comments in the template
3. **Add to run_character_creator.py**: Register your build in `run_character_creator.py`'s `BuildSelector.builds()` dict
4. **Run it**: `python run_character_creator.py` (or test locally first)

## Step-by-Step Guide

### Step 1: Copy the Template

```bash
cp examples/_template.py characters/my_new_build.py
```

Open `characters/my_new_build.py` in your editor and follow the TODOs.

### Step 2: Choose Your Class and Subclass

**Find valid classes:**
```
character_content/classes/base_classes/
├── artificer_base.py
├── barbarian_base.py
├── bard_base.py
├── cleric_base.py
├── druid_base.py
├── fighter_base.py
├── monk_base.py
├── paladin_base.py
├── ranger_base.py
├── rogue_base.py
├── sorcerer_base.py
├── warlock_base.py
└── wizard_base.py
```

**Find valid subclasses** (after choosing your class):
```
character_content/classes/subclasses_2024/   (2014-only subclasses: SubClasses2014/)
├── fighter_champion.py        # Fighter subclass
├── fighter_battle_master.py     # Fighter subclass
├── cleric_knowledge.py         # Cleric subclass
├── cleric_light.py             # Cleric subclass
├── wizard_bladesinger.py       # Wizard subclass
└── ...
```

**In your build file**, update the imports:

```python
# Import your class levels
from character_content.classes.base_classes.fighter_base import (
    FighterLevel1, FighterLevel2, FighterLevel3, FighterLevel4,
)

# Import your subclass levels and starter class args
from character_content.classes.subclasses_2024.fighter_champion import (
    FighterChampionLevel3,
    FighterChampionCustomStarterClassArgs,
)
```

### Step 3: Configure Ability Scores

D&D 5e uses the **Standard Array**: 15, 14, 13, 12, 10, 8

Distribute these among your six abilities:

```python
abilities=StandardArrayAbilityScores(
    strength=15,       # High for melee fighters
    dexterity=14,
    constitution=13,   # Keep decent for survivability
    intelligence=8,    # Low for non-casters
    wisdom=12,
    charisma=10,
)
```

**Typical strategies:**
- **Strength-based fighter**: STR=15, CON=13+, DEX/WIS secondary
- **Dexterity-based rogue**: DEX=15, WIS=14, CON=12+
- **Spellcaster (Wizard/Cleric)**: Primary ability=15, CON=13+, WIS or INT=14
- **Monk**: DEX=15, WIS=14, CON=13+

### Step 4: Choose Your Skills

Each class has a limited set of skill proficiencies. Check `CLASS_SKILL_CHOICES` in
`character_content/features/class_features/class_proficiencies.py` for your class's
allowed pool and how many you pick.

Example for Fighter (pick 2):

```python
skills=[
    Skill.ACROBATICS,
    Skill.ANIMAL_HANDLING,
]
```

**Bonus skills from background** (+2 additional):

```python
background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
    [
        Skill.INTIMIDATION,
        Skill.SURVIVAL,
    ]
)
```

### Step 5: Equipment

**Armor:**

Find valid armor in `character_content/items/armor/`:

```python
armor=[
    Armor.LeatherArmor(),
    Armor.Shield(),
]
```

**Weapons:**

Find valid weapons in `character_content/items/weapons/`:

```python
weapons=[
    Weapons.Longsword(player_is_proficient=True),
    Weapons.Shortbow(player_is_proficient=True),
]
```

Set `player_is_proficient=True` only if your class has proficiency with that weapon.

### Step 6: Per-Level Features (The Core)

For each level up to `base_class_level`, define features and spells.

**Check what each level requires** by looking at your class file:

```
character_content/classes/base_classes/YourClassBase.py
```

Example (Fighter):

```python
base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
    base_class_features_by_level={
        1: FighterLevel1(
            weapon_mastery_1=Weapons.Shortsword(),
            weapon_mastery_2=Weapons.Scimitar(),
            weapon_mastery_3=Weapons.Longbow(),
            fighting_style=FightingStyles.Archery(),
        ),
        2: FighterLevel2(),
        3: FighterLevel3(),
        4: FighterLevel4(
            general_feat=GeneralFeats.MountedCombatant(
                character_level=4,
                ability=Ability.STRENGTH,
            ),
        ),
    },
    subclass_features_by_level={
        3: FighterChampionLevel3(),
    },
)
```

**For spellcasters** (Wizard, Cleric, Bard, etc.):

```python
from character_content.spells import spell_classes as Spells

base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
    base_class_features_by_level={
        1: WizardLevel1(
            cantrip_1=Spells.MageHand,
            cantrip_2=Spells.FireBolt,
            spell_1=Spells.MagicMissile,
            spell_2=Spells.Shield,
        ),
        2: WizardLevel2(...),
    },
    subclass_features_by_level={...},
)
```

Each spell is a class in `character_content/spells/spell_classes/`. A level's field says which list its pick must come from (`spell_1: Annotated[SpellPick, Lists.WIZARD[1]]`), and building the character fails, naming the list, for a spell that isn't on it. `character_content/spells/lists.py` names the lists.

### Step 7: Choose Your Species

Find available species in `character_content/species/`:

```
character_content/species/
├── dwarf.py
├── elf.py
├── halfling.py
├── tiefling.py
└── ...
```

Example:

```python
from character_content.species import dwarf, elf
from rules.abilities import Skill

# Simple species
species_builder=Dwarf.DwarfSpeciesBuilder()

# Species with parameters
species_builder=Elf.ElfSpeciesBuilder(
    elven_lineage=Elf.ElvenLineage.WOOD_ELF,
    skill_proficiency=Skill.PERCEPTION,
)
```

Check the specific species file to see what parameters are required.

### Step 8: Set Your Character Name

```python
class MyCustomBarbarianCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Thorg the Mighty",  # Your character's name
            starter_class_builder=get_starter_class_builder(),
            species_builder=Elf.ElfSpeciesBuilder(...),
        )
```

## Advanced: Multiclassing

To add a second class, create a multiclass builder:

```python
def get_multiclass_builder():
    return WizardMulticlassBuilder(
        wizard_level=3,
        wizard_level_features=ClassBuilder.BaseClassLevelFeatures(...),
    )

class MyMulticlassCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Blade Singer",
            starter_class_builder=get_starter_class_builder(),  # Fighter 1
            multiclass_builders=[get_multiclass_builder()],      # + Wizard 3
            species_builder=Elf.ElfSpeciesBuilder(...),
        )
```

See `builds/test_characters/multiclass_test.py` for a complete multiclass example.

## Step 9: Register Your Build

Edit `run_character_creator.py`:

```python
from builds.characters.my_new_build import MyCustomBarbarianCharacterBuilder

class BuildSelector:
    @staticmethod
    def builds() -> dict[str, BuildClass]:
        return {
            # ... existing builds ...
            # The class itself: callers make a fresh build with ().
            "MyCustomBarbarian": MyCustomBarbarianCharacterBuilder,
        }
```

## Testing Your Build

### Option 1: Run All Builds

```bash
python run_character_creator.py
```

This generates HTML character sheets in the `Output/` directory for all registered builds.

### Option 2: Test Just Your Build

```bash
python -c "
from rules.abilities import SkillConfig
from builds.characters.my_new_build import MyCustomBarbarianCharacterBuilder
from presentation.character_sheet_writers import HtmlCharacterSheetWriter
HtmlCharacterSheetWriter().write_character_sheet(
    MyCustomBarbarianCharacterBuilder().build(),
    skill_config=SkillConfig.DEFAULT
)
"
```

If there's an error, it will show missing imports or configuration mistakes.

### Option 3: Debug Mode (Python REPL)

```python
from builds.characters.my_new_build import MyCustomBarbarianCharacterBuilder
builder = MyCustomBarbarianCharacterBuilder()
character_data = builder.build()
# Inspect character_data to debug
print(character_data.character_name)
print(character_data.character_level)
```

## Common Patterns

### Adding Feats at Level-Up

```python
from character_content.features.character_feats import general_feats

8: PaladinLevel8(
    general_feat=GeneralFeats.AbilityScoreImprovement(
        [
            (Ability.WISDOM, 2),
        ]
    ),
),
```

### Adding Spells (Spellcasters)

```python
from character_content.spells import spell_classes as Spells

2: ClericLevel2(
    spell=Spells.Sanctuary,
),
3: ClericLevel3(
    spell=Spells.SpiritualWeapon,
),
```

### Weapon Mastery (Fighter)

```python
1: FighterLevel1(
    weapon_mastery_1=Weapons.Longsword(),
    weapon_mastery_2=Weapons.Scimitar(),
    weapon_mastery_3=Weapons.Greatsword(),
    fighting_style=FightingStyles.GreatWeaponFighting(),
),
```

## Troubleshooting

**"ImportError: cannot import..."**
- Check the file paths in your imports match the directory structure exactly
- Verify the class name matches (e.g., `FighterLevel3`, not `Fighter3`)

**"TypeError: __init__() missing required keyword argument..."**
- Check the level class definition in `character_content/classes/base_classes/YourClassBase.py`
- Verify you're passing all required parameters

**"No such file or directory: Output/..."**
- Create the `Output/` directory manually or run `python run_character_creator.py` once to auto-create it

## More Resources

- **Definitions**: `definitions.py` — Enums for CharacterClass, Ability, Skill, etc.
- **Existing builds**: `builds/characters/Optimized*.py` — Examine real examples for your class
- **Class features**: `character_content/classes/base_classes/` — See what each level offers
- **Equipment options**: `character_content/items/armor/`, `character_content/items/weapons/`
- **Spells**: `character_content/spells/spell_classes/` (one class per spell) and `character_content/spells/lists.py` (spells by class, school and level)
- **Feats**: `character_content/features/character_feats/general_feats.py`, `origin_feats.py`

## Questions?

Refer back to `examples/_template.py` or copy an existing build from `builds/characters/` and modify it step-by-step. The template is thoroughly commented to guide you through each section.
