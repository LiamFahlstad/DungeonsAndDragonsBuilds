"""Players' summons in a fight without the combat window
(combat/fight/summons.py, Notes/active/combat-ui-refactor-plan.md step 5.3): whose
summon a combatant is, whether there's room for another, what Add
Combatant's "Already summoned..." offers, and the summons an earlier
encounter left out coming back in the next one (until a long rest, for one
that doesn't last until dismissed). Hanna's Drake Companion (one at a time:
another replaces it) and Dessie's Reanimated Companion (none beside it while
it's out), as the Time Loop PR campaign has them."""

from functools import cache

from combat.fight.fight import Fight
from combat.fight.summons import (
    already_summoned_options,
    carry_summons_over,
    owner_summons,
    room_for,
    same_summons,
    summon_owner,
    summon_source,
)
from combat.fight.new_combatant import combatant_from_character
from combat.logs.player_log import SessionType, log_ref
from combat.fight.summoning import (
    CHOICE_KEY,
    FeatureSummoner,
    create,
    feature_summons,
)
from engine.character.character import Character
from engine.spells.summons import SummonContext
from tests._builds import build

DRAKE = "Hanna's Drake Companion"
REANIMATED = "Dessie's Reanimated Companion"


@cache
def _sheet(build_name: str) -> Character:
    return build(build_name)


def _player(build_name: str) -> dict:
    return combatant_from_character(_sheet(build_name))


def _party() -> Fight:
    return Fight(
        characters=[
            _player("Y2024_Artificer_Reanimator_Dessie"),
            _player("Y2024_Ranger_Drakewarden_Hanna"),
        ]
    )


def _member(fight: Fight, name: str) -> dict:
    return next(c for c in fight.characters if c["name"] == name)


def _summoned(fight: Fight, owner: str, feature_name: str, choice=None) -> dict:
    """owner's summon of feature_name, made and put in the fight."""
    player = _member(fight, owner)
    summoner, spec = _spec(player, feature_name)
    taken = {c["name"] for c in fight.characters}
    (summon,) = create(
        player["_stat_block"], summoner, spec, SummonContext(choice=choice), taken
    )
    fight.characters.append(summon)
    return summon


def _spec(player: dict, feature_name: str):
    source = next(
        s
        for s in feature_summons(player["_stat_block"])
        if s.feature.name == feature_name
    )
    return FeatureSummoner(source.feature), source.spec


def test_a_summon_knows_its_owner_and_where_it_came_from():
    fight = _party()
    drake = _summoned(fight, "Hanna", "Drake Companion", "Cold")
    hanna = _member(fight, "Hanna")
    assert summon_owner(fight, drake) is hanna
    assert summon_owner(fight, hanna) is None
    assert owner_summons(fight, hanna) == [drake]
    found = summon_source(fight, drake)
    assert found is not None
    owner, sheet, summoner, spec = found
    assert (owner, summoner.name) == (hanna, "Drake Companion")
    assert same_summons(fight, hanna, summoner, spec) == [drake]


def test_another_drake_replaces_the_one_out():
    fight = _party()
    hanna = _member(fight, "Hanna")
    summoner, spec = _spec(hanna, "Drake Companion")
    assert room_for(fight, hanna, summoner, spec, SummonContext()) == []
    drake = _summoned(fight, "Hanna", "Drake Companion", "Cold")
    assert room_for(fight, hanna, summoner, spec, SummonContext()) == [drake]


def test_no_reanimated_companion_beside_the_one_out():
    fight = _party()
    dessie = _member(fight, "Dessie")
    summoner, spec = _spec(dessie, "Reanimated Companion")
    _summoned(fight, "Dessie", "Reanimated Companion")
    assert room_for(fight, dessie, summoner, spec, SummonContext()) is None


def test_already_summoned_offers_each_summon_with_each_choice():
    labels = [o.label for o in already_summoned_options(_party())]
    assert labels == [
        REANIMATED,
        f"{DRAKE} (Acid)",
        f"{DRAKE} (Cold)",
        f"{DRAKE} (Fire)",
        f"{DRAKE} (Lightning)",
        f"{DRAKE} (Poison)",
    ]


def _played(tmp_path, summons: list[dict], *, long_rest_after: bool) -> tuple:
    """A player log in tmp_path whose one played encounter left `summons`
    out (and a long rest after it, if asked); returns (its path, its data,
    the next encounter's log path, and how the carry-over reads that
    encounter's log: with its summons as it left them, as
    Definitions.read_log rebuilds them)."""
    player_log = tmp_path / "player_logs" / "main_party.json"
    logs = tmp_path / "combat_logs"
    logs.mkdir()
    den = logs / "den.json"
    den.write_text("{}", encoding="utf-8")
    sessions: list[dict] = [{"log": log_ref(player_log, den)}]
    if long_rest_after:
        sessions.append({"type": SessionType.LONG_REST})

    def read_log(path):
        assert path == den.resolve()
        return {"combatants": summons}

    return player_log, {"sessions": sessions}, logs / "lair.json", read_log


def test_the_summons_left_out_come_back_as_they_were_after_their_owners(tmp_path):
    earlier = _party()
    drake = _summoned(earlier, "Hanna", "Drake Companion", "Cold")
    drake["hp"] = 9
    reanimated = _summoned(earlier, "Dessie", "Reanimated Companion")
    player_log, data, lair, read_log = _played(
        tmp_path, [drake, reanimated], long_rest_after=False
    )
    fight = _party()
    carry_summons_over(fight, player_log, data, lair, read_log)
    assert [c["name"] for c in fight.characters] == [
        "Dessie",
        REANIMATED,
        "Hanna",
        DRAKE,
    ]
    carried = _member(fight, DRAKE)
    assert (carried["hp"], carried[CHOICE_KEY]) == (9, "Cold")
    assert carried["stats"]["damage_dealt"] == 0


def test_a_long_rest_ends_a_reanimated_companion_and_rests_a_drake(tmp_path):
    earlier = _party()
    drake = _summoned(earlier, "Hanna", "Drake Companion", "Cold")
    drake["hp"] = 9
    reanimated = _summoned(earlier, "Dessie", "Reanimated Companion")
    player_log, data, lair, read_log = _played(
        tmp_path, [drake, reanimated], long_rest_after=True
    )
    fight = _party()
    carry_summons_over(fight, player_log, data, lair, read_log)
    assert [c["name"] for c in fight.characters] == ["Dessie", "Hanna", DRAKE]
    carried = _member(fight, DRAKE)
    assert carried["hp"] == carried["max_hp"]
