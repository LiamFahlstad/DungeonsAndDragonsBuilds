"""Runtime introspection of the codebase for the Character Creator UI.

Discovers character classes, subclasses, spell enums and equipment, and
reads the species catalog (content/species/catalog.py) and the class pickers'
CHOICES, so the UI can offer them as choices.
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

REPO_ROOT = Path(__file__).resolve().parent.parent


def ensure_repo_on_path():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))


ensure_repo_on_path()

# Folders without an __init__.py (namespace packages), so imported whole.
import content.classes as Classes  # noqa: E402
import content.feats as Feats  # noqa: E402
from content.classes import class_builder  # noqa: E402
from content import backgrounds  # noqa: E402
from content.feats import (  # noqa: E402
    epic_boons,
    fighting_styles,
    general_feats,
    origin_feats,
)
from content.classes import spell_slots  # noqa: E402
from content.classes.fighter import maneuvers  # noqa: E402
from content.classes.fighter.subclasses import fighter_arcane_archer  # noqa: E402
from content.species.catalog import SPECIES  # noqa: E402
from content.classes.warlock.invocations import (
    invocation_names as InvocationDefinitions,
)  # noqa: E402
from content.items import armor, gear, weapons  # noqa: E402
from content.spells import spell_classes  # noqa: E402
from content import tool_proficiencies  # noqa: E402
from rules import (  # noqa: E402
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
from rules.abilities import Skill  # noqa: E402
from rules.numbers import ALL_LEVELS  # noqa: E402
from character_creator.build_spec import import_of, module_name  # noqa: E402
from engine.character import ability_scores  # noqa: E402
from engine.features import improvements  # noqa: E402
from engine.features.feature import FeatureActivation  # noqa: E402
from engine.features.fighting_style import FightingStyle  # noqa: E402
from engine.items.armor import AbstractArmor  # noqa: E402
from engine.items.item import Item  # noqa: E402
from engine.items.weapon import AbstractWeapon  # noqa: E402
from engine.records.tool_proficiency import ToolProficiency  # noqa: E402
from engine.spells.spell_list import choice_list  # noqa: E402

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
    fighter_arcane_archer.ArcaneShotOption: fighter_arcane_archer.ARCANE_SHOT_OPTIONS,
    improvements.CharacterImprovement: improvements.CHARACTER_IMPROVEMENTS,
    # No list of their own: the class itself is the one choice.
    FeatureActivation: (FeatureActivation,),
    Item: (Item,),
    ToolProficiency: (ToolProficiency,),
    # DruidLevel2's known_forms is annotated a bare `list`.
    list: (list,),
    # Abstract, and no list yet: only the «code» entry (DI-176).
    AbstractArmor: (),
    AbstractWeapon: (),
}

# A class's or subclass's <Name>CustomStarterClassArgs names it: its key is
# <Name>, the name its level classes go by too (ClericKnowledgeLevel3).
ARGS_CLASS_SUFFIX = "CustomStarterClassArgs"


def _modules_under(package: types.ModuleType) -> list:
    """Every module in `package` and its subpackages, by path."""
    folder = Path(next(iter(package.__path__)))
    modules = []
    for path in sorted(folder.rglob("*.py")):
        if path.stem == "__init__" or "__pycache__" in path.parts:
            continue
        parts = path.relative_to(folder).with_suffix("").parts
        modules.append(importlib.import_module(".".join((package.__name__, *parts))))
    return modules


def _args_classes_in(module: types.ModuleType) -> list:
    """The <Name>CustomStarterClassArgs classes `module` defines."""
    return [
        cls
        for cls in _classes_defined_in(module)
        if issubclass(cls, class_builder.CustomStarterClassArgs)
        and cls is not class_builder.CustomStarterClassArgs
    ]


class ClassInfo:
    def __init__(self, key, module, level_classes, skills_block, args_class):
        self.key = key  # e.g. "Cleric"
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.skills_block = skills_block  # SkillsBlockInfo or None
        self.args_class = args_class  # <X>CustomStarterClassArgs


class SubclassInfo:
    def __init__(self, key, class_key, module, level_classes, args_class):
        self.key = key  # e.g. "ClericKnowledge", from its args class
        self.class_key = class_key  # e.g. "Cleric"
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.args_class = args_class  # <X>CustomStarterClassArgs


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


def _classes_defined_in(module):
    return [
        cls
        for cls in vars(module).values()
        if inspect.isclass(cls) and cls.__module__ == module.__name__
    ]


def _level_of(cls) -> int:
    field = attr.fields_dict(cls).get("level")
    default = field.default if field is not None else None
    if not isinstance(default, int):
        raise ValueError(f"{cls.__name__} has no level default")
    return default


def _collect_level_classes(module, base) -> dict:
    """All attrs LevelFeatures subclasses of `base` defined in `module`, by level."""
    result = {}
    for cls in _classes_defined_in(module):
        if not issubclass(cls, base) or inspect.isabstract(cls):
            continue
        if not attr.has(cls):
            continue
        try:
            result[_level_of(cls)] = cls
        except ValueError:
            continue
    return result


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


def _base_level_bases():
    return tuple(
        getattr(class_builder, f"BaseClassLevel{n}")
        for n in ALL_LEVELS
        if hasattr(class_builder, f"BaseClassLevel{n}")
    )


def _subclass_level_bases():
    return tuple(
        getattr(class_builder, f"SubclassLevel{n}")
        for n in ALL_LEVELS
        if hasattr(class_builder, f"SubclassLevel{n}")
    )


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

    def classes(self) -> dict:
        """dict[class key, ClassInfo], e.g. {"Cleric": ClassInfo, ...}. A
        class's module is the one under content/classes/ whose args class
        extends CustomStarterClassArgs itself (a subclass's extends its
        class's)."""
        if self._classes is not None:
            return self._classes
        base_bases = _base_level_bases()
        result = {}
        for module in _modules_under(Classes):
            args_classes = _args_classes_in(module)
            if len(args_classes) != 1:
                continue
            (args_class,) = args_classes
            if class_builder.CustomStarterClassArgs not in args_class.__bases__:
                continue  # a subclass
            key = args_class.__name__.removesuffix(ARGS_CLASS_SUFFIX)
            level_classes = _collect_level_classes(module, base_bases)
            if not level_classes:
                continue
            result[key] = ClassInfo(
                key=key,
                module=module,
                level_classes=level_classes,
                skills_block=self._skills_block_for(key),
                args_class=args_class,
            )
        self._classes = result
        return result

    def _skills_block_for(self, key):
        from content.classes.class_proficiencies import CLASS_SKILL_CHOICES
        from rules.classes import CharacterClass

        try:
            character_class = CharacterClass(key)
        except ValueError:
            return None
        choice = CLASS_SKILL_CHOICES.get(character_class)
        if choice is None:
            return None
        allowed, num = choice
        return SkillsBlockInfo(list(allowed), num)

    # ---------------------------------------------------------- subclasses

    def subclasses(self) -> dict:
        """dict[subclass key, SubclassInfo]. A subclass belongs to the class
        whose args class its own args class extends
        (ClericKnowledgeCustomStarterClassArgs(ClericCustomStarterClassArgs))."""
        if self._subclasses is not None:
            return self._subclasses
        subclass_bases = _subclass_level_bases()
        classes = list(self.classes().values())
        result = {}
        for module in _modules_under(Classes):
            args_classes = _args_classes_in(module)
            if not args_classes:
                continue
            args_class = args_classes[0]
            owners = [
                c
                for c in classes
                if issubclass(args_class, c.args_class)
                and args_class is not c.args_class
            ]
            if len(owners) != 1:
                continue
            key = args_class.__name__.removesuffix(ARGS_CLASS_SUFFIX)
            result[key] = SubclassInfo(
                key=key,
                class_key=owners[0].key,
                module=module,
                level_classes=_collect_level_classes(module, subclass_bases),
                args_class=args_class,
            )
        self._subclasses = result
        return result

    def subclasses_for(self, class_key) -> dict:
        return {
            key: info
            for key, info in self.subclasses().items()
            if info.class_key == class_key
        }

    def subclass_by_args_class_name(self, args_class_name):
        for info in self.subclasses().values():
            if info.args_class.__name__ == args_class_name:
                return info
        return None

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

    def name_to_import(self) -> dict:
        """Maps top-level identifiers used in expressions to their import.

        Value is (from_module, imported_name).
        """
        if self._name_to_import is not None:
            return self._name_to_import
        mapping = {}

        def add_classes_of(module, keep_first=False):
            for name, obj in vars(module).items():
                if inspect.isclass(obj) and obj.__module__ == module.__name__:
                    if keep_first:
                        mapping.setdefault(name, (module.__name__, name))
                    else:
                        mapping[name] = (module.__name__, name)

        # The rules enums a build names: Ability, CharacterClass, Species, ...
        for module in (
            abilities,
            armor_rules,
            class_rules,
            conditions,
            creatures,
            damage,
            dice,
            sourcebooks,
            species_rules,
        ):
            add_classes_of(module)

        # A spell picked by the spell editor: Spells.HealingWord.
        package, name = import_of(spell_classes)
        mapping["Spells"] = (package, f"{name} as Spells")

        # Modules expressions name, e.g. OriginFeats.Tough(); Proficiencies is
        # the one the tool proficiency picker writes (Proficiencies.ThievesTools()).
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
            mapping[module_name(module)] = import_of(module)
        mapping["ToolProficiency"] = (tool_proficiencies.__name__, "ToolProficiency")

        add_classes_of(ability_scores)

        # A species module holds its traits too, e.g. goliath.StonesEndurance().
        for info in self.species().values():
            mapping[info.module_name] = import_of(info.module)
            add_classes_of(info.module, keep_first=True)

        # Feature modules referenced inside expressions, e.g.
        # fighting_styles.Defense(), maneuvers.PrecisionAttack().
        for module in _modules_under(Feats) + _modules_under(Classes):
            mapping.setdefault(module_name(module), import_of(module))
            add_classes_of(module, keep_first=True)

        # Warlock invocations, e.g. InvocationsLevel2.AGONIZING_BLAST.
        add_classes_of(InvocationDefinitions, keep_first=True)

        self._name_to_import = mapping
        return mapping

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
