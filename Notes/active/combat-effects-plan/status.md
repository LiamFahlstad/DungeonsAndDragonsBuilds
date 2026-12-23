# Status

Part of the [combat effects plan](README.md).

*As of 2026-11-11, Phase 3 done, Phase 4's tooling (4.1, 4.2, 4.4) done, and 4.3's first party done: lasting effects are one list, the rules conditions are data, effects carry modifiers the simulator counts, hits deal the extra damage effects give, badges act as turns start and end, a concentration ends everything linked to it, and every spell and feature of the Curse of the Lich party is described; Phase 8 done: every roll can be made at the table.*

| Phase | Step | State |
|---|---|---|
| 1 | 1.1 Scaling amounts on `CombatEffect` (`CombatHitPoints`; `upcast`, `cantrip`, `add_modifier` on `CombatDamage`) | **Done** |
| 1 | 1.2 Strict `to_dict()` / `from_dict(data, where)`, tolerant of old logs | **Done** |
| 1 | 1.3 `Spell.combat_effects()`; `DataSpell` reads its entry | **Done** |
| 1 | 1.4 Text reading returns a draft `CombatEffect` | **Dropped** (R4) |
| 1 | 1.5 One converter for described spells, features and monster abilities | **Done** (`_described_option`; R5) |
| 1 | 1.6 Migrate the spell JSON, delete `SpellMechanics` | **Done** |
| 2 | Q1 Golden picker rows as a test | **Done**: `tests/combat/fight/picker/test_picker_rows.py`, one golden per party member, homebrew monster and all described spells, in `tests/snapshots/picker_rows/` |
| 2 | 2.1 Several conditions (`conditions` tuple) | **Done** (R12, R13). Damage plus Hit Points together: **dropped** (R9) |
| 2 | 2.2 Dialog applies every condition; one repeat save ends them all | **Done**. The second amount box: dropped (R9) |
| 2 | 2.3 `instances` and a Times box in the dialog | **Done** |
| 2 | 2.4 Spell variants (a row per effect) | **Done** (Q3 resolved as suggested; R15) |
| 2 | 2.5 A use that casts a spell takes the spell's effect | **Done** |
| 2 | 2.6 `Feature.adjust_combat_effect` hook | **Done** |
| 2 | 2.7 Conditional extra damage (`when`) | **Done**, as a generated note (R14) |
| 2 | Extensions list their own uses under their parent | **Done** (R10, new) |
| S | **Spells as classes** (new direction, 2026-11-09; see its section) | S.1 base class, factory and converter **done**; S.2 the 57 spells with combat effects converted **done**; S.2c card lines as dataclasses **done** (R20); S.3 new effects go into classes **done** (R22); S.5 drift check **done** (R23); S.4 **done** (R26): all 594 spells are classes, the agents' tools switched over (R24), Q15 and DI-065 done (R25), every companion file deleted and nothing reads them |
| 3 | Lasting effects (3.1-3.6) | 3.1 **done** (R28-R34): `char["active_effects"]`, one plain dict per badge, in the new Qt-free `combat/lasting_effects/active_effects.py`; the seven old keys are read only by its `upgrade_old_keys`, where a log is read; an old fight log replays the same (`tests/combat/lasting_effects/test_active_effects.py`). 3.2 **done** (R27), ahead of 3.1: the rules conditions are data, and saves, attack rolls (all three paths), AC, damage Resistance and condition immunity read them. 3.3 **done** (R35-R40): a badge's `CombatCondition` says its `modifiers`, the record keeps them as JSON, and `modifiers_on` reads them beside the conditions and cover; Bless's 1d4 is rolled into the saves (a monster's Concentration save too, R40) and attack rolls the simulator makes, Shield of Faith's +2 counts in AC, cover's +2/+5 in Dexterity saves (DI-066); a typed total stays as typed, with the bonus as a reminder in the dialog. 3.4 **done** (R41-R47): `ExtraDamageFrom` (on the target, from its effect's caster) and `ExtraDamageOnHit` (on the attacker); Hunter's Mark's 1d6 Force on its caster's hits and Divine Favor's 1d4 Radiant on its caster's weapon hits are rolled into the hits the dialog and a monster's action buttons deal, doubled on a Critical Hit, each type resisted on its own; a typed damage total stays as typed, with the extra as a reminder in the dialog. 3.5 **done** (R48-R53): `AtTurnStart` / `AtTurnEnd` are modifiers on a badge that name a row of their spell; Heroism's Temporary Hit Points are given as its target's turn starts, and Spirit Guardians asks, as each enemy of its caster ends its turn, with a button that opens the Custom Effect dialog with its damage row picked. 3.6 **done** (R54-R56): ending a concentration also ends every record linked to it (`held_by_concentration`), a creature leaving the fight ends its concentration first, and a badge another running effect still holds is relinked to that effect's caster. Added after (Decision 17, R125, 2026-11-11): a picked spell that gives a rules condition gives a badge of its own name beside it ("Charmed" and "Friends"), with its card, and taking either off takes the other off; a picked feature too (R126: "Turn Undead" beside Frightened and Incapacitated, "Hill's Tumble" beside Prone), not a weapon or a monster's action |
| 4 | One `combat-effects` skill; feature agent; content rollout | 4.1 **done** (R57-R60): the `combat-effects` skill and `effects.py` (renamed from spell-mechanics), with the principles, a Features section, `features`, `coverage` and `notes`, and features in `check`; `is_curated` is `is_described`. 4.2 **done**: the `feature-combat-effects` agent (opus); the spell agent is `spell-combat-effects`. 4.4 **done**: `coverage`. 4.3 (content): **Curse of the Lich done** (R61-R65, 2026-11-11): spells 44/44, features 23 described, 37 nothing to apply, none read from text; Time Loop PR was already done. Next: spells level by level and features class by class, which wait for the user's go (Decision 9); ranked in Phase 9 (9.16) |
| 5 | Sheet chips, monster score | Not started |
| 6 | **Triggers** (new concept, 2026-11-11; see its section): a row or badge says *when* it's used (a hit, damage taken, dropping to 0, ...), and the simulator applies it itself (AUTO) or asks with a pop-up as it happens (ASK) | 6.1-6.3 **done** (R66-R73, 2026-11-11): `CombatTrigger` on a row (`CombatEffect.trigger`, `combat_effects/triggers.py`), `outcome_firings` with its gates and modes, and the hit hooks in all three hit paths: when Kivi hits a Large or smaller creature and deals it damage, one pop-up per Apply asks about Hill's Tumble; Apply gives Prone, spends a Giant Ancestry use and logs it, inside the hit's undo step. Only `HIT` and `MISS` fire; the other events are data. 6.4 **done** (R74-R77, 2026-11-11): a monster's hit that gives a condition in a sentence of its own ("If the target is a Large or smaller creature, it has the Prone condition", "..., and the target has the Poisoned condition until the end of its next turn", "the Grappled condition (escape DC 13)") is read as a rider row of its own ("Tree Club: Prone") with an AUTO `after=` trigger: the Hill Giant's Tree Club knocks a Large target Prone from its button and Enter and from the dialog, asks when the size isn't known, and does nothing to a Huge target or on a miss. 101 riders in the catalog. 6.5 **done** (R108-R114, 2026-11-11): as an attack roll hits, the creature hit is asked about its `HIT_BY` rows before the damage (Shield's +5 turns Clover's 20 against AC 18 into a miss and spends her Reaction and a slot; Kivi's Deflect Attacks takes its 1d10 + 8 off, `CombatEffect.damage_reduction`), and damage from a creature asks the one damaged about its `TAKES_DAMAGE` rows (Hellish Rebuke, newly described; Storm's Thunder); a Reaction used this round or an Incapacitated owner asks no more. A badge's answer to a hit, built after (Q57, R161-R166): `WhenHit`. 6.6 **done** (R127-R131, 2026-11-12): as damage would drop a creature to 0 Hit Points, it's asked first about its `DROPS_TO_ZERO` rows (Ymira's Relentless Endurance: Apply leaves her at 1, not Unconscious, a use spent, in the hit's undo step; not when killed outright), `CombatEffect.drops_to`; a creature that reduces an enemy to 0 gets its `REDUCES_TO_ZERO` rows (Dark One's Blessing's 6 Temporary Hit Points, given at once; the trigger's new `enemy_only` gate); Relentless Rage described too; damage that leaves a creature Bloodied asks about its `BLOODIED` rows (Harvest Undead, R131). 6.7 **done** for the content the parties and examples have (R132-R139, 2026-11-12): as the fight starts, `ROLLS_INITIATIVE` rows are given or asked once (Kivi's Uncanny Metabolism gives back his Focus Points, `CombatEffect.regains`; Superior Inspiration, Perfect Focus, Evergreen Wild Shape, Ever-Ready Shot, Persistent Rage); a failed save the dialog rolls asks about `FAILS_SAVE` rows (Indomitable's reroll +Fighter level, `reroll_save`, with a box for the roll made at the table); `USES` and `CombatTrigger.aim` give spells their later steps (Ice Knife's explosion on its target and the creatures added; Green-Flame Blade's fire on the creature picked). Not built: Weapon Mastery (Q38, now its own step 6.9), `CASTS_SPELL` (no source in the parties), Diamond Soul (Q64). 6.8 **done** (R140-R142, 2026-11-12): the skill's Triggers section (event, mode, gates, `when`, and when to leave one untriggered), `effects.py triggers` and the trigger counts in `coverage`, `Feature.untriggered`; both parties' features with a Trigger fact are triggered (Deflect Attacks, Uncanny Metabolism, Hill's Tumble) or say why not (8), and a test keeps it so. 6.9 **done** (R143-R148, 2026-11-12): each mastery property a wielder has is a row after its weapon's ("Longsword: Sap", `engine/items/weapon_mastery_effects.py`), fired only after the weapon picked in the dialog: Sap and Vex are AUTO badges that count for one attack roll (the new `once` and `by_caster` modifier fields; Guiding Bolt and Vicious Mockery written with them too), Slow a Speed -10 badge, Topple a DC 8 + modifier + PB Constitution save or Prone, Graze the modifier's damage on a miss, Push a reminder for a Large or smaller target, Cleave an attack roll on another creature once per turn; Nick a note on the weapon's row. 6.10 **done** (R149-R151, 2026-11-12, Q65): `TriggerEvent.ATTACKS`, asked of everyone else in the fight as the dialog or a monster's button is about to roll an attack (`attack_roll_firings`); Gabriel's Warding Flare gives the attacker a one-roll Disadvantage badge, which that roll counts and uses up. Added after (Decision 19, R156-R160, 2026-11-13): what a hit gives by itself is given as the hit lands, not as its Apply ends, so with Times 2 (Extra Attack) the second roll has the first hit's Vex (Q67); a use can spend several of its feature's uses, `CombatEffect.uses_spent` (Elemental Burst's 2 Focus Points, newly described; Q64). And (Decision 20, R161-R166, 2026-11-13) a badge answers a hit on its bearer: `WhenHit(effect, attacks, when)`, the bearer using a row of its spell on the attacker once the hit's damage is dealt, with the slot it was cast with kept on the badge; Armor of Agathys (5 Cold, 5 more per slot level, as the Ogre's Greatclub hits) and Fire Shield (2d8 Fire or Cold, asked: "within 5 feet") described, and a monster's button says whether its attack is melee or ranged (Q57). Phase 6 is done but for Q63, Q66 |
| 7 | **Stat changes while an effect is on** (new, 2026-11-11; see its section): AC formulas and floors, Immunity and Vulnerability beside the built Resistance, Speed, size, Hit Point maximum, worked out from the stored stat plus the badges, and shown on the card with their sources | 7.1-7.2 **done** (R78-R83, 2026-11-11): `ArmorClassBase` (Mage Armor) and `ArmorClassMinimum` (Barkskin) beside `ArmorClass`, worked out by `armor_class(char, stored)`, which every attack path reads through `armor_bonus`; the same effect twice adds once; `DamageImmunity` and `Vulnerability` beside `Resistance` in `_damage_type_modifier`; Mage Armor, Barkskin, Stoneskin, Protection from Energy (a row per type) and Rage described (`tests/combat/lasting_effects/test_stat_changes.py`). 7.4 **done** (R84-R89, 2026-11-11): `HitPointMaximum(amount, upcast)`, rolled as the badge is given; `hit_point_maximum(char)` is the stored `max_hp` plus the badges, read by every cap, bar and Bloodied check; giving it raises current HP as Hit Points regained, ending it caps current HP (`Action.LOSE_HIT_POINTS`, replayed); Aid and Heroes' Feast described. 7.5 **done** (R90-R93, 2026-11-11): the card's and More Info's AC is the AC in use with what changes it ("AC: 17 (15; Shield of Faith +2)", cover too), a "Max HP 35 (30; Aid +5)" line, and the defenses the conditions and badges give with where from ("Resist: ...; Bludgeoning, Piercing, Slashing (Rage)", "Cond. Immune: Frightened (Heroism)"); the player view's full rows show the AC in use. 7.3 **done** (R94-R98, 2026-11-11): `Speed(bonus, multiplier, set_to)` and `Size(steps, becomes)`, worked out by `speed_in_use` and `size_in_use`; the trigger size gates read the size in use (an Enlarged Large Ogre is Huge to Hill's Tumble); the card shows "Speed: 80 ft. (40 ft.; Haste ×2)" and, when changed, "Size Huge (Large; Enlarge/Reduce +1)"; Haste (and its lethargy row), Longstrider, Enlarge/Reduce and Large Form described. 7.6 **done** (R106, R107, 2026-11-11): the rubric's Stat changes table, `effects.py stats` (each note naming AC, a defense, Speed, the Hit Point maximum or size, marked counted or NOTE ONLY), and both parties' rows: Shield's `ArmorClass(5)`, Absorb Elements' `Resistance` (a row per type), Silence's Thunder `DamageImmunity`, Shield of Faith's restating note gone. **Phase 7 done** |
| 8 | **Rolled at the table** (new, 2026-11-11, Decision 15; see its section): whatever the simulator rolls, the GM can give it a number rolled at the table instead | **Done** (R115-R124, 2026-11-11). 8.1-8.3: a hit's extra damage (Hunter's Mark, Divine Favor) has a box per target in the Custom Effect dialog, added as typed, even to a typed damage total, Critical Hit or not; Deflect Attacks' and Stone's Endurance's reduction has a box in the trigger pop-up; the setting "Roll monsters' recharges and repeat saves" (`monsters_roll_turn_dice`) off turns those into turn reminders. 8.4-8.7 (Decision 16): a card's Set initiative... (a summon's roll, or anyone's); a box takes one roll per Times copy ("nat 1, nat 20"); a Hit Point maximum box for a pick whose badge rolls one (Heroes' Feast), and a player's dice Hit Points at a turn's start left to a turn-column button; `tests/codebase/test_roll_sites.py` fails on a new place that rolls until it's listed with its way to the table (`tests/combat/fight/test_table_rolls.py`) |
| 9 | **Closing the gaps** (audit 2026-11-24; see its section): every spell, feature, monster ability and item the combat effects don't cover yet, or cover only in part, ranked by how much it matters at the table and listed under the step that closes it | Audit **done** (2026-11-24). Most critical first (Decision 21): 9.2's saves **done** (R170, 2026-11-25): Magic Resistance (every monster with the trait, by name) has Advantage on a save against a spell; Brave, Fey Ancestry and Dwarven Resilience on saves to avoid or end their condition; War Caster on Concentration saves; Danger Sense, Gnomish Cunning and Dual Mind on their abilities' saves. Left of 9.2: Grappler's attack Advantage, Improved Critical, Sunlight Sensitivity, magic armor (with 9.8). 9.3's Attack action **done** (R171, 2026-11-26, Decision 22): a weapon row opens with Times at its owner's attacks per Attack action (Extra Attack 2, Two Extra Attacks 3, Three 4) while its Action is unspent, 1 after; Action Surge gives back the Action. Left of 9.3: Haste's action, Command's lost turn, the Initiative riders. 9.1's strikes **done** (R172, 2026-11-26): Sneak Attack, Divine Smite (and Paladin's Smite's free casting), Ensnaring Strike and Stunning Strike are asked as a hit lands, and a fired row's dice double on a Critical Hit; Kivi's Tavern Brawler Push and Grappler Punch and Grab are asked as an Unarmed Strike hits (R173); Spiritual Weapon's later attack, Produce Flame's hurl, Freedom of Movement's Swim Speed and Elemental Strikes' move are rows (R174). Left of 9.1: DI-095's pushes and the "without a spell slot" notes. 9.4 **done** but for Aura of Courage (R175, 2026-11-26): Aura of Protection's bonus on allies' saves and Pack Tactics' Advantage are counted from the battle map, and noted off it. 9.5 **done** but for Regeneration's healing and damage rerolls (R176, 2026-11-27): Evasion (the Rogue's, the Monk's, a monster's) on Dexterity saves for half, Uncanny Dodge halving a hit, and a structured Regeneration reminded of as its turn starts. 9.6 **done** for the sources the fight can see end (R177, 2026-11-27): Invisibility ends after its bearer attacks, deals damage or casts, Sleep and Turn Undead as their target takes damage, Armor of Agathys with its last Temporary Hit Point, Elemental Attunement as its bearer is Incapacitated. 9.7 **done** but for what moves on the map (R178, 2026-11-27): Hunter's Mark's and Hex's (newly described) moves and Witch Bolt's later damage are rows of a Bonus Action and no slot, held by the casting's concentration. 9.8's potions **done** (R179, 2026-11-27): a character's items that say what using them does are picker rows (12 of the 17 potions: Healing, Invisibility, Speed, Swiftness, Enlarge, Resistance, Guarding, Resolve), a Bonus Action each. Left of 9.8: magic weapons' riders, wondrous items, scrolls, poisons. 9.16's **subclass sweep started** (the user's go, 2026-11-27): every feature of a swept 2024 subclass is described or left `None` with a "(left `None`, subclass sweep)" row in the step that would close it (new 9.17 for gaps no step covers); Berserker, Champion, Open Hand, Vengeance, Hunter, Assassin, Lore, Life, Stars, Evoker, Zealot, Psi Warrior, Shadow, Ancients, Gloom Stalker, Glamour, Archfey, War, Land, Draconic, Wild Heart, Eldritch Knight, Mercy, Glory, Trickery, Sea, Abjurer, Dance, Thief and Celestial swept (tracker in 9.16); DI-120, DI-121, DI-122-DI-126 found. 9.17's bug and wiring rows **done** (R182, 2026-11-29): an extension's free row costs none of its parent's action (DI-121), a chosen damage type takes the hit weapon's only when it's a choice (DI-122), fifteen features wired with `extends=` (DI-120, DI-123, DI-124, DI-126, DI-037; nested extensions by type found and shown on the sheet), and what that unblocked described: Frenzy, Vow of Enmity, Avenging Angel, Quivering Palm, Divine Fury, Fanatical Focus, Land's Aid, Hand of Harm, Hand of Healing, Flurry of Healing and Harm, Wrath of the Sea, Stormborn, Aquatic Affinity, Guarded Mind (`tests/combat/fight/picker/test_subclass_sweep_917.py`). 9.10's **who saves done** (R183, 2026-11-29): `CombatEffect.gates` (`CombatGates`, `SaveGate`) says who an effect works on and how a target's save goes by its creature type, size, immunities, conditions and side; Hold Person, Charm Person, Friends, Turn Undead, Shatter, Ensnaring Strike, Sleep and Enlarge/Reduce use them (`tests/combat/fight/test_save_gates.py`). 9.10's **saves at other times done** but for the escape checks (R184, 2026-11-29): `repeat_save` takes a `RepeatSave`: Sleep's one second save, a failure Unconscious for the duration (`on_fail`), rolled before its Incapacitated runs out; Tasha's Hideous Laughter's save with Advantage as its target takes damage (`on_damage`); `combat/fight/repeat_saves.py` rolls both, Qt-free (`tests/combat/fight/test_saves_at_other_times.py`). Left of 9.10: gated immunities (Protection from Evil and Good, Freedom of Movement), Sculpt Spells, Mantle of Majesty, Eldritch Strike, the escape checks (Entangle, Ensnaring Strike), and Q72. 9.11's **weapon cantrips done** (R185, 2026-11-29): `CombatEffect.weapon` (`WeaponAttack`) makes True Strike, Green-Flame Blade and Booming Blade a row per weapon of the caster's that fits ("Booming Blade (Shortsword)"), with the weapon's attack bonus and damage (True Strike's with the spellcasting modifier) and the cantrip's extra dice; the hit is a weapon attack with that weapon, so Sneak Attack and the weapon's mastery follow it (`tests/combat/fight/picker/test_weapon_cantrips.py`); Green-Flame Blade's leaping fire now grows past level 5. 9.11's **answers before damage done** (R186, 2026-11-30): `TriggerEvent.WOULD_TAKE_DAMAGE` with a `damage_types` gate is asked as any damage is about to be dealt, before Resistance: Absorb Elements' row for the triggering type gives its Resistance, which halves that damage; Stone's Endurance takes its roll off any damage, not only a hit's; Superior Hunter's Defense described (`combat/lasting_effects/damage_firings.py`, `tests/combat/lasting_effects/test_before_damage_triggers.py`); DI-118 fixed. 9.11's **attacks with the weapon just used done** (R187, 2026-11-30): `WeaponAttack(just_used=True)` makes a feature's row per weapon, each asked only after a picked attack with that weapon, and `unarmed=True` adds the Unarmed Strike; `TriggerEvent.HIT_OR_MISS` fires after the owner's attack roll either way; Horde Breaker and Retaliation described (`tests/combat/fight/test_weapon_just_used.py`). Left of 9.11: the rest of its table (Psionic Power's riders, split beams, Enlarge's 1d4, Soul of Vengeance, ...). Next: the rest of 9.11 (rank 5: Protective Field and the Psi Warrior rows with Psionic Power, Dazzling Footwork), the rest of 9.10 (rank 3-5), or 9.9 once the summon-framework plan's S4.3 is built |
| 10 | **Adjustments** (new, 2026-11-28, Decision 26; see its section): one feature changing another's effect, as data | **Built** (R180, 2026-11-28): `Feature.combat_adjustments` and `engine/features/combat_adjustments.py` replace `adjust_combat_effect`; `Applies` (parent, features by class, spells by school/list/level/slot; deals, heals, rows) and DROP/SET/ADD `Change`s made in a fixed order; the picker's rows and the Use/Cast buttons' badges go through `adjusted`; the six hooks moved; Disciple of Life, Supreme Healing and Roving Aim described. **Second pass** (R181, 2026-11-28, Decision 27): a SET change says itself when it conflicts (`Change.conflicts`), a change decides from the row as its phase found it (`AdjustContext.before`), so the order never matters; `Adjustment(variant=)` adds another way to use a row (Fleet Step described); `ActionType.NO_ACTION`; `CombatEffect.concentration` is None (the spell's) / True / False; a which-mechanism table. Next: the changes in its "Not built yet" table (`AreaAtLeast`, weapon rows, a variant spending its adjuster's own resource) |

**Content described so far.** Spells: 57 (2024) + 1 (2014), all as classes
(every spell is a class since S.4; 58 have combat effects);
Lightning Bolt (2026-11-09) was the first written through S.3's `add`. Added
2026-11-09: Burning Hands, Charm Person, Chill Touch, Command (5 options),
Divine Smite, Sacred Flame, Scorching Ray, Shield of Faith; upgraded from notes
to fields: Eldritch Blast and Magic Missile (`instances`), Ice Knife (two
steps), Tasha's Hideous Laughter (two conditions), Toll the Dead (a row for a
hurt target). Features of the Curse of the Lich party: Channel Divinity (Divine
Spark heal and harm, Turn Undead), Radiance of the Dawn, Warding Flare, Lay on
Hands, Paladin's Smite, Sneak Attack. With modifiers on their badge (3.3):
Bless (`D20Bonus` 1d4 on attack rolls and saving throws) and Shield of Faith
(`ArmorClass(2)`); with extra damage on their badge (3.4): Hunter's Mark
(`ExtraDamageFrom` 1d6 Force) and Divine Favor (`ExtraDamageOnHit` 1d4
Radiant on weapon attacks; newly described, R47); with triggers on their
badge (3.5, both newly described): Heroism (`ConditionImmunity` to
Frightened and `AtTurnStart` of its "Heroism: Temporary Hit Points" row)
and Spirit Guardians (`AtTurnEnd` of its "Spirit Guardians: damage" row,
for its caster's enemies, with a `when`), so 61 spells have combat effects.

**6.9 (2026-11-12).** Weapon Mastery rows for every wielder with the
mastery (the parties: Edmund's Longsword Sap and Handaxe Vex, Thum's
Shortsword and Halfling's Trick Vex, Hanna's Longbow Slow and Shortsword
Vex, Obmar's Sulvesburg's Folly Push; Nick on Obmar's Dagger and Light
Hammer and Thum's Scimitar as a note). Guiding Bolt's and Vicious
Mockery's "next attack roll" notes are badges now (`once`).

**6.7 (2026-11-12).** As the fight starts (`ROLLS_INITIATIVE`,
`regains`): Uncanny Metabolism (its note gone), Perfect Focus, Superior
Inspiration, Archdruid (Evergreen Wild Shape, and Nature Magician as a
note), Ever-Ready Shot, Persistent Rage. On a failed save: Indomitable
(`reroll_save`). Later steps: Ice Knife's explosion (`USES`,
`ALSO_OTHERS`) and Green-Flame Blade's leaping fire (`HIT`, `ANOTHER`).

**6.6 (2026-11-12).** With Hit Point triggers: Relentless Endurance
(Orc; `DROPS_TO_ZERO`, `drops_to=1`), Relentless Rage (Barbarian 11;
`drops_to` twice the level, its save a `when`) and Dark One's Blessing
(Fiend Warlock 3; `REDUCES_TO_ZERO`, `enemy_only`, Charisma modifier +
Warlock level Temporary Hit Points, at least 1) and Harvest Undead
(Necromancer 10; `BLOODIED`, healing the Wizard level, a Reaction).

**4.3, Curse of the Lich (2026-11-11).** The party's last 14 spells: Booming
Blade and Green-Flame Blade (an attack row as True Strike's, and a later
step each: the Thunder for moving, the leaping fire), Protection from Evil
and Good (a badge with `AttacksAgainst` Disadvantage and a `when`), See
Invisibility (a badge on the caster), Silence (Deafened, with a note), and
`[]` for Elementalism, Mage Hand, Prestidigitation, Ceremony, Comprehend
Languages, Detect Magic, Silent Image, Misty Step and Zone of Truth: 75
spells have combat effects. The party's 46 features left: Kivi's Monk
(Martial Arts' Bonus Unarmed Strike, Flurry of Blows, Patient Defense's
Dodge badge, Step of the Wind, Deflect Attacks and its redirect, Uncanny
Metabolism, Elemental Attunement and its Strength save), Giant Ancestry
(all six ancestries), Large Form (from level 5), Edmund's Divine Sense and
Abjure Foes (Channel Divinity), Sacred Weapon, Fiendish Legacy's and Fey
Touched's free castings, Obmar's Second Wind and Illuminated Cartography,
Thum's Steady Aim; the rest `[]` (senses, proficiencies, languages,
Spellcasting, riders on weapon rows, the owner's own resistances).

**7.1-7.2 (2026-11-11).** With stat changes on their badge: Mage Armor
(`ArmorClassBase(13, DEX)`), Barkskin (`ArmorClassMinimum(17)`), Stoneskin
(`Resistance` to Bludgeoning, Piercing and Slashing), Protection from
Energy (a row per type: Acid, Cold, Fire, Lightning, Thunder) and the
Barbarian's Rage (Resistance, Strength Advantage, its damage as a note):
79 spells have combat effects (`effects.py check`).

**7.4 (2026-11-11).** Aid (`HitPointMaximum("5", upcast="5")`, "up to
three creatures") and Heroes' Feast (24 hours: Resistance to Poison,
immunity to Frightened and Poisoned, `HitPointMaximum("2d10")`): 81
spells have combat effects.

**7.3 (2026-11-11).** Haste (`Speed(multiplier=2)`, `ArmorClass(2)`,
Advantage on Dexterity saves, its extra action as a note, and a "Haste:
lethargy" row), Enlarge/Reduce (a row each: Enlarge `Size(steps=1)` with
Strength Advantage, Reduce `Size(steps=-1)` with a Constitution save and
Strength Disadvantage; the 1d4 as a note), Longstrider (`Speed(bonus=10)`,
its Speed note gone) and Large Form (`Size(becomes=LARGE)`,
`Speed(bonus=10)`): 83 spells have combat effects.

**7.6 (2026-11-11).** The parties' rows with a stat in a note: Shield
(`ArmorClass(5)` on its caster until the start of its next turn; the
triggering attack and Magic Missile stay notes), Absorb Elements (a row per
type, `Resistance` on its caster until the start of its next turn; the
melee hit's 1d6 stays a note), Silence (a "Silence" badge with
`DamageImmunity` to Thunder beside Deafened) and Shield of Faith (its note
only said the +2 again, gone). Sleep's "immune to Exhaustion" and Patient
Defense's "Speed is 0" read a stat as a gate and stay notes. Spirit
Guardians' halved Speed (an area, in no party) stays a note.

**Verified 2026-11-09 (after S.3):** full suite passes (9,917); every
picker-row change reviewed field by field against the previous golden.

**Verified 2026-11-09 (after S.4's levels 1-9, R25):** full suite passes
(10,612); picker goldens unchanged; drift check clean; `build_stats.json`
unchanged. Every sheet line that changed was read: 41 builds' spell cards
in the 2024 wording (R20: "1 action" -> "Action", "1 Hour" -> "1 hour",
"60ft" -> "60 feet", "Concentration up to 10 minutes" -> "up to 10
minutes", the badge still shown), Gate's and Yolande's Regal Presence's
components slips (DI-062), and Ceremony's Ritual tag on three builds
(DI-065); Armor of Agathys' "1 hour" in six More Info goldens.

**Verified 2026-11-09 (3.2, R27):** full suite passes; picker goldens and
sheet snapshots unchanged; pyright clean on the changed files; 175 new tests
(`test_combat_modifiers.py`, `tests/combat/ui/test_condition_rolls.py`) with
expected values from the glossary's condition entries. The rules-checker
found every counted modifier right, sentence by sentence, and 7 gaps: 5 fixed
(see R27's last point), 2 logged (DI-067, DI-068).

**Verified 2026-11-09 (S.4 done, R26):** full suite passes (10,011; six fewer than before
R26's last step, the removed `blocks_from_json` tests); no snapshot changed;
spell-mechanics `check` and usage-tags `check` OK (594 of 594 spells
tagged, 58 with combat effects); the converter's parity check passed for
Gate Seal.

**Verified 2026-11-09 (3.1, R28-R34):** full suite passes but for the
three `test_format_changed.py` tests of DI-020 (10,028 passed); no snapshot
or golden changed; `./typecheck.sh Combat` 0 errors before and after. Parity
with the code before 3.1: one scripted fight (custom conditions with timers
and notes, a repeat save ending two conditions, Bless cast, a timer and a
note given again, five turns, an undo, a removal, then the log continued in
a fresh window for three turns) played by HEAD's code (a `git archive` copy)
and by the new code gave identical conditions, badge tooltips and colours,
card texts, log lines and turn reminders. **Re-verified on top of 3.2**
(rebased onto 8b7b78ff): full suite passes (10,206 passed, 4 skipped, 20
xfailed; the DI-020 tests pass once `format_changed.sh` is checked out with
LF, as in the main checkout); no snapshot or golden changed; `./typecheck.sh
Combat` 0 errors, as on main; 3.2's `test_combat_modifiers.py` and
`tests/combat/ui/test_condition_rolls.py` pass. The same scripted fight played by
8b7b78ff's code and by the rebased code matched step for step, and the
rebased code continuing the old-key log 8b7b78ff wrote matched 8b7b78ff
continuing it.

**Verified 2026-11-10 (3.3, R35-R40, after review):** full suite passes
(10,279 passed, 4 skipped, 20 xfailed, with the worktree's shell scripts
checked out with LF, DI-020); no sheet snapshot changed; three picker
goldens changed, each only by a `badge_modifiers` entry on the Bless and
Shield of Faith rows (`caster_described_spells`, Gabriel's and Edmund's);
`./typecheck.sh Combat` 0 errors, as on main; spell-mechanics `check` OK;
71 new tests. One expected value changed on purpose: a Half Cover target's
Dexterity save row reads "DEX +5 (cover)" (DI-066). Review found a monster's
Concentration save rolled outside `roll_save` (DI-071, fixed: R40) and two
tests that didn't prove the record went; both fixed. Parity with main
(3ed1d427, a `git archive` copy): one scripted fight with neither Bless,
Shield of Faith nor cover (custom conditions with a timer, a turn edge and
notes, a save effect with damage and a repeat save ending two conditions,
rolled, typed and monster attack rolls with condition modes, Hold Person
cast, two Concentration saves the monster rolls itself, five turns, an undo,
a removal, direct saves with Exhaustion, then a copy of the log continued
in a fresh window for three turns) gave identical cards, badge tooltips and
colours, dialog target rows and tooltips, log lines, status and reminder
texts, and combatant state (the records' new empty `modifiers` left out).

**Verified 2026-11-10 (3.4, R41-R47):** full suite passes (10,340 passed, 4
skipped, 20 xfailed); no sheet snapshot changed; three picker goldens
changed, each line read: a `badge_modifiers` entry (`ExtraDamageFrom` 1d6
Force) on the Hunter's Mark rows (`caster_described_spells`, Hanna's spell
and her Favored Enemy use, which casts it), and Divine Favor now described
(Edmund's row: `condition` "Divine Favor", `is_curated` true, its
`badge_modifiers` and its note in place of "Its text states damage that
isn't filled in: check it."; a new row in `caster_described_spells`).
`./typecheck.sh Combat` 0 errors, as on main; spell-mechanics `check` OK
(59 of 594 spells with combat effects); 59 new tests
(`tests/combat/fight/test_extra_damage.py`, 57, and two in `tests/combat/lasting_effects/test_active_effects.py`),
expected values from Hunter's Mark's and Divine Favor's text and the
glossary's Critical Hit, Resistance, Weapon Attack and Unarmed Strike.
Parity with main (d0b8085d, a `git archive` copy), seeded dice: one
scripted fight with neither spell (Bless cast on two; rolled attacks, a
Times 3 with misses, a save effect, three monster Bite buttons with a
Critical Hit and a miss applied with Enter, a typed attack roll and damage
in the main window, Edmund's Longsword and Handaxe picked in the dialog, one
with Times 2 and one with a typed total, an undo, four turns, then a copy of
the log continued in a fresh window with an attack and three turns) gave
identical cards and tooltips, dialog target rows and tooltips, result
label and Damage field texts, log lines (and which are public), the player
link, and combatant state, byte for byte. The same fight with Hunter's Mark
on the Tiger and Divine Favor on Edmund logged "Pirate's Hunter's Mark: +1
Force (1d6)" before "Tiger takes 5 Slashing ..." and "Tiger takes 1 Force
damage from Pirate", "Edmund's Divine Favor: +4 Radiant (1d4)" on each
weapon hit (none on the typed total), filled the Bite button's Damage field
with "6 Piercing + 5 Force", and the player link's hit lines read "5
Slashing + 1 Force" and "6 Slashing + 4 Radiant".

**Verified 2026-11-12 (6.10 and Q56, R149-R155), low overhead:** every
combat test file, the picker goldens, skill-script, trigger and mastery
files pass (3,407 picked by `-k`; not the full suite, no character-creation
tests: no sheet changes); `effects.py check` OK; `coverage` for
Curse of the Lich now says 25 described, 35 nothing to apply, Trigger facts
4 triggered and 3 left to the GM. 14 new tests in
`tests/combat/lasting_effects/test_attack_roll_triggers.py` from Warding Flare's text (asked as an
enemy attacks an ally or Gabriel, not an ally's roll, not with the Reaction
used, Incapacitated or no uses left; a monster button's and the dialog's
roll made with Disadvantage once applied, the badge used up, one undo; skip;
the setting off; a typed roll not asked), 6 in
`tests/combat/fight/picker/test_feature_combat_effects.py` and `tests/combat/ui/test_custom_effect.py`
from Fey Touched's and Fiendish Legacy's (each free casting counted on its
own, no slot spent, a second one asked about, replayed), 2 in
`tests/combat/lasting_effects/test_hit_by_triggers.py` from Magic Initiate's (the free Shield asked
before a slot's, spending its use and the Reaction but no slot). Five picker
goldens changed, each line read: Edmund's False Life (Fiendish Legacy),
Thum's Misty Step and Detect Magic (Fey Touched) count `1/1` under their own
names and their note changed; Clover's and Dessie's new "Shield (Magic
Initiate)" row (`1/1`, Shield's badge and `hit by` trigger); Gabriel's
Warding Flare gained its badge, `attacks` trigger and new note. The
`party` fixture of `tests/combat/lasting_effects/test_hit_by_triggers.py` now starts with
Clover's free Shield spent, so its older tests still test a slot's Shield.

**Verified 2026-11-12 (6.9, R143-R148), low overhead:** every combat test
file, the spell-class, skill-script and new `tests/combat/fight/test_weapon_mastery.py`
files pass (3,775; not the full suite); `effects.py check` OK;
pyright 0 errors on every changed file. 17 new tests, with expected values
from the mastery text and Edmund's sheet (Strength +4, PB 2: Topple DC 14,
Graze 4 Slashing, Cleave +6 for 1d12): the rows as data, `once` and
`by_caster` round-tripped and refused where they mean nothing, and in the
window Sap given with no pop-up on a Longsword hit, counted as the Ogre's
Greatclub button rolls, used up and given back by one undo; no Sap on a
miss; Vex only for Thum's next roll; Slow -10 feet once for two hits; Push
asked for an Ogre, not a Hill Giant; Topple's Prone on a failed save;
Graze on a miss; Cleave on the other Ogre, once a turn. Eight picker
goldens changed, each line read: the mastery rows (Edmund, Thum, Hanna,
Obmar), the Nick note on three weapons, and Guiding Bolt's and Vicious
Mockery's notes become their once-badges (Clover, Gabriel, Obmar, Thomas,
the spells' golden). One sheet snapshot changed, read with `snapshot_diff`:
Thum's Halfling's Trick shows "Mastery: Vex ✓" (DI-080). One older test
(`test_a_mark_from_before_extra_damage_adds_nothing`) hung on an unanswered
pop-up until masteries followed only the weapon picked (R144).

**Verified 2026-11-12 (6.8, R140-R142), low overhead:** `effects.py
triggers` exits 0 for both parties and `coverage` reads "Trigger facts 3
triggered, 4 left to the GM, 0 to do" (Curse of the Lich) and "0
triggered, 4 left to the GM, 0 to do" (Time Loop PR); `check` OK; the
feature, picker-row, hit and initiative trigger tests (211), the skill
script tests (27, with the new party trigger test) and the `.claude`
config tests (82, the agent index rebuilt for the skill's new description)
pass; pyright 0 errors on the changed tool, `Feature.py` and the test. No
golden changed: `untriggered` isn't shown in the picker.

**Verified 2026-11-12 (6.7, R132-R139), low overhead:** every combat test
file (as for 6.6, with the three new ones: 2,502) passes;
`effects.py check` OK; pyright 0 errors on every changed file but
one older error in `tests/codebase/test_roll_sites.py:138` (the AST visitor's type,
not touched here). 40 new tests in `tests/combat/lasting_effects/test_initiative_triggers.py`,
`tests/combat/lasting_effects/test_spell_step_triggers.py` and `tests/combat/lasting_effects/test_failed_save_triggers.py`,
with expected values from Uncanny Metabolism's, Perfect Focus's, Superior
Inspiration's, Evergreen Wild Shape's, Ever-Ready Shot's, Persistent Rage's,
Indomitable's, Ice Knife's and Green-Flame Blade's text. Three picker
goldens changed, each line read: Kivi's Uncanny Metabolism gained its
`rolls initiative` trigger and lost "reset them by hand"; Green-Flame
Blade's leaping fire (Clover, the spells' golden) gained its `hit`,
`after`, `aim: another` trigger and lost "After a hit:"; Ice Knife's
explosion gained its `uses` trigger and the shard lost "pick Ice Knife:
explosion next". One older test (`test_kivis_rows_with_a_trigger`) counted
Kivi's triggered rows; it reads them by name now.

**Verified 2026-11-12 (6.6, R127-R131), low overhead:** every combat test
file (`tests/test_combat*.py`, the trigger, hit-by, picker-row, stat-change,
extra damage, active effect, concentration, modifier, table-roll, roll-site
and spell, feature and monster combat-effects files: 2,462 with the new
ones; not the full suite) passes; `effects.py check` OK; pyright 0
errors on every changed source file and `tests/combat/lasting_effects/test_hit_point_triggers.py`.
30 new tests there, with expected values from Relentless Endurance's, Dark
One's Blessing's, Relentless Rage's and Harvest Undead's text and the
rules' Instant Death:
the model fields and gates, the questions and buttons, and in the window a
typed hit that would drop Ymira (Apply: 1 HP, no Unconscious, the use
spent, the damage line's `knockout` false; Skip: 0 HP and Unconscious; one
undo), a second drop with no use left, damage that leaves her standing,
temporary Hit Points and Resistance counted first, a hit of two types asked
once, the setting off (a button, and the late pick bringing her back to 1),
and Wrenna's knockout of the Ogre giving 6 Temporary Hit Points (and one
undo taking them back), a hit that doesn't, and none for an ally; and
Mordecai's Harvest Undead asked once as damage leaves him Bloodied
(healing 20, his Reaction spent), not again while he stays Bloodied, nor
as he drops to 0. No picker golden changed: no party member has these
features at its level.

**Verified 2026-11-11 (6.5, R108-R114), low overhead:** every combat test
file (`tests/test_combat*.py`, the trigger, picker-row, stat-change, extra
damage, active effect, concentration, modifier and spell, feature and
monster combat-effects files: 2,494 with the new ones; not the full suite)
passes; `effects.py check` OK (85 of 594 spells); pyright 0 errors on
every changed source file and `tests/combat/lasting_effects/test_hit_by_triggers.py`. 36 new tests
there, with expected values from Shield's, Deflect Attacks', Stone's
Endurance's and Hellish Rebuke's text and the glossary's Reaction: the
model field, the gates (a miss, a used Reaction, Stunned, Shield already
on, the attacker's own rows), the questions, and in the window a typed hit,
an attack roll then its damage, a monster button and Enter, the dialog, a
second hit the same round, Skip, one undo, the setting off, Deflect Attacks
taking 9 and taking it all, and Hellish Rebuke after a hit and after damage
with no attack roll. Four picker goldens changed, each line read: Shield's
rows (Clover, Dessie, the spells' golden) gained `{"event": "hit by"}` and
a note for a Shield picked by hand; Kivi's Deflect Attacks gained its
trigger (with the B/P/S `when`) and `damage_reduction` "1d10 + 8" (DEX 4 +
Monk 4) and lost the note that said it; the spells' golden gained Hellish
Rebuke (DC 15 DEX, 2d10 Fire, half, upcast 1d10, a Reaction). One older test
read Kivi's only triggered row; he has two now.

**Verified 2026-11-11 (6.4, R74-R77), low overhead:** every combat test
file (`tests/test_combat*.py`, the effects, triggers, picker rows, spell,
feature and monster combat-effects files: 2,237; not the full suite)
passes; `effects.py check` OK; pyright 0 errors on the changed
source files and `tests/combat/lasting_effects/test_hit_triggers.py`. 25 new tests there (95 in
all), with expected values from the stat blocks' text: Tree Club and Trash
Lob as rows, the rider shapes (a turn's duration, the source's or the
target's; two conditions; an escape DC "from one of two claws"; "until the
grapple ends"; a MeleeAttack's "If the target is Medium or smaller"; "While
Grappled, ..." after it), a `when` and "Once per turn", five sentences that
say more and stay text, and in the window the button and Enter, the dialog,
Times 2, a Huge target, a miss, an unknown size, a typed hit, one undo, and
an escape DC on the badge. No picker golden changed: the party has no
monster rows, and the four homebrew monsters' hits are written as combat
effects (Mirelle's) or say more than a rider (Curse Body Broken's "if ...
doesn't have another creature grappled"). Five older tests that read a
hit's condition off its attack row now read it off the rider row (Bite's
Grappled, the Lich's Paralyzing Touch twice, the Tiger's Rend).

**Verified 2026-11-11 (6.1-6.3, R66-R73), low overhead:** 20 combat test
files pass (1,490: the new `tests/combat/lasting_effects/test_hit_triggers.py` with 70 tests,
`test_turn_triggers.py` unchanged and passing, extra damage, active
effects, picker rows, feature, spell and monster combat effects, the Custom
Effect dialog's files, fast play, settings, layering; not the full suite);
`effects.py check` OK (75 of 594 spells); pyright 0 errors on
`combat/ui`, `combat/lasting_effects`, `model/content` and the changed tests
and script. One picker golden changed, Kivi's, in one row (Hill's Tumble):
its note went and a `trigger` key came, `{"event": "hit", "largest_target":
"Large", "needs_damage": true}`, nothing else. The tests take their values
from Hill's Tumble's text (a Large Ogre asks, a Huge Hill Giant, a miss, 0
damage after Immunity, no uses left, an already Prone Ogre give nothing, an
unknown size asks with the reason, 2 uses at Proficiency Bonus 2), and drive
each hit path once: an attack roll and damage typed together, the Attack
roll field's Enter then the Damage field's, a monster action button, and
the Custom Effect dialog's attack loop (Times 2 asks once). The pop-up was
looked at in a screenshot.

**Verified 2026-11-11 (4.3, Curse of the Lich, R61-R65), low overhead:**
every combat test file plus the spell, feature and monster combat-effects
tests pass (3,380; not the full suite); `effects.py check` OK (75 of
594 spells); pyright 0 errors on every changed source file (the test file
keeps its DI-060 errors). Picker goldens: the six party members' and
`caster_described_spells`, every changed row read field by field against
the rules text (Kivi's strikes +6 / 1d6 + 4 like his Unarmed Strike row,
Deflect Attacks 1d10 + 8 (DEX 4 + Monk 4), its redirect DC 13; Sacred
Weapon +2 (Edmund's CHA); Clover's leaping fire 4 Fire; Second Wind 1d10 +
1); the rows that went are the `[]` features, which the picker hides.
Five tests picked Edmund's Channel Divinity row, now Divine Sense (a use of
it, still logged and counted as Channel Divinity); one needed an always-on
feature that isn't described, which Edmund no longer has, so it adds one.

**Verified 2026-11-10 (4.1/4.2, R57-R60), low overhead:** the spell,
feature and monster combat-effects tests, the picker goldens, the Custom
Effect dialog's tests and `test_claude_config.py` (the agent index) pass
(1,987); the picker goldens changed only by `is_curated` -> `is_described`;
`effects.py check` OK (61 of 594 spells, party features of every
campaign); `./typecheck.sh` adds no errors (the three in
`test_feature_combat_effects.py` and `test_monster_combat_effects.py` are
on HEAD too, DI-060). `coverage`: Curse of the Lich spells 30/44, features
8 described, 6 nothing to apply, 40 read from text, 6 extensions without
effects; Time Loop PR spells 33/33, features none left.

**Verified 2026-11-10 (3.6, R54-R56), low overhead:** every combat test
file passes (`tests/test_combat*.py`, summons, party allies, picker rows,
wild shape and the effects files: 1,727 + 985 tests; not the full suite);
no picker golden changed; `./typecheck.sh` 0 errors on every changed file;
20 new tests (`tests/combat/lasting_effects/test_concentration_effects.py`), expected values from
the glossary's Concentration and Bless's text.

**Verified 2026-11-10 (3.5, R48-R53), low overhead:** every combat test
file passes (40 files, 3,407 tests; not the full suite); one picker golden
changed (`caster_described_spells`), by four new rows, each read: Heroism
and its Temp HP row, Spirit Guardians and its damage row (DC 15 WIS, 3d8
Radiant, half, upcast 1d8, `counts_uses` false); no party member's golden
changed (none has either spell). `./typecheck.sh` 0 errors on every changed
file; spell-mechanics `check` OK (61 of 594 spells with combat effects); 36
new tests (`tests/combat/lasting_effects/test_turn_triggers.py`).
