# A Christmas Guest (one-shot) — Cheat Sheet

Run from the repo root. Everything for this one-shot lives in
`combat/campaigns/a_christmas_guest/`:

- `encounters.py`: the party and every encounter (format:
  [../ENCOUNTERS.md](../ENCOUNTERS.md)).
- `CombatLogs/<encounter id>.json`: one log per encounter, an empty `{}` until
  the encounter is opened, which sets it up from `encounters.py`.
- `PlayerLogs/main_party.json`: where the party has been.

## The party

Five level 3 Human template characters for the players to choose from, the
family on Christmas Eve. Take the ones nobody picks out of `members` in
`encounters.py`. None of them carries a bag, so their item slots (3 + Strength
modifier) are full with their armor, weapons and focus.

| Character | Class | Good at |
|---|---|---|
| Erik | Fighter (Battle Master) | Front line; shoving, tripping and grappling Krampus into the house |
| Astrid | Cleric (Light) | Healing, and light against the darkness |
| Linnea | Rogue (Thief) | Investigation, stealth, climbing; using objects as a Bonus Action |
| Saga | Ranger (Winter Walker) | Archery, tracking, the cold and the storm |
| Olle | Sorcerer (Clockwork) | Blasting, talking, cancelling Advantage/Disadvantage |

Sheets: `python run_character_creator.py` writes them (with every other
registered build) to `Output/`.

After changing `encounters.py`, check it (this empties the logs of fights not
started yet):

```
python -m combat.tools.prepare_encounters --campaign a_christmas_guest
```

## Encounters

| Encounter | Command |
|---|---|
| The Old Christmas Presents (moderate) | `python run_combat_simulator.py --scenario a_christmas_guest_old_presents --player-log` |
| Krampus (high; boss) | `python run_combat_simulator.py --scenario a_christmas_guest_krampus --player-log` |

Against the five level 3 players (`--difficulty`):

- **The Old Christmas Presents** is 1,180 XP, Moderate. Two Nutcracker
  Soldiers and two Possessed Teddy Bears fight from the start, among three
  Wrapped Presents (Present 1-3). Two Mischievous Christmas Elves, the Runaway Toy Train and
  the Present Mimic are hidden from the players. At the end of each round one
  present opens: reveal its toy (right-click its card, uncheck **Hidden from
  players**) and remove the present. A present broken before it opens never
  releases its toy, so remove that toy instead. The Mimic is revealed when
  someone touches it or it attacks.
- **Krampus** is 2,300 XP, High (Moderate on this repo's 1.5x boss budgets).
  He fights alone. The darkness phase (half damage, Disadvantage on attacks
  against him until the fuse box, fireplace and tree are lit), using the
  house, and the last stand at 25% HP are run by the GM. His Naughty List
  Advantage, Shadow Step and the sack's escape check are applied by hand.

Monsters (homebrew): Nutcracker Soldier, Possessed Teddy Bear, Mischievous
Christmas Elf and Wrapped Present in `content/monsters/cr_0/monsters_homebrew.py`,
Present Mimic in `cr_1`, Runaway Toy Train in `cr_2`, Krampus in `cr_6`.
Printable sheets: `python run_monster_sheets.py --encounter a_christmas_guest_old_presents`.
