# Phases 4 and 5: content, tooling, and beyond the dialog

Part of the [combat effects plan](README.md).

## Phase 4: content and tooling

1. **Done** (R57-R60). Rename the `spell-mechanics` skill and agent to
   `combat-effects` (Q2), add the principles above and a feature rubric (what
   the first batch of features showed: an extension's row, `with_bonus`, a
   feature casting a spell), and give the script a features mode (`todo
   --campaign` for features too) and a `notes` report (principle 7).
2. **Done.** A `feature-combat-effects` agent (opus) that writes
   `combat_effects()` for a named class, subclass or party.
3. Content: the rest of the Curse of the Lich party (Kivi's Monk features,
   Obmar's, Edmund's Channel Divinity; their 2014-only spells), then Time Loop
   PR, then spells level by level and features class by class. The
   level-by-level spell pass waits for Decision 9: not before the engine
   support is in place and the user says go. The pass, ranked, is Phase 9's
   step 9.16.
4. **Done** (`combat_effects.py coverage`). A coverage line per campaign.

## Phase 5: beyond the dialog (optional)

Sheet chips ("DEX save · half · 8d6 Fire") from the same data;
`monster_score.py` reads `combat_effects`.
