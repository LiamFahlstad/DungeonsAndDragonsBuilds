"""Setting a simulated fight up (combat/simulation/setup.py): who takes
part, the monster counts a variant changes, and fresh combatants for every
run from characters built once. Qt-free."""

import pytest

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
    Y2024RogueArcaneTricksterThumSchtockCharacterBuilder as Thum,
)
from combat.encounters.basic_stat_blocks import Pirate, Priest, Tiger
from combat.encounters.config import (
    CombatantSpec,
    EncounterSpec,
    PartySpec,
    UnknownPlayer,
)
from combat.fight.health import ALIVE, DEAD, DYING, death_state
from combat.lasting_effects.sides import on_party_side
from combat.simulation.setup import Lineup, fresh_combatants, set_up

# The party: two characters and a hireling who travels with them.
PARTY = PartySpec(
    members=[Thum, Ymira], allies=[CombatantSpec(Priest, name="Brother Ansel")]
)
CHARACTERS = [Thum().build(), Ymira().build()]
ENCOUNTER = EncounterSpec(
    id="docks",
    title="The Docks",
    monsters=[CombatantSpec(Pirate, count=2), CombatantSpec(Tiger, "Ship's Cat")],
    allies=[CombatantSpec(Priest, name="Harbour Priest")],
)


def names(combatants: list[dict]) -> list[str]:
    return [char["name"] for char in combatants]


def run(lineup: Lineup = Lineup(), encounter: EncounterSpec = ENCOUNTER) -> list[dict]:
    return fresh_combatants(set_up(encounter, PARTY, CHARACTERS, lineup))


def test_everyone_takes_part_in_the_window_s_order():
    assert names(run()) == [
        "Thum Schtock",
        "Ymira Skullcrusher",
        "Brother Ansel (Priest)",
        "Harbour Priest (Priest)",
        "Pirate 1 (Pirate)",
        "Pirate 2 (Pirate)",
        "Ship's Cat (Tiger)",
    ]


def test_the_party_s_side_is_players_and_allies():
    sides = {char["name"]: on_party_side(char) for char in run()}
    assert sides == {
        "Thum Schtock": True,
        "Ymira Skullcrusher": True,
        "Brother Ansel (Priest)": True,
        "Harbour Priest (Priest)": True,
        "Pirate 1 (Pirate)": False,
        "Pirate 2 (Pirate)": False,
        "Ship's Cat (Tiger)": False,
    }


def test_every_run_starts_at_full_hit_points_and_alive():
    for char in run():
        assert char["hp"] == char["max_hp"] > 0
        assert death_state(char) == ALIVE


def test_a_run_s_damage_does_not_reach_the_next_run():
    setup = set_up(ENCOUNTER, PARTY, CHARACTERS, Lineup())
    first = fresh_combatants(setup)
    for char in first:
        char["hp"] = 0
        char["conditions"].append("Prone")
        char["stats"]["damage_taken"] = 99
    second = fresh_combatants(setup)
    for char in second:
        assert char["hp"] == char["max_hp"] > 0
        assert "Prone" not in char["conditions"]
        assert char["stats"]["damage_taken"] == 0


def test_a_run_s_spell_slots_do_not_reach_the_next_run_or_the_sheet():
    # Ymira, a Barbarian, has no spellcasting: her sheet's slot table is
    # empty, and stays so whatever a run writes into its own.
    setup = set_up(ENCOUNTER, PARTY, CHARACTERS, Lineup(left_out=("Thum",)))
    sheet_before = dict(CHARACTERS[1].spell_slots)
    fresh_combatants(setup)[0]["spell_slots"][1] = 1
    assert fresh_combatants(setup)[0]["spell_slots"] == sheet_before
    assert CHARACTERS[1].spell_slots == sheet_before


def test_at_0_hit_points_only_the_party_s_ally_makes_death_saving_throws():
    # A player and a party ally make Death Saving Throws at 0 Hit Points;
    # an NPC or monster that doesn't is dead.
    states = {}
    for char in run():
        char["hp"] = 0
        states[char["name"]] = death_state(char)
    assert states == {
        "Thum Schtock": DYING,
        "Ymira Skullcrusher": DYING,
        "Brother Ansel (Priest)": DYING,
        "Harbour Priest (Priest)": DEAD,
        "Pirate 1 (Pirate)": DEAD,
        "Pirate 2 (Pirate)": DEAD,
        "Ship's Cat (Tiger)": DEAD,
    }


def test_the_characters_are_built_once_for_every_run():
    setup = set_up(ENCOUNTER, PARTY, CHARACTERS, Lineup())
    for _ in range(2):
        sheets = [
            c["_stat_block"] for c in fresh_combatants(setup) if c.get("_is_player")
        ]
        assert sheets[0] is CHARACTERS[0] and sheets[1] is CHARACTERS[1]


def test_left_out_by_part_of_a_name():
    lineup = Lineup(left_out=("ymira", "Ansel"))
    assert names(run(lineup))[:2] == ["Thum Schtock", "Harbour Priest (Priest)"]


def test_the_encounter_s_players_still_choose_who_takes_part():
    only_thum = EncounterSpec(id="alone", title="Alone", players=["Thum"])
    assert names(run(encounter=only_thum)) == ["Thum Schtock"]
    with pytest.raises(UnknownPlayer):
        run(Lineup(left_out=("Ymira",)), encounter=only_thum)


def test_left_out_naming_no_one_is_refused():
    with pytest.raises(UnknownPlayer):
        run(Lineup(left_out=("Gandalf",)))


def test_counts_change_a_line_by_its_name_or_its_stat_block():
    lineup = Lineup(counts={"Pirate": 3, "Ship's Cat": 2})
    monsters = [c for c in run(lineup) if not on_party_side(c)]
    assert names(monsters) == [
        "Pirate 1 (Pirate)",
        "Pirate 2 (Pirate)",
        "Pirate 3 (Pirate)",
        "Ship's Cat 1 (Tiger)",
        "Ship's Cat 2 (Tiger)",
    ]


def test_a_count_of_0_leaves_the_line_out():
    monsters = [c for c in run(Lineup(counts={"Pirate": 0})) if not on_party_side(c)]
    assert names(monsters) == ["Ship's Cat (Tiger)"]


@pytest.mark.parametrize(
    "counts",
    [{"Tiger": 1}, {"Kraken": 1}, {"Pirate": -1}],
    ids=["the stat block of a named line", "no such line", "below 0"],
)
def test_a_count_that_names_no_line_or_is_below_0_is_refused(counts):
    with pytest.raises(ValueError):
        run(Lineup(counts=counts))


def test_a_count_naming_two_lines_is_refused():
    twice = EncounterSpec(
        id="twice",
        title="Twice",
        monsters=[CombatantSpec(Pirate), CombatantSpec(Pirate)],
    )
    with pytest.raises(ValueError):
        run(Lineup(counts={"Pirate": 2}), encounter=twice)
