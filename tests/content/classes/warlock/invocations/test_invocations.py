"""content/classes/warlock/invocations/: every Eldritch Invocation in invocations.json
(read directly, not through the factory) is named, in the tier
invocation_names.py gives it."""

import json
import pytest
import content.classes.warlock.invocations.invocation_names as InvocationDefs
from content.classes.warlock.invocations.invocation_factory import InvocationFactory

INVOCATIONS_JSON = "content/classes/warlock/invocations/invocations.json"


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Invocations: data integrity between invocation_names.py tiers and invocations.json
# ---------------------------------------------------------------------------

INVOCATION_TIERS = {
    "InvocationsLevel0": 0,
    "InvocationsLevel2": 2,
    "InvocationsLevel5": 5,
    "InvocationsLevel7": 7,
    "InvocationsLevel9": 9,
    "InvocationsLevel12": 12,
    "InvocationsLevel15": 15,
}


class TestInvocationDataIntegrity:
    def test_every_invocation_tier_matches_its_json_level(self):
        data = _load_json(INVOCATIONS_JSON)
        mismatches = []
        for enum_name, expected_level in INVOCATION_TIERS.items():
            enum_cls = getattr(InvocationDefs, enum_name)
            for m in enum_cls:
                record = data.get(m.value)
                if record is None:
                    mismatches.append((enum_name, m.value, "missing from JSON"))
                elif record["level"] != expected_level:
                    mismatches.append(
                        (enum_name, m.value, record["level"], expected_level)
                    )
        assert mismatches == []

    def test_no_invocation_missing_from_definitions_enums(self):
        """Every invocation in the JSON must be reachable through one of the
        invocation_names.py tier enums (otherwise it could never be selected)."""
        data = _load_json(INVOCATIONS_JSON)
        all_enum_values = set()
        for enum_name in INVOCATION_TIERS:
            enum_cls = getattr(InvocationDefs, enum_name)
            all_enum_values |= {m.value for m in enum_cls}
        assert set(data.keys()) - all_enum_values == set()

    def test_no_duplicate_invocation_across_tiers(self):
        seen = []
        for enum_name in INVOCATION_TIERS:
            enum_cls = getattr(InvocationDefs, enum_name)
            seen.extend(m.value for m in enum_cls)
        assert len(seen) == len(set(seen))

    # Pact-gated invocations: the PHB requires a specific Pact Boon before
    # these can be selected. This only checks the JSON's own prerequisite
    # text is correct/self-consistent; add_invocation() does not actually
    # enforce these prerequisites anywhere (see report).
    @pytest.mark.parametrize(
        "invocation_name,required_pact_text",
        [
            ("Thirsting Blade", "Pact of the Blade"),
            ("Eldritch Smite", "Pact of the Blade"),
            ("Lifedrinker", "Pact of the Blade"),
            ("Investment of the Chain Master", "Pact of the Chain"),
            ("Gift of the Protectors", "Pact of the Tome"),
            ("Devouring Blade", "Thirsting Blade"),
        ],
    )
    def test_pact_gated_invocation_prerequisite_text(
        self, invocation_name, required_pact_text
    ):
        data = _load_json(INVOCATIONS_JSON)
        assert required_pact_text in data[invocation_name]["prerequisite"]

    def test_warlock_level_gated_invocation_prerequisite_text(self):
        """Spot check: every tiered invocation's prerequisite text names the
        correct minimum Warlock level (except the three at-will Pact Boons
        and Armor of Shadows/Eldritch Mind, which have no prerequisite)."""
        data = _load_json(INVOCATIONS_JSON)
        for enum_name, level in INVOCATION_TIERS.items():
            if level == 0:
                continue
            enum_cls = getattr(InvocationDefs, enum_name)
            for m in enum_cls:
                prereq = data[m.value]["prerequisite"]
                assert (
                    f"Level {level}+ Warlock" in prereq
                ), f"{m.value} (tier {level}) prerequisite text is {prereq!r}"


# ---------------------------------------------------------------------------
# Invocation.description: named paragraphs on lines of their own
# ---------------------------------------------------------------------------


def test_every_named_paragraph_starts_its_own_line():
    # Investment of the Chain Master, Player's Handbook 2024: five named
    # benefits, each its own paragraph after the opening sentence.
    lines = InvocationFactory.create("Investment of the Chain Master").description
    assert lines.split("\n")[1::2] == [
        "Aerial or Aquatic:",
        "Quick Attack:",
        "Necrotic or Radiant Damage:",
        "Your Save DC:",
        "Resistance:",
    ]


def test_a_full_stop_after_a_link_is_not_a_paragraph_name():
    # Pact of the Chain, Player's Handbook 2024: one paragraph; its list of
    # special forms ends "Sprite, or Venomous Snake." before "Additionally".
    description = InvocationFactory.create("Pact of the Chain").description
    assert "\n" not in description
    assert "Sprite, or Venomous Snake. Additionally, when you" in description
