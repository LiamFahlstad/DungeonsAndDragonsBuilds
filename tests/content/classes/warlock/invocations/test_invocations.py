"""content/classes/warlock/invocations/: every Eldritch Invocation in invocations.json
(read directly, not through the factory) is named, in the tier
invocation_names.py gives it."""

import json
import pytest
import content.classes.warlock.invocations.invocation_names as InvocationDefs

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
