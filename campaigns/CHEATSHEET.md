# Combat Simulator Cheat Sheet

Every campaign is self-contained in `campaigns/<Campaign>/`, which has its
own cheat sheet with the exact commands to run it:

- [Curse of the Lich](curse_of_the_lich/CHEATSHEET.md) (`curse_of_the_lich`, the default campaign)
- [Time Loop PR (oneshot)](time_loop_pr/CHEATSHEET.md) (`time_loop_pr`)
- [Grim's Castle](grims_castle/CHEATSHEET.md) (`grims_castle`, placeholder party)
- [A Christmas Guest (one-shot)](a_christmas_guest/CHEATSHEET.md) (`a_christmas_guest`)

## Campaign layout

```
campaigns/<Campaign>/
├─ encounters.py    CONFIG: the party and every encounter (format: campaigns/ENCOUNTERS.md)
├─ CHEATSHEET.md    commands for this campaign
├─ player_logs/     main_party.json: where the party has been (encounters, rests)
├─ combat_logs/     <encounter id>.json: one log per encounter, {} until it's opened
└─ maps/            <encounter id>.json: a painted battle map (optional)
```

To add a campaign, create that folder with an `encounters.py`, and make
its `Campaign` from it in `campaigns/__init__.py` and add it to `CAMPAIGNS` there.
Encounter ids must be unique across all campaigns. A log is an empty `{}`
until its encounter is opened, which sets it up from `encounters.py`. After
changing an `encounters.py`, check it (this empties the logs of fights not
started yet):

```
python -m combat.tools.prepare_encounters --campaign <name>   # or --all, or --check
```

## Flags

- `--scenario <id>`: play an encounter from its campaign's `encounters.py` (its log is set up from the config when it's opened). Its campaign is picked automatically, and the players taking part come from the config.
- `--campaign <name>`: choose the campaign when there's no `--scenario` (the party between encounters, and rests). Defaults to `curse_of_the_lich`.
- `--player-log <path>`: track the campaign's party across sessions. Omit it to play an encounter without touching the persistent party. With `--player-log` but no `--scenario`, the window opens on the party between encounters; with neither, the campaign's first encounter runs.
- `--rest long|short`: rest the tracked party (requires `--player-log`).
- `--difficulty`: print the encounter's D&D 2024 difficulty against the players taking part and exit. Allies' XP is subtracted from the monsters' XP.
