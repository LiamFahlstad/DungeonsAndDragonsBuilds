"""A feature's origin label, the category a player reads on its card ("Bard
Level 9", "Human Trait"): its own `origin` text, made to agree with where the
character granted it. The sheets and the combat simulator both show it."""

import re

from engine.character.character import Character
from engine.features.feature import Feature
from engine.records.grant_stamp import GrantStamp

# An origin label naming the level it's granted at: "Bard Level 3",
# "Oath of Glory Paladin Level 7" (not "General Feat Level 4+").
LEVEL_LABEL = re.compile(r"^(.*\S)\s+Level (\d+)$")


def feature_label(feature: Feature, character: Character) -> str:
    """The origin label on a feature's card ("Bard Level 9"): its own `origin`
    text, made to agree with where `character` granted it. A feature the
    character didn't grant keeps `origin`."""
    if not character.has_granted(feature):
        return feature.origin or ""
    return _label_for(feature, character.stamp_of(feature))


def _label_for(feature: Feature, stamp: GrantStamp) -> str:
    """A feat or boon taken at a class level reads "<class> Level N". A
    "... Level N" origin takes its level from the stamp; an empty one becomes
    "<class> Level N" for a class grant; anything else ("Human Trait",
    "Maneuver") is kept as written."""
    if feature.labeled_by_class_level and stamp.kind.is_class_level:
        return f"{stamp.granted_by} Level {stamp.level}"
    origin = feature.origin or ""
    match = LEVEL_LABEL.match(origin)
    if match:
        return f"{match.group(1)} Level {stamp.level}"
    if not origin and stamp.kind.is_class_level:
        return f"{stamp.granted_by} Level {stamp.level}"
    return origin
