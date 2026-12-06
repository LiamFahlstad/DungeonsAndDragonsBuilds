# Lean encounter logs: rebuild combatants from their definitions

Status: **phase 1 done** (2026-12-06): new logs are written lean and
reopened from the code; old logs still open. Phases 2 and 3 to do. Living
doc: update the status, decisions and open questions as each phase lands.

## Goal

An encounter log (`Combat/Campaigns/<C>/CombatLogs/<id>.json`) records **what
happened** in a fight, not **what the combatants are**. A monster, ally or
summon is defined by its code (`Combat/Monsters/CR_*/`, the campaign's
`encounters.py`, a `SummonSpec`), and a fight that is reopened builds every
combatant from that definition, as it already does for players.

Today the log copies each non-player combatant's whole stat block into
`"combatants"` (every ability, through `MonsterAbility.to_dict`), and
reopening reads it back (`from_dict`, `upgrade_ability_keys`, ...) without
looking at the definition. Supporting that copy, and every older shape of it,
is most of the serialisation code under `Model/Creatures/` and
`Combat/Fight/monster_actions.py`.

## Decisions (the user, 2026-12-06)

1. **Like players.** On a mid-fight save, each non-player combatant is saved
   as *how to rebuild it* plus the same small *fight state* record players
   have (`player_fight_state` / `PLAYER_FIGHT_KEYS`). Nothing from its stat
   block is saved.
2. **HP and the rest come from the events**, as for players: every monster
   change needs its own event (phase 1, step 0).
3. **Summons are rebuilt from their definition**, so a summon carried to a
   later encounter gets its owner's current stats. `Summons.keep_card` goes.
4. **Old logs:** keep reading them at first, then remove that support with
   the steps in phase 3, so the `to_dict`/`from_dict` codec can go.

## The new log shape

```json
"combatants": [
  {"name": "Goblin 2", "from": {"kind": "encounter", "create_name": "Goblin"},
   "position": [4, 7], "spent_abilities": {...}, ...},
  {"name": "Hanna's Drake Companion",
   "from": {"kind": "summon", "owner": "Hanna",
            "source": "feature:Drake Companion", "spec": "Drake Companion",
            "choice": "Fire", "slot": 3},
   "active_effects": [...]},
  {"name": "Barrel", "from": {"kind": "ad hoc", "hp": 10, "ac": 12}}
]
```

(No `hp` or `conditions`: those come from the events. The ad hoc
combatant's `hp` is its definition, its maximum; damage to it is replayed.)

- **`from`**: how to rebuild it. The kinds, one for each way a non-player
  combatant joins a fight today:
  - `encounter`: the encounter's own monsters and allies
    (`CombatScenario.build_combatants()` / `allies()`), matched by name;
  - `party ally`: `scenario.build_party_allies()`;
  - `summon`: `Summons.create` from the owner's sheet, the spec, and the
    choice and slot level it was summoned with;
  - `ad hoc`: one the GM adds by hand mid-fight
    (`turns_mixin`, name/HP/AC only). It has no definition file, so its few
    fields are its definition.
- **Replayed from the events, exactly as for players**: `hp`, `temp_hp`,
  `conditions`, death saves, `spell_slots`, `stats`. These are never saved
  on a non-player combatant; reopening replays the encounter log's
  `round_<n>` events onto the freshly built combatants with the same code
  that replays the party (`Combat/Fight/log.py`'s `apply_replay_action`,
  `credit_source`). Every change to them must therefore be a structured event
  (`action` + `value` + `character`), for monsters as for players.
- **Fight state record**: what replay can't bring back, the monster
  counterpart of `PLAYER_FIGHT_KEYS`: the same keys (effects and timers,
  active spells, concentration checks, position, movement, grapples, speed
  mode, altitude, actions spent, the AC players learnt), plus what only a
  non-player has (`spent_abilities`, `legendary_actions_left`,
  `legendary_resistances_left`, `feature_uses_used`, `max_hp` while a badge
  changes it, `hidden_from_players`, the `max_hp_at_*` / `known_*` player
  knowledge, the summon and ally markers). Every key from the stat-block
  section of `Combat/Fight/combatant.py` is left out. Ideally the list is
  *derived* from `combatant.py` (one place says which keys are fight state),
  not kept by hand as a second list. A key in the record that later gets an
  event of its own moves out of the record, for players and monsters alike.

## Files in the plan

Besides the logging code (`Combat/Fight/log.py`, `Combat/EncounterLogs.py`,
`Combat/PartyAllies.py`, `Combat/Summons.py`, `Combat/Fight/summons.py`,
`Combat/Fight/combatant.py`, the `Combat/CombatUIQt/` mixins), these belong to
the plan (the user, 2026-12-06):

- **`Model/Creatures/MonsterAbilities.py`**: holds the codec
  (`MonsterAbility.to_dict` / `from_dict` and its helpers). Phase 1 may
  change it where the lean format needs it; phase 3 deletes the codec.
  Since `f76e2f53` MonsterAbility and its subclasses are regular classes,
  and `to_dict`/`from_dict`, `builds_its_effects`, `==`, `repr` and
  `replace()` all read a class's arguments with `ability_arguments()` (its
  `__init__` signature). Phase 3 keeps `ability_arguments` for `==`, `repr`
  and `replace()`, and deletes only what the codec alone uses.
- **`Combat/Fight/monster_actions.py`**: `upgrade_ability_keys`,
  `_as_logged`, `_with_reach_and_range`, `upgrade_damage_entries`, the
  readers of old logs. Untouched in phase 1 (old logs still open through
  them); deleted in phase 3.
- **The monster files (`Combat/Monsters/CR_*/`)**: after phase 1 they *are*
  what a saved fight's monsters are, so a reopened fight shows a monster's
  current stat block. A change to a monster now reaches fights in
  progress, which is the point. Renaming or removing one breaks reopening
  a fight that has it (the clear error of phase 1, step 5), and so can
  regenerating a plain `monsters.py` (`generate_monsters.py`) if that
  renames a class. Phase 2's script lists the fights in progress that
  have a monster it can't find. They hold no codec code (no
  `to_dict`/`from_dict`), so phase 3 doesn't touch them.
- **`tests/test_monster_effect_text.py`**: its tests of reading old logs
  (`upgrade_ability_keys`, `MonsterAbility.from_dict`, roughly lines
  270-410) stay through phases 1 and 2 and are deleted in phase 3. Its
  tests of an ability's text against its effects stay.

## Phases

### Phase 1: write and read the lean shape (old logs still open)

0. **Audit the events.** Every place the combat code changes a combatant's
   `hp`, `temp_hp`, `conditions`, death saves, `spell_slots` or `stats`
   must log a structured event that `apply_replay_action` replays to the
   same result, for a monster as for a player (a GM's direct HP edit, a
   badge's damage at turn start, Legendary Resistance, regeneration, ...).
   Add the missing ones. The proof is a test that plays a scripted fight
   (damage, healing, temp HP, conditions on and off, a death save of an NPC
   ally, a spell slot, Undo of a step) and checks that replaying its log
   onto freshly built combatants gives exactly the live state.
1. `record_fight` (`Combat/Fight/log.py`) writes `from` + fight state for each
   non-player combatant, not the full dict.
2. `prepare_log` / `prepared_log` (`Combat/EncounterLogs.py`) write the
   lean shape too: a not-yet-started log holds names and `from` only.
3. `take_combatants_from` rebuilds each combatant from its `from` (one
   function, `combatant_from_definition(entry, scenario, party_sheets)`),
   replays the log's events onto it and lays its fight state record on top. An entry without `from` is an old log:
   it goes through today's `combatant_from_log`, unchanged.
4. `PartyAllies.ally_state` / `_left_fight_as` and summon carry-over
   (`Summons.keep_card`, `carried_state`) read the state record, not the
   stat block.
5. A definition that no longer exists (a renamed monster class, a deleted
   encounter entry) fails the reopen with a clear message naming it, not a
   silent fallback.

Done when: a fight saved mid-combat reopens with the same HP, conditions,
effects, positions and turn, its stat blocks taken from the code (a test
edits a monster's AC between save and reopen and sees the new AC); the
log of a saved fight has no `traits`/`actions`/... keys; the old-log tests
still pass.

**Done** (2026-12-06; tests in `tests/test_lean_encounter_logs.py`, plus
summon carry-over and reopen tests in `tests/test_combat_ui_summons.py`).
How it was built, and what was decided on the way:

- **Where things live.** `Combat/Fight/rebuild.py` (new): `Definitions`
  (the scenario, the party's ally specs, the players' sheets),
  `combatant_from_definition`, `replay_log_onto`, `lay_fight_state`,
  `fight_state` (what `record_fight` writes), `rebuilt_combatants`,
  `expanded`, `ad_hoc_combatant`, `MissingDefinition`.
  `Combat/Fight/replay.py` (new): `apply_replay_action`, `slots_by_level`
  and `SLOT_POOLS`, moved out of `log.py` so the modules that read logs can
  all import them without a cycle (`log.py` still imports the first two,
  so `from Combat.Fight.log import apply_replay_action` keeps working).
  `PlayerLog.round_events` gives a log's structured events in order.
- **The live dict carries its `from`** (`FROM_KEY`, declared in
  `combatant.py`, with `DefinitionKind`): set by `prepared_log`'s entries
  as they're rebuilt, `PartyAllies.mark`, `Summons.create` and
  `ad_hoc_combatant`. `record_fight` writes an entry lean exactly when its
  combatant has one; one without (a combatant handed to `CombatAppQt`
  whole, as tests do, or one an old log held whole) is still saved whole,
  so an old log keeps its old entries until phase 2 converts them. An
  encounter's own ally is kind `encounter` too (found in `allies()`, and
  marked `encounter_ally` as it's built). A summon's `from` also has its
  `source` (`feature:<name>`): `source_for` needs it beside the spec.
- **`from`'s `"start"`** (`START_KEY`): what it started the fight with
  when that isn't its definition's, applied before the events replay.
  Four things set it, none of them an encounter-log event: a party ally
  carried over (`PartyAllies.apply_state`, its `CARRIED_KEYS`), a short
  rest taken before its fight starts (`rest.py`: the rest's events are the
  player log's), a summon carried over
  (`carry_summons_over`: `hp`, `temp_hp`, `conditions`), and Hit Points
  the GM sets on the initiative screen (`hp`, `max_hp`). They happen
  before the fight starts, and an event would make the log a fight in
  progress (`has_round_events`). So `max_hp` isn't in the fight-state
  record: nothing else stores a new one (badges change it through
  `hit_point_maximum`, from `active_effects`, which is in the record).
- **The fight-state keys are derived.** `combatant.py`'s sections are
  TypedDicts of their own (`Built`, `StatBlock`, `PlayerKeys`,
  `FightState`) and `Combatant` is all of them; `FIGHT_STATE_KEYS` is
  `FightState`'s keys but the `"_"` ones, `from` and `REPLAYED_KEYS`
  (`hp`, `temp_hp`, `conditions`, death saves, `spell_slots`, `stats`).
  `visibility_states` and `hidden_from_players` moved into `FightState`:
  the GM changes them. Every fight-state key the dict has is written, and
  on a reopen one the entry lacks is taken off the rebuilt combatant, so
  it's exactly as saved (a revealed monster stays revealed). The record is
  laid only when the log has events: a prepared log's entries have none.
  `PLAYER_FIGHT_KEYS` is unchanged.
- **Replay** (`replay_log_onto`) applies the events on the combatant
  (`character`) with `apply_replay_action` and credits it as a source
  (`credit_source`), as the party's replay does. A summon summoned again
  under the same name in the fight starts over after the last `SUMMON`
  event that names it.
- **The rebuilt dict goes through the codec round trip** (`Summons.as_logged`,
  renamed from `_as_logged` so `rebuild.py` can share it), so the fight
  reads the same shapes (enums as text, abilities re-read) it did when the
  prepared log was read back. Phase 3 drops the round trip with the codec.
- **Carry-overs read lean logs expanded.** `PartyAllies.ally_state` /
  `carry_over` and `carry_summons_over` take a `read_log`; the window
  passes `Definitions.read_log`, which rebuilds a log's party allies and
  summons as it left them (`expanded`), so `_left_fight_as`,
  `carried_state`, `last_seen` and `_earlier_names` read the same keys as
  before. `keep_card` only runs for a summon an old log held whole (Decision
  3); a lean one is built from its owner's sheet, with the choice and slot
  it was summoned with. `join_fight` puts the party's allies between
  encounters in the fight (they're already built).
- **Status of a lean log** (`read_log_status`): a lean entry has no `hp`,
  so whether it's standing comes from its events: down once knocked out
  (`DAMAGE` or `LOSE_HIT_POINTS` with `knockout`), up again when it's
  healed, revived or summoned again.
- **A missing definition** raises `MissingDefinition` naming the combatant
  and what's missing ("Priest is no longer one of the monsters or allies of
  the encounter den ..."); in the window it reaches the uncaught-error
  report. `_load_log_from_path` / `_open_encounter_log` take the scenario
  being loaded (Load Encounter may load one the window's list lacks).
- **Step 0, the events added:** a summon dropping with its owner
  (`summons_die_with`) logs `LOSE_HIT_POINTS` with `temp_delta` and
  `knockout`, which the replay now reads; Concentration that ends with its
  last spell (`clear_concentration_if_unused`, which now takes a Logger)
  logs `REMOVE_CONDITION`, which the party's replay was missing too. The
  audit grepped every write to the replayed keys under `Combat/`; the rest
  already logged a structured event. The proof test plays damage, healing,
  temporary Hit Points, conditions on and off, an NPC ally's death saves,
  a monster's spell slot, a Concentration spell ended early and an Undo,
  and compares the rebuilt combatants with the live ones, key for key.

### Phase 2: convert the existing logs once

A one-off script (`Combat/Tools/convert_encounter_logs.py`, deleted after
its run) rewrites every `CombatLogs/*.json` in every campaign: each
combatant keeps `name`, gets `from`, keeps its fight-state keys and drops the
rest. It writes nothing and reports when it can't find a combatant's
definition (a monster since renamed), so those are fixed by hand
or left to start over. It also rewrites the player-log entries that point at
old logs, if the party-ally carry-over reads them (`ally_state`).

Done when: the script reports every log converted and the combat UI
opens every in-progress fight (the `combat-ui-explore` sweep).

### Phase 3: delete the snapshot support

With no old-shape log left, delete what only existed to read one:

- `MonsterAbility.to_dict` / `from_dict` and their helpers in
  `Model/Creatures/MonsterAbilities.py` (`_ABILITY_DEFAULTS`,
  `_logged_type`, `_ability_types`, `_OLD_DAMAGE_KEYS`, `_with_damage`,
  `_own_fields`, `_plain`, `_EFFECT_FIELDS`, `_decoded`, ...);
- `upgrade_ability_keys`, `_as_logged`, `_with_reach_and_range`,
  `upgrade_damage_entries` (`Combat/Fight/monster_actions.py`), and the
  re-reading of old abilities' fields and effects from text that only old
  logs need (`Combat/Fight/monster_effect_text.py`: check what
  `generate_monsters.py` still uses before deleting);
- `upgrade_stat_block_keys` (`Model/Creatures/MonsterStatText.py`),
  `DamageTypeEntry.from_dict`, `Summons.as_logged` (a fresh summon, and
  `rebuild.py`'s encounter monsters and party allies, no longer need the
  write-then-read round trip);
- the `MonsterAbility` branch of `LogJSONEncoder` / `_encode`;
- `combatant_from_log` and the "no `from`" branch of `take_combatants_from`
  (and of `record_fight`, `read_log_status`'s `_standing`, `expanded`),
  `Summons.keep_card` and its `_NOT_CARD_KEYS`;
- older log keys only monsters had (`Summons.OLD_KEYS`'s `companion_of`, ...)
  once no log holds them.

The tests that build monsters from dicts (about 18 files use
`MonsterAbility.from_dict`, plus the `tests/_combat_ui.py` helper) switch to
building the objects, or to a monster class. Tests that only check the
old-log readings are deleted with the code.

A side effect worth having: abilities and enum fields no longer exist in two
shapes (object/enum when built, dict/text after a reload). That shape split
is the code smell `Combatant`'s docstring warns about.

Done when: none of the names above exist, `run_tests.sh` passes, and the
combat UI sweep is clean.

## Open questions

- **Finished fights.** Do their logs need `combatants` at all? The player
  log and the stats only read events, except `PartyAllies.ally_state`,
  which reads how an ally left the fight. Proposed: keep the lean state
  records; they're small.
- **Numbering.** Answered in phase 1: an encounter's names come from its
  config (`CombatantSpec.names()`: "Goblin 1".."Goblin <count>", by type
  when unnamed), so rebuilding matches by `name` and finds the same goblin.
  Raising a count adds names; lowering it makes the missing one a
  `MissingDefinition`. Summons are numbered as they're made and keep their
  name in the log.
- **A friendlier missing-definition error?** The window shows
  `MissingDefinition` through its uncaught-error report. A dialog offering
  to restart the encounter (or to drop that one combatant) may be kinder.
- **Players' `visibility_states`** aren't in `PLAYER_FIGHT_KEYS`, so a
  player's visibility is lost on a reopen (a non-player's now isn't).
  Add it there?
- **Old not-started logs** (prepared whole, before phase 1) are played
  whole: their entries have no `from`. `prepare_encounters` empties every
  not-started log, so running it once makes them lean; phase 2 could do
  the same.

## Revisions

- 2026-12-06: proposed. Same day: HP, conditions, death saves, slots and
  stats replayed from events (not saved); summons rebuilt from definitions;
  MonsterAbilities.py, monster_actions.py, the monster files and
  test_monster_effect_text.py added ("Files in the plan").
- 2026-12-06: phase 1 done (see its "Done" notes): `from` with a `start`
  for carried and GM-set starting state, `max_hp` there rather than in the
  record, the fight-state keys derived from `combatant.py`'s `FightState`
  section, `rebuild.py` and `replay.py`, two events added in step 0,
  `Summons._as_logged` renamed `as_logged`. Open questions updated.
