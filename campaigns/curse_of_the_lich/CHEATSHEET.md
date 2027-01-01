# Curse of the Lich — Cheat Sheet

Run from the repo root. The commands work the same in PowerShell and Git Bash.
Everything for this campaign lives in `campaigns/curse_of_the_lich/`:

- `encounters.py`: the party and every encounter (monsters, allies, who takes
  part). The format is in [../ENCOUNTERS.md](../ENCOUNTERS.md).
- `combat_logs/<encounter id>.json`: one log per encounter, an empty `{}` until
  the encounter is opened, which sets it up from `encounters.py`; then every
  detail of its fight.
- `player_logs/main_party.json`: where the party has been (encounters, short and
  long rests). The party's current HP, conditions and slots are replayed from
  the encounter logs since the last long rest.

Both logs stay on this machine (git ignores them). The party's state comes
from them, so copy `combat_logs/` and `player_logs/` to keep the campaign safe.

## Adding or changing an encounter

1. Edit `encounters.py`.
2. Check it (the whole config first, writing nothing if it's wrong), which
   empties the logs of fights not started yet:

```
python -m tools.prepare_encounters --campaign curse_of_the_lich
```

A log whose fight hasn't started becomes `{}`, and the changed config sets it up
when the encounter is opened; one in progress or ended is left alone.

## Between encounters

```
python run_combat_simulator.py --player-log campaigns/curse_of_the_lich/player_logs/main_party.json
```

The window shows the party as they are now. **Load Encounter...** (Ctrl+O)
lists every encounter with how far its fight got ("Ready", "Round 4, 5 of 9
standing", or "Ended in round 5"), with its description,
difficulty, players and monsters. **Short Rest...** and **Long Rest** rest the
party; they also work with an encounter loaded but not started, so the party
can rest before it. Between encounters the party's cards are shown with no
turns, and what's done to them (spells, heals, damage, ...) is logged to
`combat_logs/between_encounters/`, listed in the player log.

## Encounters

| Encounter | Players | Command |
|---|---|---|
| Ashelm Church (ended) | original party | `python run_combat_simulator.py --scenario ashelm_church --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Goblin Scouting Party (in progress, round 4) | Edmund, Clover, Kivi | `python run_combat_simulator.py --scenario goblin_scouting_party --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Goblin Warband Ambush (moderate) | original party | `python run_combat_simulator.py --scenario goblin_warband_ambush --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Wrath of Durmor (high) | original party | `python run_combat_simulator.py --scenario wrath_of_durmor --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Black Tongues Skirmish | post Kivi death | `python run_combat_simulator.py --scenario black_tongues_skirmish --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Yellow Capes Patrol | post Kivi death | `python run_combat_simulator.py --scenario yellow_capes_patrol --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Black Tongues Ritual | post Kivi death | `python run_combat_simulator.py --scenario black_tongues_ritual --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Yellow Capes' Last Stand | post Kivi death | `python run_combat_simulator.py --scenario yellow_capes_last_stand --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| The Mouth That Walks | post Kivi death | `python run_combat_simulator.py --scenario mouth_that_walks --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| The Curse-Broken Horde (moderate) | post Kivi death | `python run_combat_simulator.py --scenario curse_broken_horde --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Cursed Braud and Marda (moderate) | everyone but Kivi | `python run_combat_simulator.py --scenario cursed_braud_and_marda --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |
| Cursed Harald (high) | everyone but Kivi | `python run_combat_simulator.py --scenario cursed_harald --player-log campaigns/curse_of_the_lich/player_logs/main_party.json` |

Or open the party between encounters and pick one with Load Encounter.

- **Original party**: Obmar, Edmund, Clover, Gabriel, Thum, Kivi. **Post Kivi
  death**: the same with Plös instead of Kivi (`ORIGINAL_PARTY` and
  `POST_KIVI_DEATH` in `encounters.py`).
- Who takes part comes from `encounters.py` (`players=`); change it there and
  run the check above, before the fight starts.
- If an encounter's log holds a fight in progress, the window asks first:
  **Continue Encounter** picks it up where it stopped; **Restart Encounter**
  undoes it (fresh monsters from the config, its line leaves the player log,
  and the party is as they were before it; the old log is kept
  as `combat_logs/<id>_restarted_<timestamp>.json`).
- **End Encounter** marks the fight ended (`ended_at`, in its log and on its
  player-log line) and goes back to the party between encounters. Continuing
  it later reopens it.
- The goblin encounters bring a friendly NPC, **Greypaw (Ally)**. `--difficulty`
  subtracts allies' XP from the monsters' XP and rates the fight on that net
  value (the monsters-only rating is printed too), against the players taking
  part:

```
python run_combat_simulator.py --scenario goblin_warband_ambush --difficulty
```

## Rests and stats

```
python run_combat_simulator.py --player-log campaigns/curse_of_the_lich/player_logs/main_party.json --rest short
python run_combat_simulator.py --player-log campaigns/curse_of_the_lich/player_logs/main_party.json --rest long
python -m tools.create_player_statistics_report
```

A short rest records its heals and regained features on its own line in the
player log; a long rest is a line of its own. The stats report writes
`player_statistics_report.html` into this folder. It covers every session,
including those before long rests (and the older
`player_logs/main_party_long_rest_*.json` archives).
