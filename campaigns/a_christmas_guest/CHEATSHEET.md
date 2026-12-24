# A Christmas Guest (one-shot) — Cheat Sheet

Run from the repo root. Everything for this one-shot lives in
`campaigns/a_christmas_guest/`:

- `encounters.py`: the party and every encounter (format:
  [../ENCOUNTERS.md](../ENCOUNTERS.md)).
- `combat_logs/<encounter id>.json`: one log per encounter, an empty `{}` until
  the encounter is opened, which sets it up from `encounters.py`.
- `player_logs/main_party.json`: where the party has been.

## The party

Five level 3 Human template characters for the players to choose from, the
family on Christmas Eve. All the players are new, so they play simple
classes and subclasses: a Berserker Barbarian, an Assassin Rogue, a Hunter
Ranger, a Fiend Warlock (Eldritch Blast, two spell slots) and a Life
Cleric, the healer with Healing Word. Nobody summons anything, and their
spells are simple ones.
Between them they still cover different skills. Take the ones nobody picks out of `members` in
`encounters.py`. Each carries a Side Pack (+4 item slots) and a themed set of
standard (non-homebrew) gear; the build files' comments say what each item is
in the house. The bags are small: only PC 1 has room left (5 slots), so the
others must leave something behind to take what they pick up.

| Character | Class | Good at | Gear theme |
|---|---|---|---|
| PC 1 | Barbarian (Berserker) | Front line; Rage, Reckless Attack; shoving, tripping and grappling Krampus into the house | Holding him down: Net (Restrains even a Large Krampus), Rope, Chain |
| PC 2 | Cleric (Life, Protector) | Healing (Disciple of Life, Preserve Life); a second front-liner in Chain Mail and Shield (AC 18); the Light cantrip against the darkness | Lucia's light: 3 Potions of Healing, 2 Holy Water (2d8 Radiant vs Krampus, a Fiend), Healer's Kit |
| PC 3 | Rogue (Assassin) | Investigation, stealth; first-round ambush (Assassinate); Portal Jumper teleports 15 feet out of reach without an Opportunity Attack | Toy-box tricks: Ball Bearings (marbles), 2 Alchemist's Fire, Thieves' Tools, plus a Disguise Kit and Poisoner's Kit (2 slots over: she leaves two behind) |
| PC 4 | Ranger (Hunter) | Archery and tracking; Colossus Slayer's extra 1d8, Hunter's Lore reads Krampus's defenses | The hunter's kit: Spyglass, Climber's Kit, a second bundle of arrows |
| PC 5 | Warlock (Fiend) | Blasting (Eldritch Blast pushes Krampus 10 feet) and talking; Infernal Pact: 30 ft Darkvision through magical Darkness, Fire Resistance | The watchmaker's eye: Magnifying Glass, Spell Scrolls of Detect Magic and Comprehend Languages |

Weapons and armor are each the best under 100 GP for the class: PC 1 no
armor (Unarmored Defense), a Shield and a Battleaxe (AC 17), PC 2 Chain Mail, Shield and Warhammer
(AC 18), PC 3 Studded Leather, a Shortsword (Vex) and a Dagger (Nick) (AC 15), PC 4 Studded
Leather, Longbow and Shortsword (AC 15), PC 5 Studded Leather and a
Quarterstaff (AC 14).

Sheets: `python run_character_creator.py` writes them (with every other
registered build) to `Output/`.

After changing `encounters.py`, check it (this empties the logs of fights not
started yet):

```
python -m tools.prepare_encounters --campaign a_christmas_guest
```

## Encounters

| Encounter | Command |
|---|---|
| The Old Christmas Presents (high) | `python run_combat_simulator.py --scenario a_christmas_guest_old_presents --player-log` |
| Krampus (beyond high; high as a boss) | `python run_combat_simulator.py --scenario a_christmas_guest_krampus --player-log` |

Against the five level 3 players (`--difficulty`):

- **The Old Christmas Presents** is 1,180 XP, High (just past the Moderate budget of 1,125). Two Nutcracker
  Soldiers and two Possessed Teddy Bears fight from the start, among three
  Wrapped Presents (Present 1-3). Two Mischievous Christmas Elves, the Runaway Toy Train and
  the Present Mimic are hidden from the players. At the end of each round one
  present opens: reveal its toy (right-click its card, uncheck **Hidden from
  players**) and remove the present. A present broken before it opens never
  releases its toy, so remove that toy instead. The Mimic is revealed when
  someone touches it or it attacks.
- **Krampus** is 2,200 XP, Beyond High (High on this repo's 1.5x boss budgets):
  Krampus (CR 5) and two Coal Crows (CR 1), so the players can't end the
  fight by locking him down alone. The crows have Advantage against anyone
  within 5 feet of him (Mobbing) and blind whoever pins him with Soot Burst;
  they die in about two hits each, and the darkness doesn't protect them. The darkness phase (half damage, Disadvantage on attacks
  against him until the fuse box, fireplace and tree are lit), using the
  house, and the last stand at 25% HP are run by the GM. His Naughty List
  Advantage, Shadow Step and the sack's escape check are applied by hand.

Monsters (homebrew): Nutcracker Soldier, Possessed Teddy Bear, Mischievous
Christmas Elf and Wrapped Present in `content/monsters/cr_0/monsters_homebrew.py`,
Present Mimic and Coal Crow in `cr_1`, Runaway Toy Train in `cr_2`, Krampus in `cr_5`.
Printable sheets: `python run_monster_sheets.py --encounter a_christmas_guest_old_presents`.
