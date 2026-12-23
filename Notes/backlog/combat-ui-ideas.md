# Combat UI ideas

The open decisions and ideas from the old [combat UI tracker](../done/combat-ui-tracker.md), moved here on 2026-12-23. Items already built were dropped: the death rules (DI-002, DI-003, DI-005), Warlock pact slots (DI-025) and Magic Resistance on saves against spells (combat effects plan 9.2). The rest were written in October and November 2026, so check each against the code before starting it.

Testing the UI by hand is now the `combat-ui-tester` agent's job (the `combat-ui-explore` harness). The tracker's test sections make a good list of areas to give it: damage and resistances, half damage on a save, Use / Cast, concentration, monster turns, turns and reminders, initiative, the player screen, the player link and limited view, the attack roll field, and the panel, menu and settings.

## Decisions to make

- [ ] **Halving a two-type hit.** Half damage on a save halves each type, so a saved `7 piercing + 3 fire` deals 4. Halving the total would give 5.
- [ ] **Legendary actions per round.** Stat blocks don't store this, so every legendary creature gets 3.
- [ ] **Who gets hidden from players.** Heavily Obscured, Darkness and Total Cover hide a monster, so a dark room could empty the list.
- [ ] **Settings left at the old behavior.** These stay off unless you turn them on:
   - Roll monsters' Concentration saves
   - Jump to Damage after picking a target
   - Skip the initiative tie dialog

## Rules still missing

- [ ] **Bloodied at 0 HP (DI-007, open).** Bloodied is removed when a creature drops to 0 HP.
- [ ] **Per-target save features.** Evasion and similar features may still not count per target; the dialog has one roll mode for all targets. Check what combat effects plan 9.2 covered.
- [ ] **Exhaustion levels.** Saves should subtract 2 per level, and a second Exhaustion should stack. Check what the code tracks today.
- [ ] **Spell-name badges as conditions.** A Hold Person badge isn't Paralyzed to the rules code; a spell-to-condition mapping would fix that.

## Faster play

- [ ] **End the turn from the Damage field.** After a monster's last hit you need Esc, then Enter. Enter in an empty field could advance the turn, but a double press would skip a turn, so it was left out.
- [ ] **Reset Advantage after each attack.** The dropdown stays on Advantage, which is easy to forget.
- [ ] **Several targets for an attack.** With 2+ targets it rolls but can't call HIT or MISS. It could judge each target.
- [ ] **Lair and mythic actions in the turn column.** Only actions, bonus actions, reactions and legendary actions show.
- [ ] **Player weapons in the turn column.** The data is loaded, and it would help when you roll for an NPC ally.
- [ ] **Show a monster's conditions and riders better.** "Also:" text is cut at 130 characters, with the full text in the tooltip.

## Player screen

- [ ] **Show the turn timer** on the player screen.
- [ ] **Close it from the main window with a key**, since a TV has no X button and Esc needs focus there.
- [ ] **Optional names for monsters**, so players see "Robed figure" until they know more.

## Tidying

- [ ] **Fix wording in some stat blocks.** Sphinx entries like "First Roar: ." show a stray full stop in the turn column.
- [ ] **Add `--push none` to the commit-plan script.** "Don't push" currently has to be recorded as `ask` with a note.
