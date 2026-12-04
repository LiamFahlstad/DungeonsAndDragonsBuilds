"""Runtime introspection of the codebase for the Character Creator UI.

Discovers character classes, subclasses, species, feats, spell enums and
equipment so the UI can offer them as choices without hardcoding anything.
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

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def ensure_repo_on_path():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))


ensure_repo_on_path()

from CharacterContent.Classes.BaseClasses import ClassBuilder  # noqa: E402
from Core.Definitions import Skill  # noqa: E402
from Core.Rules import ALL_LEVELS  # noqa: E402
from Model.Content.SpellList import choice_list  # noqa: E402


class ClassInfo:
    def __init__(self, key, module, level_classes, skills_block):
        self.key = key  # e.g. "Cleric"
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.skills_block = skills_block  # SkillsBlockInfo or None


class SubclassInfo:
    def __init__(self, key, class_key, module, level_classes, args_class):
        self.key = key  # module stem, e.g. "ClericKnowledge"
        self.class_key = class_key  # e.g. "Cleric"
        self.module = module
        self.level_classes = level_classes  # dict[int, type]
        self.args_class = args_class  # <X>CustomStarterClassArgs


class SpeciesInfo:
    def __init__(self, module_name, cls):
        self.module_name = module_name  # e.g. "Warforged"
        self.cls = cls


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
        getattr(ClassBuilder, f"BaseClassLevel{n}")
        for n in ALL_LEVELS
        if hasattr(ClassBuilder, f"BaseClassLevel{n}")
    )


def _subclass_level_bases():
    return tuple(
        getattr(ClassBuilder, f"SubclassLevel{n}")
        for n in ALL_LEVELS
        if hasattr(ClassBuilder, f"SubclassLevel{n}")
    )


def _parse_module(module):
    """The module's syntax tree, or None when its source can't be read."""
    try:
        return ast.parse(inspect.getsource(module))
    except (OSError, TypeError, SyntaxError):
        return None


def _spell_member_names(tree, call_names: tuple) -> set:
    """Constant Spells.<Class> (its class name) or Enum.MEMBER arguments to
    calls named one of `call_names` (`data.add_spell(...)` or a bare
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
                continue
            if not arg.attr.isupper():
                continue
            root = arg.value
            while isinstance(root, ast.Attribute):
                root = root.value
            if isinstance(root, ast.Name) and root.id != "self":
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
        self._spell_enums = None
        self._name_to_import = None
        self._granted_members = {}
        self._skill_pools = {}
        self._enum_param_hints = {}

    # --------------------------------------------------- unconditional grants

    # Feature modules a class/subclass module imports, whose FeatureSpell(...)
    # declarations (Feature.granted_spells()) are that class's grants too.
    _FEATURE_MODULE_PREFIXES = (
        "CharacterContent.Features.ClassFeatures",
        "CharacterContent.Features.SubClassFeatures",
    )

    def granted_member_names(self, module) -> set:
        """Enum member names a class/subclass module grants unconditionally:
        constant Enum.MEMBER arguments to add_spell(...)/add_cantrip(...)
        calls in the module source, and to FeatureSpell(...) in the class or
        subclass feature modules it imports (the spells its features grant).
        Default spell/cantrip picks are seeded away from these because the
        sheet rejects duplicates."""
        if module is None:
            return set()
        cached = self._granted_members.get(module.__name__)
        if cached is not None:
            return cached
        tree = _parse_module(module)
        names = _spell_member_names(tree, ("add_spell", "add_cantrip"))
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
        """dict[class key, ClassInfo], e.g. {"Cleric": ClassInfo, ...}"""
        if self._classes is not None:
            return self._classes
        base_bases = _base_level_bases()
        result = {}
        base_dir = REPO_ROOT / "CharacterContent" / "Classes" / "BaseClasses"
        for path in sorted(base_dir.glob("*Base.py")):
            key = path.stem[: -len("Base")]
            try:
                module = importlib.import_module(
                    f"CharacterContent.Classes.BaseClasses.{path.stem}"
                )
            except Exception:
                continue
            level_classes = _collect_level_classes(module, base_bases)
            if not level_classes:
                continue
            result[key] = ClassInfo(
                key=key,
                module=module,
                level_classes=level_classes,
                skills_block=self._skills_block_for(key),
            )
        self._classes = result
        return result

    def _skills_block_for(self, key):
        from CharacterContent.Features.ClassFeatures.ClassProficiencies import (
            CLASS_SKILL_CHOICES,
        )
        from Core.Definitions import CharacterClass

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
        """dict[subclass key (module stem), SubclassInfo]"""
        if self._subclasses is not None:
            return self._subclasses
        subclass_bases = _subclass_level_bases()
        class_keys = sorted(self.classes(), key=len, reverse=True)
        result = {}
        sub_dirs = [
            REPO_ROOT / "CharacterContent" / "Classes" / "SubClasses",
            REPO_ROOT / "CharacterContent" / "Classes" / "SubClasses2014",
            REPO_ROOT / "CharacterContent" / "Classes" / "SubClasses2024",
        ]
        for sub_dir in sub_dirs:
            if not sub_dir.exists():
                continue
            package = sub_dir.name
            for path in sorted(sub_dir.glob("*.py")):
                if path.stem.startswith("__"):
                    continue
                try:
                    module = importlib.import_module(
                        f"CharacterContent.Classes.{package}.{path.stem}"
                    )
                except Exception:
                    continue
                args_class = None
                for cls in _classes_defined_in(module):
                    if cls.__name__.endswith("CustomStarterClassArgs"):
                        args_class = cls
                        break
                level_classes = _collect_level_classes(module, subclass_bases)
                if args_class is None:
                    continue
                class_key = next(
                    (k for k in class_keys if path.stem.startswith(k)), None
                )
                if class_key is None:
                    continue
                result[path.stem] = SubclassInfo(
                    key=path.stem,
                    class_key=class_key,
                    module=module,
                    level_classes=level_classes,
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
        """dict[species builder class name, SpeciesInfo]"""
        if self._species is not None:
            return self._species
        from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder

        result = {}
        species_dir = REPO_ROOT / "CharacterContent" / "Species"
        for path in sorted(species_dir.glob("*.py")):
            if path.stem in ("SpeciesBuilder", "__init__"):
                continue
            try:
                module = importlib.import_module(
                    f"CharacterContent.Species.{path.stem}"
                )
            except Exception:
                continue
            for cls in _classes_defined_in(module):
                if (
                    issubclass(cls, SpeciesBuilder)
                    and cls is not SpeciesBuilder
                    and not inspect.isabstract(cls)
                ):
                    result[cls.__name__] = SpeciesInfo(path.stem, cls)
        self._species = result
        return result

    # ----------------------------------------------------- feats and spells

    def feat_module(self, name):
        return importlib.import_module(
            f"CharacterContent.Features.CharacterFeats.{name}"
        )

    def concrete_subclasses(self, base) -> list:
        """Non-abstract, public subclasses of `base` defined in base's module.

        Private helpers (a name starting with "_", e.g. _DragonmarkFeat) are
        shared bases, not choices, and can't be constructed on their own.
        """
        module = importlib.import_module(base.__module__)
        result = []
        for cls in _classes_defined_in(module):
            if (
                issubclass(cls, base)
                and cls is not base
                and not cls.__name__.startswith("_")
                and not inspect.isabstract(cls)
            ):
                result.append(cls)
        result.sort(key=lambda c: c.__name__)
        return result

    def spell_enums(self) -> dict:
        """dict[enum class name, enum class] from CharacterContent.Spells.SpellLists."""
        if self._spell_enums is not None:
            return self._spell_enums
        module = importlib.import_module("CharacterContent.Spells.SpellLists")
        self._spell_enums = {
            cls.__name__: cls
            for cls in vars(module).values()
            if inspect.isclass(cls)
            and issubclass(cls, enum.Enum)
            and cls.__module__ == module.__name__
        }
        return self._spell_enums

    # -------------------------------------------------- import resolution

    def name_to_import(self) -> dict:
        """Maps top-level identifiers used in expressions to their import.

        Value is (from_module, imported_name).
        """
        if self._name_to_import is not None:
            return self._name_to_import
        mapping = {}

        import Core.Definitions as definitions_module

        for name, obj in vars(definitions_module).items():
            if inspect.isclass(obj) and obj.__module__ == "Core.Definitions":
                mapping[name] = ("Core.Definitions", name)

        for name in self.spell_enums():
            mapping[name] = ("CharacterContent.Spells.SpellLists", name)
        # A spell picked by the spell editor: Spells.HealingWord.
        mapping["Spells"] = ("CharacterContent.Spells", "SpellClasses as Spells")

        for name in ("Backgrounds", "EpicBoon", "GeneralFeats", "OriginFeats"):
            mapping[name] = ("CharacterContent.Features.CharacterFeats", name)

        mapping["Armor"] = ("CharacterContent.Items", "Armor")
        mapping["Weapons"] = ("CharacterContent.Items", "Weapons")
        mapping["Items"] = ("CharacterContent.Items", "Items")
        mapping["SpellSlots"] = (
            "CharacterContent.Features.ClassFeatures",
            "SpellSlots",
        )
        mapping["ToolProficiency"] = (
            "CharacterContent.ToolProficiencies.Proficiencies",
            "ToolProficiency",
        )
        # Module alias so Proficiencies.ThievesTools() style expressions
        # (emitted by the tool proficiency picker) import cleanly.
        mapping["Proficiencies"] = (
            "CharacterContent.ToolProficiencies",
            "Proficiencies",
        )

        import Model.AbilityScores as abilities_module

        for name, obj in vars(abilities_module).items():
            if inspect.isclass(obj) and obj.__module__ == abilities_module.__name__:
                mapping[name] = ("Model.AbilityScores", name)

        for info in self.species().values():
            mapping[info.module_name] = ("CharacterContent.Species", info.module_name)

        # Feature modules referenced inside expressions, e.g.
        # FightingStyles.Defense(), Maneuvers.PrecisionAttack(), GoliathFeatures.
        features_dir = REPO_ROOT / "CharacterContent" / "Features"
        for package in features_dir.iterdir():
            if not package.is_dir() or package.name.startswith("__"):
                continue
            for path in package.rglob("*.py"):
                if path.stem.startswith("__") or "__pycache__" in path.parts:
                    continue
                module_dotted = ".".join(path.parent.relative_to(REPO_ROOT).parts)
                mapping.setdefault(path.stem, (module_dotted, path.stem))
                try:
                    module = importlib.import_module(f"{module_dotted}.{path.stem}")
                except Exception:
                    continue
                for name, obj in vars(module).items():
                    if (
                        inspect.isclass(obj)
                        and obj.__module__ == f"{module_dotted}.{path.stem}"
                        and not name.startswith("__")
                    ):
                        mapping.setdefault(name, (f"{module_dotted}.{path.stem}", name))

        # Warlock invocations, e.g. InvocationsLevel2.AGONIZING_BLAST.
        try:
            invocations = importlib.import_module(
                "CharacterContent.Invocations.Definitions"
            )
            for name, obj in vars(invocations).items():
                if inspect.isclass(obj) and obj.__module__ == invocations.__name__:
                    mapping.setdefault(
                        name, ("CharacterContent.Invocations.Definitions", name)
                    )
        except Exception:
            pass

        # Aliases some hand-written builds use for the spells module.
        mapping.setdefault(
            "SpellDefinitions",
            ("CharacterContent.Spells", "SpellLists as SpellDefinitions"),
        )
        mapping.setdefault(
            "SpellsDefinitions",
            ("CharacterContent.Spells", "SpellLists as SpellsDefinitions"),
        )
        mapping.setdefault("Definitions", ("Core", "Definitions"))

        self._name_to_import = mapping
        return mapping

    # ------------------------------------------------------- level params

    def level_params(self, cls) -> list:
        """[(param name, resolved annotation)] for an attrs level class."""
        params = []
        try:
            hints = typing.get_type_hints(cls, include_extras=True)
        except Exception:
            hints = {}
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
    from Core.Definitions import Ability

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
    try:
        # Resolves quoted annotations (e.g. damage_roll: "WeaponDamageRolls")
        # that inspect.signature leaves as strings.
        hints = typing.get_type_hints(cls.__init__, include_extras=True)
    except Exception:
        hints = {}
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
