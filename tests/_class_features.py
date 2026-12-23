"""What the class-feature tests share: every class and subclass built with
the Creator's defaults, once per session, and the features only a pick
between classes grants (tests/content/classes/test_granted_features.py
checks them; tests/content/test_improved_descriptions_render.py renders
them)."""

import functools

from character_creator.registry import CHOICES
from content.classes.catalog import CLASSES, SUBCLASSES

# CHOSEN lives with the helper, so the class handouts can read it too.
from content.classes.default_builds import CHOSEN, DefaultBuild, build_with_defaults

__all__ = ["CHOSEN", "default_builds"]


@functools.cache
def default_builds() -> tuple[DefaultBuild, ...]:
    """Every class and subclass built to level 20 with the Creator's
    defaults, once per test session (about 3 seconds)."""
    return tuple(build_with_defaults(entry, CHOICES) for entry in CLASSES + SUBCLASSES)
