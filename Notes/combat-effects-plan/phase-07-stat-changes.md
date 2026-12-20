# Stat changes while an effect is on (Phase 7, new, 2026-11-11)

Part of the [combat effects plan](README.md).

**Why** (the user, 2026-11-11: "temporary modifications to a character, AC
increase, new resistances, etc. while a feature/spell is active"). Phase 3
built the first of these: `ArmorClass(bonus)` (Shield of Faith's +2, counted
in every attack roll) and `Resistance(types)` (counted in `_damage_target`).
The rest of what a running spell or feature changes on its bearer is still a
note the GM has to remember: Mage Armor's AC, Barkskin's floor of 17, Rage's
Resistances on its owner, Haste's Speed, Enlarge/Reduce's size, Aid's Hit
Point maximum, Protection from Energy's or Stoneskin's Resistance, a
Vulnerability or Immunity a spell gives. And the card still shows the stat
block's numbers (Q20).

## The rule: computed, never written over

A badge never edits `char["ac"]`, `char["speed"]`, `char["size"]` or the
damage lists. The simulator works out the stat it uses from the stored one
plus the modifiers on the creature (`modifiers_on(char)`), as `armor_bonus`
already does for AC. So ending a badge (by hand, timer, Concentration, R54),
undo and log replay need nothing new: the stat goes back because the
modifier is gone. The Hit Point maximum is worked out the same way
(`hit_point_maximum`, R84); only current HP is written, as the badge is
given and as it ends (7.4).

## Vocabulary (in `model/content/combat_modifiers.py`)

| Modifier | Examples | What the simulator does with it |
|---|---|---|
| `ArmorClass(bonus)` (**built**, 3.3) | Shield of Faith +2, Shield +5, Haste +2 | Added to the AC an attack is compared with |
| `ArmorClassBase(base, abilities)` (**built**, 7.1) | Mage Armor (13 + DEX, for a creature "who isn't wearing armor") | Replaces the stored AC when higher (R79); what the target must be when it's given is the GM's to check (R80) |
| `ArmorClassMinimum(value)` (**built**, 7.1) | Barkskin (2024: "can't be less than 17") | The AC used is at least `value`, after the bonuses |
| `Resistance(types)` (**built**, 3.2/3.3) | Rage (B/P/S on its owner), Stoneskin, Protection from Energy, Absorb Elements | Halves that type in `_damage_target` |
| `DamageImmunity(types)` / `Vulnerability(types)` (**built**, 7.2) | No 2024 spell gives Immunity for a while (Heroes' Feast is Resistance to Poison); for a monster's or a homebrew effect | Zeroes / doubles that type, in the same place as Resistance, in the glossary's order (Resistance, then Vulnerability) |
| `Speed(bonus=0, multiplier=1, set_to=None)` (**built**, 7.3; no `modes`, R94) | Haste ×2, Longstrider +10, Ray of Frost -10, Steady Aim / Halt 0 (Q37) | Shown only: the simulator moves nothing (principle 8). Grappled / Restrained keep their own rules speed of 0 |
| `Size(steps=0, becomes=None)` (**built**, 7.3; R95) | Enlarge/Reduce (one step), Large Form (Large) | The size the Phase 6 gates read (`largest_target`, R68); shown on the card |
| `HitPointMaximum(amount, upcast)` (**built**, 7.4) | Aid (+5, and +5 per slot level above 2), Heroes' Feast (2d10); a monster's "its Hit Point maximum is reduced" rider | Added to the stored `max_hp` while on (R84); current HP moves as it's given and ends (R86, R87) |
| `D20Mode` / `D20Bonus` (**built**) | Enlarge's and Rage's Advantage on Strength checks and saves, Haste's Advantage on DEX saves | As today |
| `ExtraDamageOnHit` (**built**, 3.4) | Enlarge's +1d4 weapon damage, Reduce's -1d4, Rage's damage (Q26) | As today, once `damage_type=None` (the hit's own type) exists |
| `Note(text)` | Haste's extra action, Rage's "can't cast spells", reach changes | Shown on the card, not counted |

**Stacking** follows the glossary's Combining Game Effects: the same
spell's or feature's effects don't add (two Shields of Faith give +2), and
different ones do. Of several `ArmorClassBase`s only the best counts (one
way to work out AC); `ArmorClassMinimum` is taken after every bonus.

**Where the badge comes from** doesn't change: a spell's or feature's row
gives it to its targets (the dialog's pick, Cast Spell), and a self buff
(Rage, Large Form, Patient Defense's Dodge, Sacred Weapon) goes on its
owner, which Q35's `targets_self` makes one click. Always-on traits (an
owner's own Resistances, Unarmored Defense) stay on the sheet and in the
stat block, not here.

## Showing it

The card and the player view show the stat in use with what changes it:
"AC 17 (15 +2 Shield of Faith)", "Speed 60 ft. (30 ×2 Haste)", "Large
(Medium, Enlarge)", "HP 25 / 35 (30 +5 Aid)", and a Resistances line that
says where each came from ("Bludgeoning, Piercing, Slashing: Rage"). This
takes over Q20; cover's +2/+5 shows the same way. The player view hides
what the GM hides today (R27's known-AC notes take the bonus off).

## Steps

| # | Step | Done when |
|---|---|---|
| 7.1 | **Done** (R78-R81). `armor_class(char, stored)`: `ArmorClassBase`, `ArmorClassMinimum` next to the built `ArmorClass`, with the stacking rule; every attack path reads it through `armor_bonus`. Mage Armor and Barkskin described. | Mage Armor on a creature with stat-block AC 12 and DEX +3 makes an attack need 16; Barkskin on AC 13 makes it 17, and with Shield of Faith still 17 (17 is the floor, not a bonus); two Shields of Faith give +2; ending each badge gives the old AC back; an old log replays the same |
| 7.2 | **Done** (R82, R83). `DamageImmunity` / `Vulnerability` beside `Resistance` in `_damage_type_modifier`, in the glossary's order. Rage's Resistances and Stoneskin / Protection from Energy described (Rage as a badge its owner puts on itself). | Rage halves a Slashing hit on its owner and not a Fire one; a Vulnerability doubles; Resistance and Vulnerability to the same type halve, then double (11 Slashing becomes 10); an Immunity from a badge takes it all; ending Rage ends it |
| 7.3 | **Done** (R94-R98). `Speed` and `Size`: shown on the card; `Size` read by the Phase 6 gates. Haste, Longstrider, Enlarge/Reduce, Large Form described. | An Enlarged Medium creature is Large to Hill's Tumble's gate (asks) and a Reduced Large one Medium; Haste shows "Speed 60 ft. (30 ×2 Haste)"; both go when the badge ends |
| 7.4 | **Done** (R84-R89). `HitPointMaximum`: giving it raises `max_hp` and current HP by the same amount (Aid: "a creature's Hit Point maximum and current Hit Points increase"); ending it lowers `max_hp` and caps current HP at it; the Bloodied check (`damage_mixin`) uses the new maximum. All inside the giving step's undo. (Built without writing `max_hp`: R84.) | Aid +5 on a creature at 20/30 gives 25/35; taking Aid off at 33/35 leaves 30/30, at 10/35 leaves 10/30; one undo takes back the cast and the HP; a log replays the same |
| 7.5 | **Done** (R90-R93). The card and player view show the stats in use with their sources (Q20 done). | Shield of Faith's card reads "AC 17 (15 +2 Shield of Faith)"; a Resistances line names Rage; the player view's AC notes unchanged |
| 7.6 | **Done** (R106, R107). Content and tooling: the `combat-effects` skill's rubric gets a "stat changes" section (which modifier, a note only when nothing counts it); `combat_effects.py notes` lists rows whose notes say "AC", "Resistance", "Speed", "Hit Point maximum", "size"; then the parties, through `spell-combat-effects` / `feature-combat-effects`. | Curse of the Lich's and Time Loop PR's rows with such a note use a modifier or say why not |

7.1 and 7.2 are the slice to build first: they change the rolls and the
damage the simulator works out. 7.3 and 7.5 only change what is shown,
apart from the size gate. Wild Shape and Polymorph, which swap the whole
stat block, stay as they are (a form change, after which `rows_of` is
rebuilt), not a pile of modifiers.
