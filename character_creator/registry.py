"""What the Character Creator UI offers, read from the catalogs.

Reads the class and subclass catalog (content/classes/catalog.py), the
species catalog (content/species/catalog.py) and the class pickers' CHOICES,
so the UI can offer them as choices, and indexes the names a build file can
use (name_to_import).
"""

import ast
import enum
import importlib
import inspect
import sys
import textwrap
import types
import typing
from pathlib import Path

import attr

import content.classes as Classes
from content.classes import class_builder
from content.classes.catalog import CLASSES, SUBCLASSES
from content import backgrounds
from content.feats import (
    epic_boons,
    fighting_styles,
    general_feats,
    origin_feats,
)
from content.classes import spell_slots
from content.classes.fighter import maneuvers
from content.classes.sorcerer import metamagic_options
from content.classes.fighter.subclasses import fighter_arcane_archer
from content.species.catalog import SPECIES
from content.classes.warlock.invocations import (
    invocation_names as InvocationDefinitions,
)
from content.items import armor, gear, weapons
from content.spells import spell_classes
from content import tool_proficiencies
from rules import (
    abilities,
    armor as armor_rules,
    classes as class_rules,
    conditions,
    creatures,
    damage,
    dice,
    sourcebooks,
    species as species_rules,
)
from rules.abilities import Skill
from rules.classes import CharacterClass, Subclass
from character_creator.build_spec import import_of, module_name
from engine.character import ability_scores
from engine.features import improvements
from engine.features.feature import FeatureActivation
from engine.features.fighting_style import FightingStyle
from engine.items.armor import AbstractArmor
from engine.items.item import Item
from engine.items.weapon import AbstractWeapon
from engine.records.tool_proficiency import ToolProficiency
from engine.spells.spell_list import choice_list

REPO_ROOT = Path(__file__).resolve().parent.parent

# What a class picker (the Creator's ClassPickerEditor) offers for each base
# class: one per base a parameter is annotated with, plus the Creator's own
# pickers (origin feat, equipment, tools). A new base needs an entry;
# tests/character_creator/test_choices.py names one that has none.
CHOICES: dict[type, tuple[type, ...]] = {
    origin_feats.OriginFeat: origin_feats.ORIGIN_FEATS,
    general_feats.GeneralFeat: general_feats.GENERAL_FEATS,
    epic_boons.EpicBoon: epic_boons.EPIC_BOONS,
    FightingStyle: fighting_styles.FIGHTING_STYLES,
    maneuvers.Maneuver: maneuvers.MANEUVERS,
    metamagic_options.MetamagicOption: metamagic_options.METAMAGIC_OPTIONS,
    fighter_arcane_archer.ArcaneShotOption: fighter_arcane_archer.ARCANE_SHOT_OPTIONS,
    improvements.CharacterImprovement: improvements.CHARACTER_IMPROVEMENTS,
    # No list of their own: the class itself is the one choice.
    FeatureActivation: (FeatureActivation,),
    # DruidLevel2's known_forms is annotated a bare `list`.
    list: (list,),
    Item: gear.GEAR,
    ToolProficiency: tool_proficiencies.TOOL_PROFICIENCIES,
    AbstractArmor: armor.ARMOR,
    AbstractWeapon: weapons.WEAPONS,
}

# The module a picker's choice is written through when it isn't the base's
# own: a build names gear.Rope(), not item.Rope(). These choices are named
# only through it, since gear and tool proficiencies share names (Dice,
# NavigatorsTools).
CHOICE_MODULES: dict[type, types.ModuleType] = {
    Item: gear,
    ToolProficiency: tool_proficiencies,
    AbstractArmor: armor,
    AbstractWeapon: weapons,
}

# The rules types a build file names bare: Ability.STRENGTH, Dice(...),
# WarlockGenieKind.EFREETI. A type a build should name needs a line here.
BUILD_RULES_TYPES: tuple[type, ...] = (
    abilities.Ability,
    abilities.HomeBrewSkill,
    abilities.Skill,
    abilities.SkillConfig,
    armor_rules.ArmorType,
    class_rules.ArtificerSubclass,
    class_rules.BarbarianStormEnvironment,
    class_rules.BarbarianSubclass,
    class_rules.BarbarianSubclass2014,
    class_rules.BardSubclass,
    class_rules.BardSubclass2014,
    class_rules.CharacterClass,
    class_rules.ClericSubclass,
    class_rules.ClericSubclass2014,
    class_rules.DruidLandType,
    class_rules.DruidSubclass,
    class_rules.DruidSubclass2014,
    class_rules.FighterSubclass,
    class_rules.FighterSubclass2014,
    class_rules.MonkSubclass,
    class_rules.MonkSubclass2014,
    class_rules.PaladinEbonBladeRune,
    class_rules.PaladinSubclass,
    class_rules.PaladinSubclass2014,
    class_rules.RangerSubclass,
    class_rules.RangerSubclass2014,
    class_rules.RogueSubclass,
    class_rules.RogueSubclass2014,
    class_rules.SorcererSubclass,
    class_rules.SorcererSubclass2014,
    class_rules.Subclass,
    class_rules.WarlockGenieKind,
    class_rules.WarlockSubclass,
    class_rules.WarlockSubclass2014,
    class_rules.WarlockVestigeDomain,
    class_rules.WarlockVestigeType,
    class_rules.WizardSubclass,
    class_rules.WizardSubclass2014,
    conditions.Condition,
    creatures.CreatureSize,
    creatures.Language,
    creatures.Sense,
    damage.DamageType,
    dice.Dice,
    dice.DiceRollCondition,
    dice.Die,
    sourcebooks.Sourcebook,
    species_rules.Species,
    ability_scores.AbilityScores,
    ability_scores.PointBuyAbilityScores,
    ability_scores.StandardArrayAbilityScores,
)


class ClassInfo:
    def __init__(self, key, module, level_classes, skills_block, args_class):
        self.key: CharacterClass = key
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.skills_block = skills_block  # SkillsBlockInfo or None
        self.args_class = args_class  # <X>CustomStarterClassArgs


class SubclassInfo:
    def __init__(self, key, class_key, module, level_classes, args_class):
        # A Subclass member is a str enum: ClericSubclass.SHADOW ==
        # MonkSubclass.SHADOW. Key by it only within one class.
        self.key: Subclass = key
        self.class_key: CharacterClass = class_key
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.args_class = args_class  # <X>CustomStarterClassArgs


@attr.frozen
class ImportedName:
    """A name a build file can use: the import that binds it and what it is."""

    module: str  # e.g. "rules.abilities", the module it is imported from
    imported: str  # e.g. "Ability", or "spell_classes as Spells"
    value: type | types.ModuleType


class SpeciesInfo:
    def __init__(self, module, cls):
        self.module = module
        self.cls = cls

    @property
    def module_name(self) -> str:
        """e.g. "warforged", the name a build imports the module by."""
        return module_name(self.module)


class SkillsBlockInfo:
    def __init__(self, allowed_skills, num_proficiencies):
        self.allowed_skills = allowed_skills  # list[Skill]
        self.num_proficiencies = num_proficiencies


def _resolve_attr_chain(node, module):
    """Resolve an ast.Name/ast.Attribute chain (e.g. Features.Foo.Bar)
    against a module's namespace. Returns None when unresolvable."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name) or module is None:
        return None
    obj = getattr(module, node.id, None)
    for part in reversed(parts):
        if obj is None:
            return None
        obj = getattr(obj, part, None)
    return obj


def _skill_constants_in_source(cls) -> list:
    """Ordered, unique Skill member names written as Skill.X constants
    anywhere in a class' source (a choice pool by convention)."""
    try:
        tree = ast.parse(textwrap.dedent(inspect.getsource(cls)))
    except (OSError, TypeError, SyntaxError):
        return []
    nodes = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "Skill"
        and node.attr in Skill.__members__
    ]
    nodes.sort(key=lambda node: (node.lineno, node.col_offset))
    found = []
    for node in nodes:
        if node.attr not in found:
            found.append(node.attr)
    return found


def _parse_module(module):
    """The module's syntax tree, or None when its source can't be read."""
    try:
        return ast.parse(inspect.getsource(module))
    except (OSError, TypeError, SyntaxError):
        return None


def _spell_member_names(tree, call_names: tuple) -> set:
    """The class name of each constant Spells.<Class> argument to calls
    named one of `call_names` (`data.add_spell(...)` or a bare
    `FeatureSpell(...)`)."""
    names = set()
    if tree is None:
        return names
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        called = func.attr if isinstance(func, ast.Attribute) else None
        if isinstance(func, ast.Name):
            called = func.id
        if called not in call_names:
            continue
        # The spell is the first argument (the next is its ability).
        for arg in node.args[:1]:
            if not isinstance(arg, ast.Attribute):
                continue
            if isinstance(arg.value, ast.Name) and arg.value.id == "Spells":
                # Spells.HealingWord: the class name, which the creator's
                # spell editor also marks a pick with.
                names.add(arg.attr)
    return names


def _imported_modules(tree, prefixes: tuple) -> list:
    """The modules under `prefixes` that `tree` imports from: the submodule
    for `from package import Module`, else the module itself."""
    modules = []
    if tree is None:
        return modules
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not node.module:
            continue
        if not node.module.startswith(prefixes):
            continue
        for alias in node.names:
            for name in (f"{node.module}.{alias.name}", node.module):
                try:
                    modules.append(importlib.import_module(name))
                    break
                except ImportError:
                    continue
    return modules


class Registry:
    def __init__(self):
        self._classes = None
        self._subclasses = None
        self._species = None
        self._name_to_import = None
        self._granted_members = {}
        self._skill_pools = {}
        self._enum_param_hints = {}

    # --------------------------------------------------- unconditional grants

    # Feature modules a class/subclass module imports, whose FeatureSpell(...)
    # declarations (Feature.granted_spells()) are that class's grants too.
    _FEATURE_MODULE_PREFIXES = (Classes.__name__,)

    def granted_member_names(self, module) -> set:
        """Spell class names a class/subclass module grants unconditionally:
        constant Spells.<Class> arguments to add_spell(...)/add_cantrip(...)
        calls in the module source, and to FeatureSpell(...) in the module
        itself (a subclass holds its features) and in the class or subclass
        feature modules it imports (the spells its features grant).
        Default spell/cantrip picks are seeded away from these because the
        sheet rejects duplicates."""
        if module is None:
            return set()
        cached = self._granted_members.get(module.__name__)
        if cached is not None:
            return cached
        tree = _parse_module(module)
        names = _spell_member_names(tree, ("add_spell", "add_cantrip"))
        names |= _spell_member_names(tree, ("FeatureSpell",))
        for feature_module in _imported_modules(tree, self._FEATURE_MODULE_PREFIXES):
            names |= _spell_member_names(
                _parse_module(feature_module), ("FeatureSpell",)
            )
        self._granted_members[module.__name__] = names
        return names

    def skill_pool_hints(self, cls) -> dict:
        """param name -> ordered list of Skill member names allowed for a
        level class' param. Derived by convention: add_features passes
        self.<param> to a feature class whose source enumerates Skill.X
        constants — its choice pool (e.g. BlessingsOfKnowledge, Primal
        Knowledge). Used to pick valid default choices; empty when a param
        has no discoverable restriction."""
        cache_key = f"{cls.__module__}.{cls.__qualname__}"
        cached = self._skill_pools.get(cache_key)
        if cached is not None:
            return cached
        hints = {}
        module = sys.modules.get(cls.__module__)
        try:
            tree = ast.parse(textwrap.dedent(inspect.getsource(cls)))
        except (OSError, TypeError, SyntaxError):
            tree = None
        if tree is not None:
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                args = list(node.args) + [kw.value for kw in node.keywords]
                param_names = [
                    arg.attr
                    for arg in args
                    if isinstance(arg, ast.Attribute)
                    and isinstance(arg.value, ast.Name)
                    and arg.value.id == "self"
                ]
                if not param_names:
                    continue
                feature_cls = _resolve_attr_chain(node.func, module)
                if not inspect.isclass(feature_cls):
                    continue
                pool = _skill_constants_in_source(feature_cls)
                if pool:
                    for name in param_names:
                        hints.setdefault(name, pool)
        self._skill_pools[cache_key] = hints
        return hints

    def enum_param_hints(self, cls) -> dict:
        """param name -> [enum classes] for constructor params that are
        annotated as plain str but hold enum members in practice: the class'
        source passes the param to a call together with an enum class.
        Lets the UI offer an enum dropdown instead of a free-text field. (A
        spell choice says its list in its annotation instead:
        Annotated[SpellPick, LIST], EditorKind.SPELL.)"""
        cache_key = f"{cls.__module__}.{cls.__qualname__}"
        cached = self._enum_param_hints.get(cache_key)
        if cached is not None:
            return cached
        hints = {}
        module = sys.modules.get(cls.__module__)
        param_names = {name for name, _annotation, _required in signature_params(cls)}
        try:
            tree = ast.parse(textwrap.dedent(inspect.getsource(cls)))
        except (OSError, TypeError, SyntaxError):
            tree = None
        if tree is not None and param_names:
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                args = list(node.args) + [kw.value for kw in node.keywords]
                names = [
                    arg.id
                    for arg in args
                    if isinstance(arg, ast.Name) and arg.id in param_names
                ]
                enums = [
                    obj
                    for arg in args
                    if isinstance(arg, (ast.Name, ast.Attribute))
                    for obj in [_resolve_attr_chain(arg, module)]
                    if inspect.isclass(obj) and issubclass(obj, enum.Enum)
                ]
                if names and enums:
                    for name in names:
                        hints.setdefault(name, enums)
        self._enum_param_hints[cache_key] = hints
        return hints

    # ------------------------------------------------------------- classes

    def classes(self) -> dict[CharacterClass, ClassInfo]:
        """One ClassInfo per entry of content/classes/catalog.py's CLASSES,
        by its class, in the catalog's order."""
        if self._classes is not None:
            return self._classes
        result = {}
        for entry in CLASSES:
            result[entry.character_class] = ClassInfo(
                key=entry.character_class,
                # code_gen imports from it; Step 8 removes its source readers.
                module=inspect.getmodule(entry.args_class),
                level_classes=dict(entry.levels),
                skills_block=self._skills_block_for(entry.character_class),
                args_class=entry.args_class,
            )
        self._classes = result
        return result

    def class_info(self, character_class: CharacterClass | None) -> ClassInfo | None:
        """The ClassInfo of `character_class`, or None (also for None)."""
        if character_class is None:
            return None
        return self.classes().get(character_class)

    def _skills_block_for(self, character_class: CharacterClass):
        from content.classes.class_proficiencies import CLASS_SKILL_CHOICES

        choice = CLASS_SKILL_CHOICES.get(character_class)
        if choice is None:
            return None
        allowed, num = choice
        return SkillsBlockInfo(list(allowed), num)

    # ---------------------------------------------------------- subclasses

    def subclasses_for(
        self, character_class: CharacterClass
    ) -> dict[Subclass, SubclassInfo]:
        """One SubclassInfo per entry of content/classes/catalog.py's
        SUBCLASSES for `character_class`, by its subclass, in the catalog's
        order. Per class, because Subclass members of two classes can be
        equal (ClericSubclass.SHADOW == MonkSubclass.SHADOW)."""
        if self._subclasses is None:
            self._subclasses = {}
            for entry in SUBCLASSES:
                by_subclass = self._subclasses.setdefault(entry.character_class, {})
                by_subclass[entry.subclass] = SubclassInfo(
                    key=entry.subclass,
                    class_key=entry.character_class,
                    # code_gen imports from it; Step 8 removes its source readers.
                    module=inspect.getmodule(entry.args_class),
                    level_classes=dict(entry.levels),
                    args_class=entry.args_class,
                )
        return self._subclasses.get(character_class, {})

    def subclass_info(
        self, character_class: CharacterClass | None, subclass: Subclass | None
    ) -> SubclassInfo | None:
        """The SubclassInfo of `subclass` of `character_class`, or None (also
        when either is None)."""
        if character_class is None or subclass is None:
            return None
        return self.subclasses_for(character_class).get(subclass)

    # ------------------------------------------------------------- species

    def species(self) -> dict:
        """dict[species builder class name, SpeciesInfo], one per SPECIES
        entry (content/species/catalog.py), in its order."""
        if self._species is None:
            self._species = {
                cls.__name__: SpeciesInfo(sys.modules[cls.__module__], cls)
                for cls in SPECIES
            }
        return self._species

    # -------------------------------------------------- import resolution

    def name_to_import(self) -> dict[str, ImportedName]:
        """The names a build file's expressions can use, each with its
        import: the classes, subclasses and species of the catalogs with
        their modules, the feats and other CHOICES lists with their modules,
        BUILD_RULES_TYPES and a few modules builds name. Two different
        things wanting one name raise (DI-171)."""
        if self._name_to_import is not None:
            return self._name_to_import
        mapping: dict[str, ImportedName] = {}

        def add(name, module, imported, value):
            known = mapping.get(name)
            if known is None:
                mapping[name] = ImportedName(module, imported, value)
            elif known.value is not value:
                raise ValueError(
                    f"Two things want the name {name!r} in a build file: "
                    f"{known.module}.{known.imported} and {module}.{imported}."
                )

        def add_module(module):
            add(module_name(module), *import_of(module), module)

        def add_class(cls):
            add(cls.__name__, cls.__module__, cls.__name__, cls)
            add_module(sys.modules[cls.__module__])

        for cls in BUILD_RULES_TYPES:
            add(cls.__name__, cls.__module__, cls.__name__, cls)

        # A spell picked by the spell editor: Spells.HealingWord.
        package, name = import_of(spell_classes)
        add("Spells", package, f"{name} as Spells", spell_classes)

        # Modules expressions name, e.g. origin_feats.Tough(); tool_proficiencies
        # is the one the tool proficiency picker writes
        # (tool_proficiencies.ThievesTools()).
        for module in (
            backgrounds,
            epic_boons,
            general_feats,
            origin_feats,
            armor,
            weapons,
            gear,
            spell_slots,
            tool_proficiencies,
        ):
            add_module(module)
        add(
            "ToolProficiency",
            tool_proficiencies.__name__,
            "ToolProficiency",
            ToolProficiency,
        )

        # The feats, fighting styles, maneuvers, ... a picker offers, e.g.
        # fighting_styles.Defense(), maneuvers.PrecisionAttack().
        for base, choices in CHOICES.items():
            if choices == (base,) or base in CHOICE_MODULES:
                continue  # one choice, or named through its module
            for cls in choices:
                add_class(cls)

        listed = [*SPECIES]
        for entry in (*CLASSES, *SUBCLASSES):
            listed += [entry.args_class, *entry.levels.values()]
        for cls in listed:
            add_class(cls)
        # The types their parameters are annotated with, which the editors
        # write bare: ElvenLineage.HIGH_ELF, InvocationsLevel2.AGONIZING_BLAST.
        for cls in listed:
            for annotation in self._parameter_annotations(cls):
                for named in _classes_named_in(annotation):
                    add_class(named)

        self._name_to_import = mapping
        return mapping

    def _parameter_annotations(self, cls) -> list:
        """The annotations of the parameters a build passes `cls`."""
        if attr.has(cls):
            return [annotation for _, annotation, _ in self.level_params(cls)]
        return [annotation for _, annotation, _ in signature_params(cls)]

    # ------------------------------------------------------- level params

    def level_params(self, cls) -> list:
        """[(param name, resolved annotation)] for an attrs level class."""
        params = []
        hints = typing.get_type_hints(cls, include_extras=True)
        for field in attr.fields(cls):
            if not field.init:
                continue
            annotation = hints.get(field.name, field.type)
            params.append((field.name, annotation, field.default is attr.NOTHING))
        return params


# ------------------------------------------------------ annotation editors


class EditorKind:
    ENUM = "enum"  # options: list of enum classes
    SPELL = "spell"  # payload: the SpellList a spell is picked from
    CLASS = "class"  # options: base class (pick a subclass)
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    STR = "str"
    SKILL_LIST = "skill_list"
    ABILITY_BONUS_LIST = "ability_bonus_list"
    LIST = "list"  # payload: item annotation
    DICT = "dict"  # payload: (key annotation, value annotation)
    RAW = "raw"


class ResolvedAnnotation:
    def __init__(self, kind, payload: typing.Any = None, optional=False):
        self.kind = kind
        self.payload = payload
        self.optional = optional


def resolve_annotation(annotation) -> ResolvedAnnotation:
    """Map a type annotation to a UI editor description."""
    from rules.abilities import Ability

    optional = False
    spell_list = choice_list(annotation)
    if spell_list is not None:
        # Annotated[SpellPick, LIST], or that | None
        members = _union_members(annotation) or []
        return ResolvedAnnotation(
            EditorKind.SPELL, spell_list, optional=type(None) in members
        )
    args = _union_members(annotation)
    if args is not None:
        non_none = [a for a in args if a is not type(None)]
        optional = len(non_none) < len(args)
        if len(non_none) == 1:
            annotation = non_none[0]
            nested = _union_members(annotation)
            if nested is None:
                resolved = resolve_annotation(annotation)
                resolved.optional = resolved.optional or optional
                return resolved
            args = nested
            non_none = [a for a in args if a is not type(None)]
        if non_none and all(
            inspect.isclass(a) and issubclass(a, enum.Enum) for a in non_none
        ):
            return ResolvedAnnotation(EditorKind.ENUM, non_none, optional)
        return ResolvedAnnotation(EditorKind.RAW, optional=optional)

    if inspect.isclass(annotation):
        if issubclass(annotation, enum.Enum):
            return ResolvedAnnotation(EditorKind.ENUM, [annotation], optional)
        if annotation is int:
            return ResolvedAnnotation(EditorKind.INT, optional=optional)
        if annotation is bool:
            return ResolvedAnnotation(EditorKind.BOOL, optional=optional)
        if annotation is float:
            return ResolvedAnnotation(EditorKind.FLOAT, optional=optional)
        if annotation is str:
            return ResolvedAnnotation(EditorKind.STR, optional=optional)
        return ResolvedAnnotation(EditorKind.CLASS, annotation, optional)

    origin = typing.get_origin(annotation)
    if origin in (list, typing.List):
        (item,) = typing.get_args(annotation) or (None,)
        if item is Skill:
            return ResolvedAnnotation(EditorKind.SKILL_LIST, optional=optional)
        item_origin = typing.get_origin(item)
        if item_origin in (tuple, typing.Tuple):
            tuple_args = typing.get_args(item)
            if (
                len(tuple_args) == 2
                and tuple_args[0] is Ability
                and tuple_args[1] is int
            ):
                return ResolvedAnnotation(
                    EditorKind.ABILITY_BONUS_LIST, optional=optional
                )
        if item is not None:
            return ResolvedAnnotation(EditorKind.LIST, item, optional)
    if origin in (dict, typing.Dict):
        args = typing.get_args(annotation)
        if len(args) == 2:
            return ResolvedAnnotation(EditorKind.DICT, tuple(args), optional)
    return ResolvedAnnotation(EditorKind.RAW, optional=optional)


def _classes_named_in(annotation) -> list[type]:
    """The classes an annotation names, outside the standard library:
    [ElvenLineage] for `ElvenLineage | None`, [Skill] for `list[Skill]`."""
    if inspect.isclass(annotation) and typing.get_origin(annotation) is None:
        if annotation.__module__.partition(".")[0] in _STANDARD_MODULES:
            return []
        return [annotation]
    named = []
    for argument in typing.get_args(annotation):
        named += _classes_named_in(argument)
    return named


# Modules whose classes a build never imports by name (list, typing.Any, ...).
_STANDARD_MODULES = frozenset({"builtins", "typing", "collections", "types", "enum"})


def _union_members(annotation):
    """Return union member types, or None if not a union."""
    if isinstance(annotation, types.UnionType):
        return list(typing.get_args(annotation))
    if typing.get_origin(annotation) is typing.Union:
        return list(typing.get_args(annotation))
    return None


def signature_params(cls) -> list:
    """[(name, annotation, required)] for a class __init__, excluding self."""
    try:
        signature = inspect.signature(cls.__init__)
    except (TypeError, ValueError):
        return []
    # Resolves quoted annotations (e.g. damage_roll: "WeaponDamageRolls")
    # that inspect.signature leaves as strings. One that can't be resolved
    # is a bug in the content class, so it raises.
    hints = typing.get_type_hints(cls.__init__, include_extras=True)
    params = []
    for name, param in signature.parameters.items():
        if name == "self" or param.kind in (
            inspect.Parameter.VAR_POSITIONAL,
            inspect.Parameter.VAR_KEYWORD,
        ):
            continue
        annotation = (
            param.annotation
            if param.annotation is not inspect.Parameter.empty
            else None
        )
        annotation = hints.get(name, annotation)
        params.append((name, annotation, param.default is inspect.Parameter.empty))
    return params


_registry = None


def get_registry() -> Registry:
    global _registry
    if _registry is None:
        _registry = Registry()
    return _registry
