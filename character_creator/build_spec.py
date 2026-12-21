"""Plain data model describing a build, shared by the UI, loader and codegen.

Complex values (feats, weapons, species arguments, spells) are stored as
Python expression strings exactly as they appear in a build file, e.g.
"GeneralFeats.WarCaster(character_level=4, ability=Ability.WISDOM)".
"""

import re
import types
from dataclasses import dataclass, field
from typing import Optional

from content.feats import origin_feats
from rules.classes import CharacterClass, Subclass


def module_name(module: types.ModuleType) -> str:
    """The name code imports a module by: `backgrounds` for
    content.backgrounds."""
    return module.__name__.rpartition(".")[2]


def import_of(module: types.ModuleType) -> tuple[str, str]:
    """(from_module, imported_name) importing `module` by its own name."""
    package, _, name = module.__name__.rpartition(".")
    return package, name


def name_in_build(cls: type) -> str:
    """A class as a build's expression names it, through its module:
    `backgrounds.FreeBackgroundAbilityBonus`. Read from the class, so it
    follows a module's rename."""
    return f"{cls.__module__.rpartition('.')[2]}.{cls.__qualname__}"


DEFAULT_ORIGIN_FEAT_EXPR = f"{name_in_build(origin_feats.Tough)}()"


@dataclass
class BuildSpec:
    name: str = "New Character"
    class_key: CharacterClass = CharacterClass.FIGHTER
    # A member of class_key's Subclass enum, e.g. ClericSubclass.KNOWLEDGE.
    subclass_key: Subclass | None = None
    level: int = 4

    # lowercase ability name -> score
    abilities: dict = field(
        default_factory=lambda: dict(
            strength=15,
            dexterity=13,
            constitution=14,
            intelligence=10,
            wisdom=12,
            charisma=8,
        )
    )
    # "manual", "standard_array" or "point_buy"
    ability_score_mode: str = "standard_array"

    # Skill member name -> proficient (covers the class' allowed skills)
    class_skills: dict = field(default_factory=dict)

    # (Ability member name, bonus)
    background_bonuses: list = field(
        default_factory=lambda: [("STRENGTH", 2), ("CONSTITUTION", 1)]
    )
    # Skill member names
    background_skills: list = field(default_factory=lambda: ["PERCEPTION", "SURVIVAL"])

    origin_feat_expr: str = DEFAULT_ORIGIN_FEAT_EXPR
    add_default_equipment: bool = True
    armor_exprs: list = field(default_factory=list)
    weapon_exprs: list = field(default_factory=list)

    # level -> {param name -> expression}
    base_level_params: dict = field(default_factory=dict)
    subclass_level_params: dict = field(default_factory=dict)

    # Extra args passed to <Subclass>CustomStarterClassArgs besides skills
    starter_args_extra: dict = field(default_factory=dict)
    # Extra kwargs passed to StarterClassBuilder we don't model structurally
    extra_starter_kwargs: dict = field(default_factory=dict)

    # Extra import lines (loader carries over custom aliases it saw)
    extra_imports: list = field(default_factory=list)

    replace_spells_expr: Optional[str] = None
    items_expr: Optional[str] = None
    tool_proficiencies_expr: Optional[str] = None

    species_class: str = "HumanSpeciesBuilder"
    species_params: dict = field(default_factory=dict)  # param -> expression


def builder_class_name(name: str) -> str:
    """Character name -> generated builder class name."""
    cleaned = "".join(ch for ch in name.title() if ch.isalnum())
    if not cleaned:
        cleaned = "Generated"
    if cleaned[0].isdigit():
        cleaned = "Build" + cleaned
    return cleaned + "CharacterBuilder"


def default_file_name(name: str) -> str:
    """Character name -> its build file's name, PEP 8 like every module:
    "Kira Nightstep" -> "kira_nightstep.py"."""
    words = re.findall(r"[a-z0-9]+", name.lower())
    stem = "_".join(words) or "generated_build"
    if stem[0].isdigit():
        stem = f"build_{stem}"
    return f"{stem}.py"
