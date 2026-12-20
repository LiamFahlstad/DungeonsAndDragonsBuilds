"""Granted features and the extension tree they form.

A feature is granted plainly (a card of its own) or as an extension of
another feature (a rider or upgrade shown on the parent's card). Extensions
are declared, not attached: ExtensionTree finds each extension's parent from
the complete set of grants, so parent and extension may be granted in either
order.
"""

from enum import Enum
from typing import Optional, Sequence

import attr

from rules.abilities import Ability
from engine.records.grant_stamp import GrantStamp
from engine.features.feature import Feature


class IfParentMissing(Enum):
    """What happens to an extension whose parent isn't granted."""

    # The build is wrong: raise.
    ERROR = "error"
    # Leave it out: an upgrade to whichever of two choices was made.
    DROP = "drop"
    # Show it as a feature of its own.
    STANDALONE = "standalone"


@attr.s(frozen=True, auto_attribs=True, eq=False)
class FeatureGrant:
    """One granted feature, stamped with where it came from.

    extends: None for a feature with a card of its own; otherwise the parent
    it extends. A feature type (matched with isinstance against the plain
    grants: exactly one must match) or a granted feature instance."""

    feature: Feature
    stamp: GrantStamp = GrantStamp()
    extends: type | Feature | None = None
    if_missing: IfParentMissing = IfParentMissing.ERROR
    # The character's spellcasting ability when the feature was granted: the
    # one its granted_spells() use unless they name their own.
    spell_casting_ability: Optional[Ability] = None


class ExtensionTree:
    """Which feature each extension extends, resolved from every grant."""

    def __init__(
        self,
        children: dict[int, list[Feature]],
        standalone: list[Feature],
    ):
        # {id(parent): [extension, ...]}, in grant order.
        self._children = children
        # Extensions whose parent isn't granted, shown as features of their
        # own (IfParentMissing.STANDALONE).
        self.standalone = standalone

    @classmethod
    def resolve(cls, feature_grants: list[FeatureGrant]) -> "ExtensionTree":
        """Raises if an extension's parent isn't granted (unless if_missing
        says otherwise), or if a parent type matches more than one plain
        grant."""
        plain_features = [g.feature for g in feature_grants if g.extends is None]
        extensions = [g.feature for g in feature_grants if g.extends is not None]
        granted_ids = {id(g.feature) for g in feature_grants}
        children: dict[int, list[Feature]] = {}
        standalone: list[Feature] = []
        for grant in feature_grants:
            if grant.extends is None:
                continue
            parent = _find_parent(grant, plain_features, granted_ids, extensions)
            if parent is not None:
                children.setdefault(id(parent), []).append(grant.feature)
            elif grant.if_missing == IfParentMissing.STANDALONE:
                standalone.append(grant.feature)
        return cls(children, standalone)

    def children_of(self, feature: Feature) -> list[Feature]:
        """The extensions granted onto `feature`, in grant order."""
        return self._children.get(id(feature), [])


def _find_parent(
    extension: FeatureGrant,
    plain_features: list[Feature],
    granted_ids: set[int],
    extensions: Sequence[Feature] = (),
) -> Optional[Feature]:
    """The granted feature `extension` extends, or None if it isn't granted
    and if_missing allows that. A parent named by type is a plain feature,
    or, when none is of that type, another extension (Physician's Touch
    extends Hand of Harm, itself an extension of Monk's Focus)."""
    parent = extension.extends
    if isinstance(parent, type):
        label = parent.__name__
        matches = [f for f in plain_features if isinstance(f, parent)]
        if not matches:
            matches = [
                f
                for f in extensions
                if isinstance(f, parent) and f is not extension.feature
            ]
    else:
        assert parent is not None
        label = parent.name
        matches = [parent] if id(parent) in granted_ids else []

    if len(matches) > 1:
        raise ValueError(
            f"{extension.feature.name} extends {label}, but {len(matches)} "
            "granted features match it - extend a specific instance instead."
        )
    if matches:
        return matches[0]
    if extension.if_missing == IfParentMissing.ERROR:
        raise ValueError(
            f"{extension.feature.name} extends {label}, which isn't granted."
        )
    return None
