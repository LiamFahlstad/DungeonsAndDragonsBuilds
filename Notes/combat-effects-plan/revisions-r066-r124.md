# Revisions R66-R124 (phases 6-8)

Part of the [combat effects plan](README.md).

Better solutions found while building, numbered R1 onwards across four files: [R1-R65](revisions-r001-r065.md), [R66-R124](revisions-r066-r124.md), [R125-R183](revisions-r125-r183.md), [R184 onwards](revisions-r184-on.md). New revisions go at the end of the last one.

- **R66. A trigger is its own module, and `after=` is checked per source**
  (6.1, 2026-11-11). `TriggerEvent` and `CombatTrigger` are in
  `model/content/combat_triggers.py`, not `CombatModifiers.py`: a trigger is
  not a modifier of a badge, and `CombatModifiers` keeps `AtTurnStart` /
  `AtTurnEnd` as they were (Q46). `CombatTrigger.__post_init__` refuses
  what no row could mean: `largest_target` on an event with no other
  creature (`BLOODIED`), `needs_damage` other than on `HIT`, `critical_only`
  other than on `HIT` / `HIT_BY`, a non-`ANY` `attacks` on an event that's
  no attack, `after` other than on `HIT` / `MISS` / `USES`, a `USES` without
  `after`, text with spaces around it. An `after` naming no other row can't
  be seen from one row, so `trigger_problems(source, effects)` checks a
  source's rows together (a row's name, or the source's when it has none),
  and `combat_effects.py check` runs it on every spell and party feature.
  As JSON a trigger is its fields not at their default, enums as values
  (`{"event": "hit", "largest_target": "Large", "needs_damage": true}`);
  `from_dict` is strict, a missing key is no trigger, and a log that wrote
  every field (`asdict`) reads too. Every event in the sketch is in the
  enum; only `HIT` and `MISS` fire (MISS came free with the same hooks).
- **R67. `AttackKind` widened, extra damage not.** MELEE, RANGED, UNARMED
  and SPELL are for triggers; `ExtraDamageFrom` / `ExtraDamageOnHit` refuse
  them (`EXTRA_DAMAGE_ATTACKS`), so `hit_plan`'s ANY / WEAPON mean what they
  did and no extra damage is counted for a kind it can't read. A trigger's
  kind is matched by `triggers.kind_fits` (an Unarmed Strike is melee; a
  weapon attack may be melee or ranged, so that asks). The dialog's
  outcome kind is WEAPON from a weapon's row, UNARMED from an Unarmed
  Strike's (`weapon_attack` False), else unknown; the main window's and a
  monster button's are unknown (Q43).
- **R68. `rows_of` is the picker's, passed in** (6.2). `combat/effects`
  stays Qt-free, and `effect_options` can't be imported from it (its
  package imports the window), so `outcome_firings(outcomes, rows_of, *,
  is_dead, used_this_turn)` takes the rows as a function, and the window
  passes `effect_options.triggered_rows`: a combatant's own rows with a
  trigger (actions, traits, weapons, own spells, features and extensions,
  never "All spells"), each a `TriggerRow` with its conditions, a line of
  what it does, its uses (left, most) and whether it costs anything. Not
  cached: it takes 2 ms for Kivi, and it's always the combatant's form and
  uses now. `outcome_firings` takes no `chars`: the target's own reactions
  are 6.5. It returns the firings and the "no uses left" lines (Q42) for
  the status line. `EffectOption.trigger` carries the effect's trigger (the
  picker goldens show it only on rows that have one, as `badge_modifiers`).
- **R69. One prompt per Apply, from every hit path** (6.3).
  `_one_trigger_prompt()` collects the outcomes of what runs inside it
  (`_apply_custom_effect`, whose body moved to `_apply_effect_to_targets`,
  and `_apply_custom_effects`, so Times copies share one), and the outermost
  asks once. The main window knows a hit three ways: the Attack roll field
  checked by the same Enter; the Attack roll field's own Enter, remembered
  (`PendingAttack`) while its undo step is still the last one, so an undo
  or anything done in between forgets it; and a monster action button's
  roll, remembered while it's in the Damage field (an undo clears that).
  Damage typed with no attack roll isn't a hit (a spell's, a fall's).
  `_deal_damage` now returns the damage taken, which is the `needs_damage`
  gate. A miss in any path is an outcome too (`MISS`).
- **R70. Applying a firing is the dialog's path, without the dialog.**
  `_apply_row(owner, target, option)` builds the `CustomEffect` that
  `do_apply` would for the row picked and nothing edited
  (`_picked_effect`: damage rolled now, its DC or bonus else the dialog's
  last) and runs `_apply_custom_effect` with the owner as source and the
  target alone as target, inside the hit's undo step. The log reads as a
  pick: "Kivi Jätti uses Giant Ancestry", "Ogre gains Prone from Kivi
  Jätti". What the owner is out of (two targets and one use left) isn't
  asked with `_go_ahead_anyway` in the middle of a hit: that firing isn't
  used, and the status line says so.
- **R71. The setting is one checkbox: off is turn-column buttons** (Q40's
  own suggestion). `ask_triggers` on: the pop-up; off: a button per firing
  under the turn's prompts (`_hit_prompts`, for the rest of the turn),
  which opens the Custom Effect dialog with the row picked (3.5's button
  and `_use_turn_prompt`; both firings have a `pick`). Not the three
  states the brief named (pop-up / button / off): the Settings dialog has
  room for exactly one more checkbox in a 600-high window
  (`test_the_settings_dialog_fits_the_smallest_window`), and none beside
  the Concentration saves, so it's in the first column's section, renamed
  "Initiative and triggers". A true "off" needs a choice setting or a third
  column in `dialogs_mixin.py` (Q48). AUTO firings are applied whatever the
  setting, as they ask nothing.
- **R72. What the pop-up is.** `trigger_prompt.TriggerPrompt`: a checkbox
  per firing, all checked, with its question ("Kivi Jätti hits Ogre
  (Large): use Hill's Tumble? Prone. 2 of 2 uses left."; "Check: Ogre's
  size isn't known." when a gate couldn't be), and Apply, Skip, Edit.
  Edit opens the Custom Effect dialog for each checked one in turn, then
  gives back the GM's source and targets. The window calls it through
  `_ask_triggers`, which tests replace. A declined firing logs "Kivi Jätti
  didn't use Hill's Tumble on Ogre" with `public=False`, in the hit's undo
  step (Q45). Once-per-turn uses are kept by the window per turn
  (`_trigger_uses`), not in the combatant, so an undo doesn't give one
  back (no content uses it yet).
- **R73. Giant Ancestry's three hit benefits carry triggers.** Hill's
  Tumble `HIT, needs_damage, largest_target=LARGE`; Fire's Burn and Frost's
  Chill `HIT, needs_damage`, all optional (ASK, "you can", and they spend a
  use). Their "Right after you hit ..." notes went (principle 7); Frost's
  Chill keeps its Speed note. Stone's Endurance and Storm's Thunder wait
  for 6.5, Cloud's Jaunt has no trigger. A Times copy drops the pick, so
  its outcome names no row: an `after=` rider (6.4) will ask which row hit
  on the 2nd and later copies unless `CustomEffect` keeps the row's name.

- **R74. Riders are read from the text, strictly, in `monster_actions`**
  (6.4, Q47 as suggested). `hit_riders(rider)` reads each sentence of what
  a hit's text says after its damage, and takes one only when it's nothing
  but a condition: "and the target has the X [and Y] condition[s] [until
  the start/end of <whose> next turn]" joined to the damage; "[Once per
  turn, ]If <gates>, it/the target [also] has ..."; "The target has ...";
  each with an optional "(escape DC N)", "from <what holds it>" and ", and
  it has the Y condition until the grapple ends", and a following "While
  Grappled, the target has the Y condition." joins it. The gates are a size
  ("the target is a Large or smaller creature", "is Medium or smaller")
  and/or a `when` (what's left: "the elephant moved 20+ feet straight
  toward it immediately before the hit", "the target isn't an Undead").
  Anything more in the sentence (the allosaurus's extra Bite, the balor's
  pull, the pixie's choice, a 2014 "must succeed on a ... saving throw or
  have", extra damage from a charge) isn't a rider and stays in the text
  (Q49). `MonsterAction.riders` holds them (a frozen `HitRider`), and
  `MonsterAction.rider` loses their sentences, so the turn column's
  "Also:" line and the picker's note don't say them again. 101 riders in
  the catalog: Prone 35 (Large or smaller 21, Medium 7, Huge 7; 4 of them
  with a `when`), Grappled 37 (12 with Restrained, Stunned or Poisoned too),
  Poisoned 16, and 13 of Charmed, Frightened, Paralyzed, Stunned, Blinded,
  Deafened and Incapacitated.
  An ability with combat effects written on it is taken at its word, as
  before: it writes its own rider rows if it wants them.
- **R75. A rider is a row of its own, and the attack row loses its
  condition.** `_rider_options` makes "Tree Club: Prone" right after Tree
  Club: its conditions (the first with the turn duration), its note, and
  `CombatTrigger(HIT, optional=False, after=<the action's name>,
  largest_target=..., once_per_turn=..., when=...)`; its row reads "on a
  hit, Large or smaller" rather than repeating "Prone". It has no
  `monster_action`, so it spends nothing (the attack spent the recharge or
  legendary actions) and its firing has no cost, so it's AUTO when every
  gate was checked. Its sentence is taken out of the text the attack row's
  condition is read from: before, picking Tree Club in the dialog gave
  Prone to a target of any size, and the Damage field's Enter gave none.
  Now all three paths give it, through the trigger. A typed hit (the main
  window's Attack roll field) doesn't say which attack it was, so each of
  the attacker's riders asks "if it was Tree Club" (Q50).
- **R76. A grapple's escape DC is a note, not part of the condition's
  name.** "Grappled (escape DC 13)" would count as Grappled
  (`rules_condition` reads a longer name), but the card's quick menu and
  colours go by the exact name. The rider's note says "Escape DC 13, from
  one of two claws." and `_apply_row` puts a fired row's note on what it
  gives (the badge's tooltip), since no dialog is open to show it; this
  goes for every fired row (Frost's Chill's Speed note too).
- **R77. A Times copy keeps the row it was made with** (R73's open end).
  `CustomEffect.row` is set on the 2nd and later copies, which drop the
  pick, and the dialog's outcome names `pick.name` or else `row`: two Tree
  Clubs with Times 2 give Prone once and ask nothing.

- **R78. `armor_bonus` stays the one thing the attack paths read** (7.1).
  The plan named an `effective_ac(char)` for every path to call. The four
  paths (the dialog's target rows and attack loop, the main window's
  Attack roll field, a monster's buttons) already add `armor_bonus(target)`
  to `first_number(target["ac"])`, so `armor_bonus` now returns *the AC in
  use minus the stored AC*: `armor_class_bonus(char, stored)`, which is
  `armor_class(char, stored) - stored`. No caller changed, and
  `note_attack_roll`, which takes that bonus off a roll, keeps the players'
  known-AC notes about the stored AC, so they stay true when Mage Armor or
  Barkskin ends (Barkskin on AC 13 adds 4: a 15 that misses shows "AC >
  11"). With no stored AC only what adds to one counts, as before.
- **R79. The stored AC is the base Mage Armor competes with** (Q51 as
  suggested). A player's `ac` is the sheet's total and a monster's its
  stat block's; `ArmorClassBase` counts only when its 13 + DEX beats it.
  DEX comes from `char["Ability Scores"]` (0 without one). A shield the
  sheet already counts is lost under Mage Armor; that's the GM's edge.
- **R80. No `when` on `ArmorClassBase`** (Q52 decided otherwise). "A
  willing creature who isn't wearing armor" and Rage's "aren't wearing
  Heavy armor" are what the target must be when the effect is given, not
  something that comes and goes: the GM checks them by giving the badge.
  A `when` would mean "never counted" (principle 8), which is wrong here.
  Mage Armor's row says so in a note, with "it ends if the target dons
  armor".
- **R81. The order of AC modifiers** (7.1): the best of the stored AC and
  each `ArmorClassBase`, then every `ArmorClass`, then at least each
  `ArmorClassMinimum`, then cover. Barkskin is a floor under the AC the
  creature's own effects give (Shield of Faith on 13 is 15, so 17; on 16
  it's 18), and cover adds to whatever that is (Barkskin with Half Cover
  is 19), since cover is about the attack, not the creature. Each
  (source, modifier) pair counts once: two records of Shield of Faith
  give +2 (Combining Game Effects). The dialog's notes say each: "Mage
  Armor: base AC 13 + DEX", "Barkskin: AC at least 17".
- **R82. Immunity and Vulnerability from a badge go where Resistance
  does** (7.2): `_damage_type_modifier` reads `immune_to_damage` and
  `vulnerable_to` beside the stat block's lists, as it read `resists`.
  The three share `_damage_modifier`; none listed means all damage, as
  Petrified's Resistance. The player view no longer learns a defense a
  badge gave: `note_damage_defense` skips a resisted or immune type the
  creature's modifiers cover (before, only Resistance to all damage was
  skipped, so a monster's Stoneskin would have shown as "Resists
  Slashing").
- **R83. Rage is a 10-minute badge its owner puts on itself** (7.2):
  Resistance to Bludgeoning, Piercing and Slashing, `D20Mode` Advantage on
  Strength checks and saves, and two `Note`s (its Rage Damage bonus for
  the Barbarian's level, Q26 still open; no Concentration or spells). It
  lasts "until the end of your next turn" unless extended, which the
  simulator can't see, so the row's note tells the GM to take it off.
  No party has a Barbarian, so no picker golden changed for it. The
  spells' golden (`caster_described_spells`) gained the 8 new rows, read
  against their text: same shape as Bless and Shield of Faith, Barkskin a
  Bonus Action (2024), Concentration on Stoneskin and Protection from
  Energy only.

- **R84. The Hit Point maximum is worked out, not written** (7.4). The
  plan said giving Aid "raises `max_hp`". But a player's `max_hp` is
  refilled from the sheet whenever a fight is loaded
  (`take_combatants_from` in `combat/fight/log.py`,
  `_rebuild_players_from_log`) while its
  `active_effects` come back from the log, so a raised `max_hp` would be
  lost or, worse, taken off twice. `hit_point_maximum(char)` is the
  stored `max_hp` plus each rolled `HitPointMaximum` on its badges (once
  per effect, never below 0), and every reader uses it: the heal cap,
  Bloodied, the card's bar, the player view's bar and known-maximum
  notes, the rest dialog, the encounter and log summaries. The `<= 0`
  checks for a summon whose HP isn't set still read the stored value.
- **R85. Dice and upcast are rolled once, as the badge is given**
  (`rolled_modifiers`): Heroes' Feast's 2d10 per creature, Aid's 5 plus 5
  for each slot level above 2 (the cast's `slot_level`, or the dialog's
  slot box, against the pick's `spell_level`). The record keeps the
  number (`HitPointMaximum("10")`), so the maximum is the same on every
  read and after a reload; an unrolled one counts nothing. All three
  places that give a badge's modifiers (the dialog's pick, Cast Spell,
  Enable Feature) go through one `_give_badge_modifiers`.
- **R86. The rise in current HP is Hit Points regained** (`_heal_target`
  from the caster; now `combat/fight/cascade.py`'s `heal_target`): it's capped by the new maximum, logged and replayed
  as a heal, counted in the stats, and brings a dying creature to ("Aid
  ... current Hit Points increase by 5"). A dead one gets nothing, as
  with any healing. A line before it says the new maximum ("Tiger's Hit
  Point maximum is 35 (30, Aid: +5)"). Aid given again on a creature that
  has it keeps one number, so nothing is added (Combining Game Effects).
- **R87. The drop as it ends is its own action**, `Action.LOSE_HIT_POINTS`
  (`{"hp_delta": -3, "reason": "Aid"}`), not damage: it isn't damage
  taken (no stats, no Concentration save) but the party's history must
  replay it, as it replays damage and heals. `_remove_condition_from`
  (now `combat/fight/cascade.py`'s `remove_condition`) measures the maximum before the badge goes and, when it changed, caps
  current HP and rechecks Bloodied by the new maximum (17 of 35 is
  Bloodied, 17 of 30 isn't). A GM taking Bloodied off by hand is left
  alone: only a change in the maximum rechecks it. The public log shows
  the line as minor.
- **R88. Heroes' Feast gives Resistance to Poison, not Immunity** (2024).
  The vocabulary table and 7.2's "done when" had named it as the
  `DamageImmunity` example; no 2024 spell gives a damage Immunity for a
  while, so that modifier is for monsters' and homebrew effects. Heroes'
  Feast is a 24-hour badge with `Resistance` (Poison), `ConditionImmunity`
  (Frightened, Poisoned) and `HitPointMaximum("2d10")`.
- **R89. A test 7.2 broke, found in 7.4**: describing Rage gave its row
  the "Rage" badge, and `test_rage_and_danger_sense_have_no_save` asserted
  it gave none (it guarded against reading "Incapacitated" from Rage's
  text as a condition). The test now asks for the Rage badge. 7.2 had run
  only the modifier and picker tests, not the effect-options file: run
  `tests/combat/ui/test_effect_options.py` too whenever a party's or a
  sheet's feature gets combat effects.

- **R90. One wording for a changed stat: "in use (stored; what changes
  it)"** (7.5). The plan's examples mixed shapes ("AC 17 (15 +2 Shield of
  Faith)", "Large (Medium, Enlarge)"); a base AC and a floor don't read as
  "+n", so every changed stat is the number in use, then in brackets the
  stored one and each change by name, in the order it counts: "AC: 19
  (13; Shield of Faith +2, Barkskin at least 17, Half Cover +2)", "Max HP
  35 (30; Aid +5)". A base is named only when it beats the stored AC, a
  floor only when it lifts it, so what's listed is what made the number.
  The words come from Qt-free functions (`armor_class_text`,
  `hit_point_maximum_text`, `defenses_from_modifiers` in
  `combat/effects/modifiers.py`; `armor_text`, `armor_in_use` in
  `attack_rolls.py`), shared by the card, More Info and the player view.
- **R91. Cover is in the card's AC now.** It was a badge beside the stat
  block's AC; the number shown is what an attack must meet, so it counts
  cover too (the card golden's one change: "AC: 20 (18; Half Cover +2)").
- **R92. A player's AC sentence stays when nothing changes it.** A sheet
  with a Shield writes "18 (with Shield) and 16 (without Shield)"; that
  shows as before, and with Shield of Faith it's "20 (18; Shield of Faith
  +2)", from the first number, as every attack path already used.
- **R93. Defenses given are listed after the stat block's, with where
  from**, on the card's own rows ("Resist: Fire; Bludgeoning, Piercing,
  Slashing (Rage)"), and condition immunities too ("Cond. Immune:
  Poisoned (Petrified)"), so the card says why a hit was halved. The
  player view's summon card and the Limited view's known defenses are
  unchanged: the first lists the summon's stat block, the second only
  what the log showed (R82). No log line for any of it (Q54 as
  suggested).

- **R94. `Speed` has no `modes`** (7.3). The Rules Glossary's Speed: "If
  an effect increases or decreases your Speed ..., any special speed you
  have increases or decreases by an equal amount", and halving halves
  them too, so a change to one speed alone doesn't happen. A spell that
  *gives* a special speed (Fly's Fly Speed of 60) is another thing, a
  modifier of its own when content needs it. Order: every bonus, then
  every multiplier ((30 + 10) × 2 = 80 for Longstrider and Haste), rounded
  down, never below 0; the lowest `set_to` wins over all of them (a Speed
  of 0 "can't increase"). Each (source, modifier) counts once, as AC. The
  multiplier is an int or a float (0.5 halves), and the JSON reader takes
  both for it. Grappled's and Restrained's Speed 0 stay their `Note`, as
  the vocabulary table said.
- **R95. `Size(steps, becomes)`, not `set_to`.** The JSON reader goes by
  field name, one type each, and `Speed.set_to` is a number;
  `becomes` is a `CreatureSize` ("your size becomes Large"). `becomes`
  counts first, then the steps, kept between Tiny and Gargantuan (Large
  Form and Enlarge make a Medium Goliath Huge). A creature whose own size
  isn't known stays unknown with steps alone, so a size gate still asks.
- **R96. What reads the size in use.** `triggers.py`'s `largest_target`
  gate and its question ("Kivi hits Giant (Large)" for a Reduced Huge
  giant), and the player view's row. Nothing else in the simulator
  compares sizes yet (a monster rider's gate is a trigger, R75).
- **R97. Shown in R90's wording.** The card's AC and speed line reads
  "Speed: 80 ft. (40 ft.; Haste ×2)", every speed of a monster changed
  alike ("80 ft., climb 80 ft. (40 ft., climb 40 ft.; Haste ×2)"). The
  card showed no size, so it gets a line only when something changes it:
  "Size Huge (Large; Enlarge/Reduce +1)", "Large (Medium; Large Form)",
  nothing when the creature's own size isn't known (the badge is on the
  card anyway). More Info's type line and a player's Size and Speed
  fields use the same words. The player view shows only the speed and
  size in use, as it does the AC.
- **R98. A spell's badge keeps the spell's name, and Haste ends in a row
  of its own.** `combat_effects.py check` wants a spell's badge named as
  the spell, so Enlarge/Reduce's two rows both give "Enlarge/Reduce" with
  their own modifiers (the card says "Enlarge/Reduce +1" or "-1"). Haste's
  "Haste: lethargy" (`spends_use=False`: no slot, no Concentration) gives
  Incapacitated and a "Haste" badge holding `Speed(set_to=0)`, both until
  the end of the target's next turn; the GM picks it as Haste ends (Q55).
  Enlarge's +1d4 and Reduce's -1d4 are notes: they're the weapon's own
  damage type, which `ExtraDamageOnHit` can't say yet (the vocabulary's
  `damage_type=None`). Kivi is level 3, so Large Form (level 5) changed no
  picker golden; the spells' golden gained Haste's, its lethargy's and
  Enlarge/Reduce's rows, and Longstrider's (Obmar's, Hanna's) lost the
  Speed sentence from its note. Read against the spell texts.

- **R99. `ends_conditions`** (Q7). `CombatEffect.ends_conditions`, names
  (a `Condition` is kept as its name), not also given by the same effect.
  The dialog takes each off the targets its conditions would land on (a
  failed save, a hit, every target with no roll), through
  `_remove_condition_from`, so it's logged, replayed and undone with the
  Apply. A row with only that to do can be applied (the form's "Add a
  saving throw ..." check counts it). Lay on Hands has a row "Lay on Hands:
  end Poisoned"; Lesser Restoration a row per condition it can end
  ("end one condition"). The row's summary says "ends Poisoned".
- **R100. Paladin's Smite counts its free casting** (Q8):
  `FeatureUses(max_uses=1, regain_all_on="long rest")`. Its sheet card got
  a use box on all 16 Paladin builds (32 pages, the "Uses / Regain all on a
  long rest." lines only, read with `snapshot_diff.py`); its picker row's
  `counts_uses` is true. Regenerating the sheet goldens needs `-n 0`: the
  parallel workers each rewrite `sheet_hashes.json` and lose updates.
- **R101. The log encoder writes a monster ability's combat effects with
  `to_dict`** (Q23, DI-069), at any depth (`_encode` in
  `combat/EncounterLogs.py` replaces `asdict`), so a badge's modifiers keep
  their `type`. Other dataclasses encode as before.
- **R102. A typed hit says its extra damage** (Q27): the Attack roll field's
  status line adds "; +1d6 Force on a hit (Pirate's Hunter's Mark)" per hit
  target, ", its dice twice" on a Critical Hit. Nothing is rolled for it
  (Decision 4).
- **R103. `targets: CombatTargets(count, upcast)`** (Q34), on 13 rows of 10
  spells (Bless 3 +1, Aid 3, Command's five, Charm Person, Heroism,
  Longstrider, Tasha's Hideous Laughter, Hold Person, Invisibility: 1 +1).
  The dialog shows "Targets: 4 at level 2" under the slot box and, with too
  many targeted, "(5 targeted: 1 too many)"; it doesn't refuse. Their "one
  more target per slot level" sentences went.
- **R104. `targets_self` is a field, not the source's `target()`** (Q35).
  `target()` didn't fit: Sacred Weapon's is OBJECT, and Elemental Strikes'
  is SELF while its save is against others. The dialog applies a
  `targets_self` row to the source alone and leaves the GM's targets as
  they were; the row's note starts "It goes on its user, whoever is
  targeted." Set on Second Wind, Rage, Patient Defense, Uncanny
  Metabolism, Steady Aim, Large Form, Elemental Attunement, Sacred Weapon,
  False Life and See Invisibility, whose "pick yourself" sentences went.
  Not built: opening the dialog with no target for a row with nothing to
  apply (Divine Sense, Step of the Wind, ...); their notes stay.
- **R105. `TurnOf.CURRENT`** (Q37): `(TurnEdge.END, TurnOf.CURRENT)`, which
  `CombatCondition` refuses with START. `duration_entry` makes it the end of
  the turn being taken (its first combatant's), and outside combat it
  lasts until removed. The Custom Condition dialog offers "Until the end
  of this turn". Steady Aim's badge uses it with `Speed(set_to=0)` (it was
  until the start of the Rogue's next turn, with the Speed in a note), and
  Sentinel's Halt is described (a "Halt" badge with `Speed(set_to=0)`;
  Edmund's picker gained the row).

- **R106. `stats` is a command of its own, not a filter on `notes`** (7.6).
  `notes` groups notes that start alike, to find a missing field; this
  one lists every note (and a badge's `Note`) that names a stat, by stat,
  and says whether the row's badge already has a modifier for it
  ("counted") or not ("NOTE ONLY"). It goes by words, so a note that only
  reads a stat as a gate (Sleep's "immune to Exhaustion", Patient
  Defense's "Speed is 0") is listed too: NOTE ONLY is a row to read, not
  a failure. `--campaign` keeps to one party's spells and features.
- **R107. Silence gets a badge though it's an area** (7.6). Its row already
  puts Deafened on each creature the GM says is inside, so the "Silence"
  badge with Thunder `DamageImmunity` goes on the same creatures and
  comes off with Deafened (its note says so). Absorb Elements is a row
  per type, as Protection from Energy; its Resistance and Shield's +5 come
  after the triggering damage or attack, so their notes say what the GM
  takes back until Phase 6.5's `HIT_BY` / `TAKES_DAMAGE` asks as it lands.
  The picker goldens: Hanna's, Clover's, Gabriel's and Dessie's Shield and
  Absorb Elements rows, Edmund's Shield of Faith note, and the Silence
  rows; read against the spell texts.

- **R108. `HIT_BY` is asked by itself, before the damage, not with the
  Apply's other triggers** (6.5). The answer changes the hit, so
  `_before_hit(outcome)` asks at once, in a pop-up of its own, for each hit
  target in turn, and returns whether the attack still hits and what to
  take off its damage. The dialog's attack loop calls it after the roll is
  checked and before damage, extra damage and conditions; the main window's
  Damage field calls it per target before `_deal_damage`
  (`_deal_typed_damage`, split out of `_do_apply_damage`). What it applies
  goes through `_apply_row` as any firing does, so Shield is cast (a slot,
  "Clover casts Shield"), its badge goes on Clover (`targets_self`), and
  her Reaction is spent by the row's own action cost, all in the hit's undo
  step. With `ask_triggers` off it's a turn-column button ("Clover: Shield
  (hit by Ogre)") and the hit is dealt as it is.
- **R109. The hit is rechecked against the AC in use after the answer**
  (`still_hits`): a Critical Hit, an unknown total or no AC still hits. The
  roll's total travels in `AttackOutcome.total` and `PendingAttack.total`
  (the Attack roll field's, a typed roll's, a monster button's), and the AC
  it was checked against in `AttackOutcome.armor`, so the pop-up says "AC
  18 + 5 = 23: the 20 misses." (`TriggerRow.armor_bonus`, the
  `ArmorClass` bonuses on the row's badges). A hit that now misses logs
  "Ogre's attack roll now misses Clover" (no AC: the Limited view reads it),
  becomes a `MISS` outcome for the attacker's rows, and the status line says
  "then a miss". In the two-step path (Attack roll field's Enter, then the
  Damage field's) it's asked as the damage lands, not as the roll is
  checked: only then is the damage known, which Deflect Attacks needs.
- **R110. `CombatEffect.damage_reduction`, dice, with a `HIT_BY` trigger
  only** (Q39). Deflect Attacks' and Stone's Endurance's reductions are a
  number the window rolls as the hit lands, logs ("Kivi Jätti's Deflect
  Attacks takes 9 off the damage (1d10 + 8)") and takes off the hit's damage
  before Resistance (the glossary: Resistance comes after other
  modifiers), part by part (`reduced_damage`); all of it off deals nothing.
  Not a `CombatHitPoints`: it isn't Hit Points, and a feature works out its
  own bonus (principle 5). Picked by hand it does nothing, and its row says
  so. Deflect Attacks' "its damage includes Bludgeoning, Piercing or
  Slashing" is a `when` below Monk level 13, not checked from the damage
  types (a typed hit's types are known, a monster button's too, but the
  dialog's damage may be retyped; left to the GM for now).
- **R111. Stone's Endurance is `HIT_BY`, though its text is "when you take
  damage"**. A reduction must come before the damage, and only an attack
  roll's hit has a "before" the window knows. Damage from a failed save is
  picked by hand (its note says so). A `TAKES_DAMAGE`-before event for any
  damage would need every damage path to pause; not worth it for one row.
- **R112. `TAKES_DAMAGE` comes from `_deal_damage`**: damage taken (after
  Resistance, more than 0) from a creature other than the one damaged is a
  `DamageOutcome(source, target, taken)`, collected with the Apply's hit
  outcomes (`_one_trigger_prompt`, which `_do_apply_damage` now wraps
  around its whole dealing, so typed damage with no attack roll asks too).
  `outcome_firings` takes both kinds: for damage, the rows are the damaged
  creature's and the firing's target is the one that dealt it. What a
  firing deals (Hellish Rebuke's 2d10 Fire) triggers in its turn, so a
  reaction to a reaction asks after it; the Reaction gate ends the chain.
  The source is whoever the window says dealt it (the source, else the
  creature whose turn it is), as for the stats.
- **R113. The Reaction gate.** A row whose action is a Reaction
  (`TriggerRow.action`, the option's `action_cost`) or with `reaction=True`
  isn't offered while its owner has a Reaction logged this round
  (`action_uses`, reset as its turn starts) or has a condition that gives
  Incapacitated (`reaction_lack`). A reaction row is never AUTO. A firing's
  "already has every condition" check looks at its owner for a row that
  goes on its user (`TriggerRow.on_self`: Shield already on asks nothing).
- **R114. Questions and buttons name the event.** `HitFiring.question`
  reads "Ogre hits Clover: use Shield? ..." for `HIT_BY` and "Ogre deals
  Clover 7 damage: use Hellish Rebuke? 2d10 Fire. Check: if you can see it
  within 60 feet." for `TAKES_DAMAGE` (`HitFiring.outcome` keeps what it
  answers), and a turn-column button "Clover: Shield (hit by Ogre)". The
  pop-up's apply/edit/skip handling is one `_answer_firings`, shared by
  the hit's prompt and `_before_hit`.
- **R115. The extra damage's box is under its target's row, not a block of
  its own** (8.1). A block under the Damage field (a hint, then a row per
  target and extra) was built first, and made the dialog 729 high with
  eight targets under Divine Favor, which is on its caster, so every target
  has one. A row under the target's own, inside the attack rows' scroll
  area, costs no height. The target's line no longer repeats "+1d6 Force on
  a hit", since the row under it says it ("Hunter's Mark: +1d6 Force on a
  hit"); `test_the_dialog_reminds_of_the_marks_extra_damage` changed with
  it. The row's label wraps and its box is at least 110 wide, so two extras
  on one target don't squeeze the attack box.
- **R116. A typed extra counts whatever the gates say** (8.1). In
  `hit_plan(attacker, target, weapon_attack, rolled)`, a label typed in is
  added even where the simulator would only note it (a `when`, a
  weapon-only extra on an attack it can't tell) or leave it out (Divine
  Favor on a spell attack): typing it is the GM deciding (principle 8). It
  isn't doubled on a Critical Hit, since the box asks for the total, its
  dice already twice over. `HitPlan.at_table` names those labels, so
  `roll_extra_damage` adds them as typed and logs "+4 Force (rolled at the
  table)".
- **R117. A blank box under a typed damage total still adds nothing**
  (Decision 4), as before 8.1. The log now says so for the GM ("Pirate's
  Hunter's Mark: not rolled, as the damage total typed has it"), where
  before it said nothing. `typed_damage` no longer stops
  `_with_hit_extras` from running; it only drops the extras that weren't
  typed in. So a weapon's 7 and a mark's 4, both rolled at the table, make
  11.
- **R118. The pop-up's box is a `TriggerChoice` field** (8.2).
  `TriggerChoice.rolled` holds (firing, total) pairs and `rolled_for(firing)`
  reads one. `_answer_firings` returns each applied firing with what was
  typed for it, and `_before_hit` takes that off instead of rolling. Only a
  row with `damage_reduction` gets a box: the other rolls a fired row makes
  go through `_apply_row`, whose way to the table is Edit.... The box
  takes a total or a sum ("7 + 8"), through a validator, so it has nothing
  wrong to report.
- **R119. One setting for monsters' turn dice** (8.3):
  `monsters_roll_turn_dice`, on by default (the old behaviour), in the
  Damage section beside "Roll monsters' Concentration saves". The
  Initiative column had no room, and the dialog's 600-high limit took
  three hints made shorter (Concentration saves, the remembered damage
  type, Jump to Damage). Off, a recharge is a reminder ("Fire Breath
  (Recharge 5–6): roll its recharge (a d6 of 5 or more), ↺ if it comes
  back"), and ↺ (`_restore_ability`), which already existed, is how the
  roll made at the table is entered. A repeat save is the reminder a
  player gets, and the GM takes the condition off on a success.
- **R120. Set initiative... is for anyone with a turn of its own** (8.4).
  A summon's initiative is still rolled as it joins (and its summon line
  still says it); the card's right-click Set initiative... gives it the
  player's roll instead, or anyone's, which Q58 asked for as well. It
  isn't offered for a member of an initiative group, whose turn is the
  group's: moving one would split it. `_place_in_turn_order(char, value)`
  (now `Fight.place_in_turn_order`, and the move `Fight.move_in_turn_order`:
  combat-ui-refactor-plan R26) is the placing `_roll_into_turn_order` did,
  shared; the move keeps
  whoever's turn it is (char too, if it was char's), moves the card in the
  window as a summon's is placed, and is one undo step.
- **R121. A roll per Times copy, comma separated** (8.5). Each box (attack
  rolls, save totals, extra damage) reads "17, 9, nat 20" as one roll per
  copy, in order. A blank part (", 5") or a short list rolls the copies
  left; more parts than the Times is refused. The parsers return a list
  per key and `nth(lists, index)` picks a copy's; `repeated()` hands each
  copy its own, where before only the first had any. The Damage field
  still takes one amount: a total typed there is each copy's.
- **R122. One Hit Point maximum box, under the condition's notes** (8.6).
  It shows only for a pick whose badge has a `HitPointMaximum` with dice
  in its amount or upcast (Heroes' Feast's 2d10; Aid's 5 + 5 a level has
  none, so no box). It takes one total for every target or one per target
  in the order they're listed, the upcast in it.
  `_give_badge_modifiers(rolled_maximum=)` puts it in place of the dice
  before `rolled_modifiers`, so the record keeps it as R85's rolls are
  kept.
- **R123. A player's dice Hit Points at a turn's start are a button**
  (8.6). `_give_trigger_hit_points` still gives a number by itself
  (Heroism's 2). With dice, from a player's badge (its caster a player, or
  unknown) or a monster's with `monsters_roll_turn_dice` off, it gives
  nothing and leaves the turn-column button, whose dialog takes the total.
  No described content has such dice yet; the test gives Heroism 1d4.
- **R124. The guard test reads the code, not a list of lines** (8.7).
  `tests/codebase/test_roll_sites.py` walks combat/combat_ui_qt/, combat/effects/
  and (since combat-ui-refactor-plan step 5) combat/fight/ with `ast`, finds every call of a rolling function (`randint`,
  `roll_dice`, `roll_save`, `roll_extra_damage`, ...) by the function it's
  in, and compares them with `ROLL_SITES`, each with its way to the table
  (or "helper", or "not a rules roll" for the free d20). A new place that
  rolls fails until it's listed, and an entry whose roll is gone fails
  until it's taken out, so the plan's table and the code can't drift.
