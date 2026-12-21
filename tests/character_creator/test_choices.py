"""The class pickers' choices (CHOICES in character_creator/registry.py):
every base class a Creator parameter is annotated with has an entry, and each
entry's list names every choice its modules define."""

import sys
from types import ModuleType

import pytest

from character_creator.registry import (
    CHOICES,
    EditorKind,
    get_registry,
    resolve_annotation,
    signature_params,
)
from tests._source_sweep import classes_defined_in


def _annotations_the_creator_edits() -> list:
    """The parameter annotations of every class, subclass and species the
    Creator builds: its starter args and the level classes' fields."""
    registry = get_registry()
    annotations = []
    infos = []
    for character_class, class_info in registry.classes().items():
        infos += [class_info, *registry.subclasses_for(character_class).values()]
    for info in infos:
        annotations += [a for _, a, _ in signature_params(info.args_class)]
        for level_class in info.level_classes.values():
            annotations += [a for _, a, _ in registry.level_params(level_class)]
    for info in registry.species().values():
        annotations += [a for _, a, _ in signature_params(info.cls)]
    return annotations


def _picked_bases() -> set[type]:
    """Every base class a class picker opens with: the annotations above, then
    the parameters of each choice a picker offers, through lists and dicts."""
    bases: set[type] = set()
    pending = _annotations_the_creator_edits()
    while pending:
        annotation = pending.pop()
        if annotation is None:
            continue
        resolved = resolve_annotation(annotation)
        if resolved.kind in (EditorKind.LIST, EditorKind.DICT):
            items = resolved.payload
            pending += list(items) if resolved.kind == EditorKind.DICT else [items]
        elif resolved.kind == EditorKind.CLASS and resolved.payload not in bases:
            base = resolved.payload
            bases.add(base)
            for choice in CHOICES.get(base, ()):
                pending += [a for _, a, _ in signature_params(choice)]
    return bases


def test_every_picked_base_has_choices():
    missing = sorted(
        f"{base.__module__}.{base.__qualname__}"
        for base in _picked_bases()
        if base not in CHOICES
    )
    assert not missing, f"Add {missing} to CHOICES in character_creator/registry.py"


def _modules_of(base: type, choices: tuple[type, ...]) -> list[ModuleType]:
    """The base's own module and each module its choices come from."""
    names = dict.fromkeys([base.__module__, *(c.__module__ for c in choices)])
    return [sys.modules[name] for name in names]


@pytest.mark.parametrize("base", list(CHOICES), ids=lambda base: base.__name__)
def test_each_list_names_every_choice_its_modules_define(base):
    choices = CHOICES[base]
    for module in _modules_of(base, choices):
        missing = [
            cls.__name__
            for cls in classes_defined_in(module, base)
            if cls not in choices
        ]
        assert not missing, (
            f"Add {missing} to {module.__name__}'s list of {base.__name__}"
            " choices (CHOICES in character_creator/registry.py)"
        )
