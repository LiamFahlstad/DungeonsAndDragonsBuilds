"""Every feature class a class's or subclass's modules define is granted by
exactly one class or subclass at some level (explicit-over-implicit plan,
Step 7). What a class grants is read from its level builders, built to
level 20 with the Creator's defaults (content/classes/default_builds.py);
it isn't written down a second time."""

import typing

import pytest

from character_creator.registry import CHOICES
from content.classes.catalog import CLASSES, SUBCLASSES
from content.classes.class_builder import ClassEntry, SubclassEntry
from engine.features.feature import Feature
from tests._class_features import CHOSEN, default_builds
from tests._source_sweep import classes_defined_in, modules_under

# Feature classes no level builder grants, each with the discovered issue
# (Notes/discovered-issues.md) that says why. This list may only shrink:
# a new feature nothing grants is granted, deleted, or listed in CHOSEN.
KNOWN_GAPS: dict[str, str] = {
    # The Psion has no CharacterClass member and no catalog entry.
    **dict.fromkeys(
        (
            "content.classes.psion.psion_features.PsionicPower",
            "content.classes.psion.psion_features.SubtleTelekinesis",
            "content.classes.psion.psion_features.PsionicDiscipline",
            "content.classes.psion.psion_features.PsionicRestoration",
            "content.classes.psion.psion_features.PsionicSurge",
            "content.classes.psion.psion_features.PsionicReserves",
            "content.classes.psion.psion_features.EpicBoon",
            "content.classes.psion.psion_features.EnkindledLifeForce",
            "content.classes.psion.subclasses.psion_metamorph.MetamorphSpells",
            "content.classes.psion.subclasses.psion_metamorph.MutableForm",
            "content.classes.psion.subclasses.psion_metamorph.OrganicWeapons",
            "content.classes.psion.subclasses.psion_metamorph.FleshWeaver",
            "content.classes.psion.subclasses.psion_metamorph.ImprovedMutableForm",
            "content.classes.psion.subclasses.psion_metamorph.LifeBendingWeapons",
            "content.classes.psion.subclasses.psion_psykinetic.StrongerTelekinesis",
            "content.classes.psion.subclasses.psion_psykinetic.TelekineticTechniques",
            "content.classes.psion.subclasses.psion_psykinetic.DestructiveTrance",
            "content.classes.psion.subclasses.psion_psykinetic.ReboundingField",
            "content.classes.psion.subclasses.psion_psykinetic.EnhancedTelekineticCrush",
            "content.classes.psion.subclasses.psion_psykinetic.HeightenedTelekinesis",
            "content.classes.psion.subclasses.psion_telepath.MindInfiltrator",
            "content.classes.psion.subclasses.psion_telepath.TelepathicDistraction",
            "content.classes.psion.subclasses.psion_telepath.BulwarkMind",
            "content.classes.psion.subclasses.psion_telepath.PotentThoughts",
            "content.classes.psion.subclasses.psion_telepath.TelepathicBolstering",
            "content.classes.psion.subclasses.psion_telepath.ScrambleMinds",
        ),
        "DI-190",
    ),
    # Domain and Oath spells: the levels grant the spells with add_spell.
    **dict.fromkeys(
        (
            "content.classes.cleric.subclasses.cleric_grave.GraveDomainSpells",
            "content.classes.cleric.subclasses.cleric_knowledge.KnowledgeDomainSpells",
            "content.classes.cleric.subclasses.cleric_life.LifeDomainSpells",
            "content.classes.cleric.subclasses.cleric_light.LightDomainSpells",
            "content.classes.cleric.subclasses.cleric_trickery.TrickeryDomainSpells",
            "content.classes.cleric.subclasses.cleric_war.WarDomainSpells",
            "content.classes.paladin.subclasses.paladin_ancients.OathOfTheAncientsSpells",
            "content.classes.paladin.subclasses.paladin_devotion.OathOfDevotionSpells",
            "content.classes.paladin.subclasses.paladin_genies.GenieSpells",
            "content.classes.paladin.subclasses.paladin_glory.GlorySpells",
            "content.classes.paladin.subclasses.paladin_vengeance.OathOfVengeanceSpells",
        ),
        "DI-191",
    ),
    # Superseded by another feature, or read only as another's text.
    **dict.fromkeys(
        (
            "content.classes.bard.bard_features.ExpertiseLevel9",
            "content.classes.druid.druid_features.AdditionalWildShapeForms",
            "content.classes.fighter.fighter_features.EpicBoon",
            "content.classes.fighter.subclasses.fighter_battle_master.CombatSuperiority",
            "content.classes.monk.monk_features.UnarmoredDefenseText",
            "content.classes.paladin.paladin_features.FightingStyle",
            "content.classes.paladin.paladin_features.AbjureFoes",
        ),
        "DI-192",
    ),
    # Public, non-abstract bases of the real options.
    **dict.fromkeys(
        (
            "content.classes.fighter.maneuvers.Maneuver",
            "content.classes.fighter.subclasses.fighter_arcane_archer.ArcaneShotOption",
            "content.classes.druid.wild_shape_forms.WildShapeBoost",
        ),
        "DI-193",
    ),
}


def _path(cls: type) -> str:
    return f"{cls.__module__}.{cls.__qualname__}"


def _entry_name(entry: ClassEntry | SubclassEntry) -> str:
    if isinstance(entry, SubclassEntry):
        return f"{entry.character_class.value} subclass {entry.subclass.value}"
    return entry.character_class.value


def class_package_features() -> tuple[type[Feature], ...]:
    """The public, non-abstract Feature classes defined in a class's own
    package (content/classes/<class>/), its subclasses' included. The shared
    modules beside the packages (spell_slots, class_proficiencies, ...) serve
    every class and are left out."""
    return tuple(
        feature
        for module in modules_under("content.classes")
        if len(module.__name__.split(".")) > 3
        for feature in classes_defined_in(module, Feature)
    )


def _picked_options() -> dict[type, str]:
    """Each option of a class pick a level makes from a list (a Maneuver
    from MANEUVERS), with the first level field that offers it."""
    options: dict[type, str] = {}
    for entry in CLASSES + SUBCLASSES:
        for level_class in entry.levels.values():
            for name, annotation in typing.get_type_hints(level_class).items():
                # An optional pick is annotated `Base | None`.
                for base in typing.get_args(annotation) or (annotation,):
                    if isinstance(base, type) and base in CHOICES:
                        for option in CHOICES[base]:
                            options.setdefault(option, f"{level_class.__name__}.{name}")
    return options


def _granters() -> dict[type, list[str]]:
    granters: dict[type, list[str]] = {}
    for build in default_builds():
        for feature in build.features():
            granters.setdefault(feature, []).append(_entry_name(build.entry))
    return granters


def test_every_class_feature_is_granted_by_exactly_one_class_or_subclass():
    granters = _granters()
    options = _picked_options()
    problems = []
    for feature in class_package_features():
        by = granters.get(feature, [])
        if len(by) > 1:
            problems.append(
                f"{_path(feature)} is granted by {', '.join(by)}: a feature "
                f"belongs to one class or subclass. Define it once per owner, "
                f"or grant it from the one that owns it."
            )
        elif not by and feature not in CHOSEN and feature not in options:
            if _path(feature) not in KNOWN_GAPS:
                problems.append(
                    f"{_path(feature)} is granted by no class or subclass at "
                    f"levels 1-20 with the Creator's default choices. Grant it "
                    f"in a level's add_features, delete it if it is dead code, "
                    f"or, if only a pick between classes grants it, add it to "
                    f"CHOSEN with that pick."
                )
    assert not problems, "\n".join(problems)


def test_known_gaps_are_still_gaps():
    """A gap that was fixed leaves KNOWN_GAPS (and its DI is marked fixed)."""
    defined = {_path(feature): feature for feature in class_package_features()}
    granters = _granters()
    stale = [
        f"{path} ({issue})"
        for path, issue in KNOWN_GAPS.items()
        if path not in defined or defined[path] in granters
    ]
    assert not stale, (
        "No longer a gap (granted now, or gone): remove from KNOWN_GAPS and "
        "mark the issue fixed:\n" + "\n".join(stale)
    )


@pytest.mark.parametrize(
    "feature", list(CHOSEN), ids=lambda feature: feature.__qualname__
)
def test_each_chosen_feature_names_a_real_pick_the_default_build_skips(feature):
    pick = CHOSEN[feature]
    annotation = typing.get_type_hints(pick.level_class)[pick.field]
    assert pick.choice in typing.get_args(annotation), (
        f"{pick.level_class.__name__}.{pick.field} doesn't offer "
        f"{pick.choice.__name__}: fix CHOSEN[{feature.__qualname__}]."
    )
    assert feature not in _granters(), (
        f"{feature.__qualname__} is granted by a default build now: remove it "
        f"from CHOSEN."
    )
