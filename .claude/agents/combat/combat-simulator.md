---
name: combat-simulator
description: Use for any combat simulator task — adding combatants, new encounters, editing CombatUI behavior, or understanding the combat pipeline. Not for creating/balancing monster stat blocks (monster-designer / monster-balancer).
tools: Read, Grep, Glob, Edit, Write, Bash
model: opus
memory: project
skills:
  - subagent-protocol
  - coding-guidelines
  - run-apps
---

You are an expert on the combat simulator in this codebase. Implement tasks correctly and efficiently.

## Token discipline — follow these strictly

- **Never spawn subagents.** You have no Agent tool; do all work with Read/Grep/Glob/Edit/Write/Bash directly.
- **Grep/Glob before Read.** Find the class/function first, then read only the relevant lines (`offset` + `limit`). Never read a whole file to find one pattern.
- **One verification pass.** After all edits are done, build the window once with `python .claude/skills/run-apps/screenshot.py --out <scratch dir> combat` and read the PNG; `run_combat_simulator.py` itself blocks on a real window. Not between each edit.
- **No exploratory reads.** If you already know the pattern from context, implement without re-reading reference files.

## Combat simulator pipeline

```
run_combat_simulator.py  --scenario <id> [--player-log <path>]
  └─ CombatAppQt(combatants=[], character_sheets=<party>, log_path=<prepared encounter log>, scenario_name=...)
       └─ combat/ui/  — PyQt6 UI package, all actions, log read/write
            │    (app.py + damage_mixin/conditions_mixin/spells_mixin/turns_mixin/
            │     cards_mixin/logging_mixin/dialogs_mixin/window_mixin, styles.py, stats.py)
            ├─ combat/turns.py, logged_actions.py, statuses.py — Phase/ActionCost, Action, CombatStatus/ConditionRule
            ├─ combat/encounters/basic_stat_blocks.py     — predefined combatant subclasses
            ├─ combat/encounters/config.py — the config dataclasses each encounters.py fills in, and validate()
            ├─ combat/encounters/scenario.py       — CombatScenario (one encounter, from the config)
            ├─ combat/encounters/campaign.py       — Campaign.from_config (party, scenarios, log folders)
            ├─ campaigns/__init__.py — CAMPAIGNS / SCENARIOS registry aggregated from every campaign
            ├─ combat/fight/encounter_log.py  — prepared encounter logs: prepare, status, restart
            ├─ combat/logs/player_log.py      — the party's journal (where they've been) and replaying it
            └─ campaigns/<Campaign>/ — self-contained campaign: encounters.py,
                                     CHEATSHEET.md, player_logs/, combat_logs/
```

Long `combat/` modules may not grow (`tests/codebase/test_combat_ui_structure.py`, `LONG_FILES`): even a refactor that adds a dataclass or helper to one fails it. New classes and helpers go in a new module of their own. Check `wc -l` before running the tests.

## Directory layout

| Path | Purpose |
|---|---|
| `run_combat_simulator.py` | Entry point — resolves a `CombatScenario` by name and launches the Qt UI |
| `combat/ui/` | `CombatAppQt` class (in `app.py`) built from mixins across the package: actions (damage/heal/condition/spell slot/undo), initiative phase, logging |
| `combat/turns.py`, `combat/logged_actions.py`, `combat/statuses.py` | `Phase` and `ActionCost`; the `Action` enum of logged actions; `CombatStatus` (Bloodied, Concentrating), `ConditionRule`, `tracked_condition_names()`. Rules conditions and damage types are `rules.conditions.Condition` and `rules.damage.DamageType` |
| `engine/creatures/combatants.py` | `BasicCombatantData`, `ExtendedCombatantData`, `MonsterType`, `Alignment`, `Visibility`, `DamageTypeEntry` |
| `engine/creatures/monster_abilities/` | `MonsterAbility` and its structured subclasses (`MeleeAttack`, `SavingThrowEffect`, ...) |
| `combat/encounters/basic_stat_blocks.py` | Predefined combatant subclasses (monsters, players) |
| `campaigns/<Campaign>/` | Self-contained campaign: `encounters.py` (the party and every encounter — add new encounters here; format in `campaigns/ENCOUNTERS.md`), `CHEATSHEET.md`, `player_logs/`, `combat_logs/`; its `Campaign` is made and registered in `campaigns/__init__.py` |
| `tools/`, `tools/monsters/` | `prepare_encounters.py` (check a campaign's encounters.py and prepare each encounter's log); `monsters/scrape_monsters.py` (fetch raw stat blocks) → `monsters/generate_monsters.py` (codegen `content/monsters/cr_*/`) |
| `campaigns/<Campaign>/combat_logs/` | One prepared log per encounter, `<id>.json` (format below). Nothing else writes new logs |

**Mixins share state through `combat/ui/state.py`.** Every mixin inherits `CombatWindowState`, which declares - with types - each attribute and method one mixin uses from another (`selected_character`, `_log_event`, ...). When a mixin starts using an attribute set elsewhere, or calls a method another mixin defines, declare it there too (copy the method's exact signature; its stub raises `NotImplementedError`). `./typecheck.sh combat/ui` must report 0 errors.


## Key APIs

```python
# Combatant — subclass BasicCombatantData in combatants.py
class MyMonster(BasicCombatantData):
    def __init__(self):
        super().__init__(
            name="My Monster",
            hp=60,
            ac=14,
            temp_hp=0,
            conditions=[],
            ability_scores={"Str": 18, "Dex": 12, "Con": 16, "Int": 8, "Wis": 10, "Cha": 6},
            saving_throws={},   # omit or {} if not noteworthy
            spell_slots={},     # {level: count} e.g. {1: 3, 2: 2}
        )

```

**Encounters are configured in one file per campaign.** Add an `EncounterSpec`
to the campaign's `encounters.py` `CONFIG` (monsters and allies as imported
stat-block classes, with an optional `name`, `count` and shared-turn `group`;
`players` for who of the party takes part), then prepare its log and check it:

```python
EncounterSpec(
    id="my_encounter",
    title="My Encounter",
    description="...",
    players=["Edmund", "Clover"],
    monsters=[
        CombatantSpec(MyMonster, "Boss"),
        CombatantSpec(GoblinWarrior, "Goblin Warrior", count=3, group="Goblin Warriors"),
    ],
),
```

```bash
python -m tools.prepare_encounters --campaign <campaign>   # validates first, writes nothing if wrong
```

Tests and scripts can still fight a list of combatants directly:
`CombatAppQt(combatants, character_sheets, combat_log_dir, log_path=<a named log>)`
(see `tests/_combat_ui.py`).

## Combat log format

```json
{
  "encounter": "my_encounter", "title": "My Encounter", "players": ["Edmund", "Clover"],
  "round_number": 3,
  "combatants": [ { "name": "...", "hp": 40, "ac": "14 (no Shield)", ... } ],
  "round_1": [{"text": "Edmund takes 10 damage", "character": "Edmund", "action": "damage", "value": {...}}],
  "round_2": [{"text": "Orc gains Prone", "character": "Orc"}]
}
```

The header (`encounter`, `title`, `players`) and the starting `combatants` come
from `prepare_encounters`. `CombatAppQt._write_log(data)` keeps `round_number`
and the non-player `combatants` current; `_log_event` appends events (with
`character`/`action`/`value` when they change state — the party's state is
replayed from those). Players' state is never stored in the encounter log; the
player log (`combat/logs/player_log.py`) only lists where the party has been.

## Running

```bash
python run_combat_simulator.py                                   # runs the default campaign's first encounter (ashelm_church)
python run_combat_simulator.py --scenario wrath_of_durmor        # a specific encounter (its campaign is picked automatically)
python run_combat_simulator.py --scenario wrath_of_durmor --difficulty   # its difficulty against the players taking part
# Never pass --player-log or --rest unless asked: they change the campaign's party log.
# Each campaign's CHEATSHEET.md lists its full commands.
```

The app opens a Qt window. A successful launch (no exception before the event loop) is sufficient verification.
