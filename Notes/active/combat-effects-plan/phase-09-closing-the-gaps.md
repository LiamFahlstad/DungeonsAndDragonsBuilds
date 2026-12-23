# Closing the gaps (Phase 9, audit 2026-11-24)

Part of the [combat effects plan](README.md).

**Why.** Phases 1-8 built the vocabulary and the engine, and both parties
are described. What's left is what the combat effects don't cover yet:
spells, features, monster abilities and items with no effects at all, and
described rows whose rules the simulator only partly applies, the rest
left to the GM in a note. An audit on 2026-11-24 listed every such gap and
ranked it by how much it matters at the table. This phase turns that list
into steps. Each gap is listed under the step that closes it; the long
name lists are in the Appendix at the end of this plan.

**How it was audited.** `.claude/skills/combat-effects/effects.py`
(`coverage`, `check`, `compare`, `notes`, `stats`, `triggers --all`), a
dump of every described row's notes and badge modifiers, a walk of every
`builds/examples` build's features, and counts over `content/monsters` and
`content/items`. `check` passes; nothing here is a rubric
violation.

**Keeping it current.** When a step lands, take the rows it closed out of
its tables (or say what's left of them), refresh the counts in "Coverage"
from `effects.py coverage`, and tick the step in Status. A gap found
later goes in the table of the step that would close it, ranked the same
way.

## Rank and kind

**Rank (1-10): how much it matters at the table.**

| Rank | Meaning |
|---|---|
| 9-10 | Comes up in most fights and the simulator's result is silently wrong |
| 7-8 | Common (a staple spell, class feature or monster trait), and wrong or left to memory with a real swing |
| 5-6 | Comes up regularly; a note reminds the GM, or the swing is moderate |
| 3-4 | Occasional, or a small effect |
| 1-2 | Rare, cosmetic, or not about combat |

The gaps in the step tables are ranked by hand. The long lists in the
Appendix (571 spells, 586 features, 102 monster abilities) are ranked by a
heuristic: the item's `usage_tags` (damage/control > heal/buff/summon >
utility), its level (cantrips and levels 1-3 are used most), and hand-set
ranks for the staples. A spell with no effects still gets a row read from
its text, so those lists stop at 8.

**Kind: what fixing it takes.**

- **Now**: the fields that exist already could express it; only the content
  needs writing.
- **Field**: needs a new field or modifier on the model.
- **Engine**: needs the simulator (or battle map) to see something it
  doesn't.
- **Table**: decided at the table by design (principle 8); listed only so
  it's known, in "Left to the table" at the end of this phase.

A source marked **`[]`** in a table (e.g. "War Caster (Clover, `[]`)")
returns nothing to apply, though part of its text does act in a fight.
These are the nearest thing to bugs in the audit: the rubric keeps `[]` for
features with nothing to put on a creature.

## Coverage (2026-11-24)

| What | Described | Nothing to apply (`[]`) | Not described | Notes |
|---|---|---|---|---|
| Spells (all 662 classes) | 75 | 16 | **571** | Only the two parties' spells are done (9.16, Appendix A.1) |
| Curse of the Lich party | spells 44/44; features 26 | 34 | 0 | 50 passive (no row); 3 Trigger facts left to the GM. 4 of the `[]` ones do something in a fight (marked `[]` in the steps) |
| Time Loop PR party | spells 33/33; features 7 | 19 | 0 | 41 passive; 4 Trigger facts left to the GM. Alert is `[]` (9.3) |
| Grim's Castle party | none | none | none | No party members yet |
| Features of all 115 example builds (714 classes, each once) | 41 | 28 | **424 read from text, 161 extensions with no row** | 60 passive; 181 Trigger facts with no trigger and no reason (9.16, Appendix A.3-A.5) |
| Feature classes in `content/features` (about 1,171) | about 92 define `combat_effects` | | about 1,000 | Rough count: classes whose own body defines the method |
| Monster abilities, official `monsters.py` (2,194) | 291 structured + 775 with effects | | 1,128 freeform | Read from text at runtime (9.13) |
| Monster abilities, homebrew (204) | 65 structured + 37 with effects | | 102 freeform | 9.13, Appendix A.6 |
| Items: potions, scrolls, poisons, wondrous items (39 classes) | 0 | | **all** | No item reaches the combat picker (9.8) |
| Magic weapons and armor (38 classes) | fixed extra damage only | | 21 with text-only riders | 9.8, 9.2 |
| Summon spells (`summons()` on a spell's class) | 0 | | **all** | No spell class overrides it yet (9.9) |

## The worst gaps (rank 7+)

| Rank | Gap | Step | Kind |
|---|---|---|---|
| 9 | ~~Monsters' Magic Resistance (about 74 monsters) isn't counted in saves against spells~~ **counted** (R170) | 9.2 | Field |
| 9 | ~~Extra Attack (6 classes) has no row; the GM sets Times by hand~~ **Times opens at the attack count** (R171) | 9.3 | Engine (action economy) |
| 8 | ~~Pack Tactics (22 monsters): Advantage with an ally within 5 feet isn't counted~~ **counted from the map** (R175) | 9.4 | Field/Engine |
| 8 | ~~Aura of Protection: + Charisma modifier to allies' saves within 10 feet isn't counted~~ **counted from the map** (R175) | 9.4 | Field/Engine |
| 8 | ~~Sneak Attack has no hit trigger: picked by hand, crit doubling by hand~~ **asked as a weapon hits, crit doubled** (R172) | 9.1 | Now (+ a Finesse gate) |
| 8 | ~~Stunning Strike: read from text~~ **described, asked as a melee hit lands** (R172) | 9.1 | Now |
| 8 | ~~Action Surge, Two Extra Attacks: read from text~~ **described** (R171) | 9.3 | Engine |
| 8 | Staple damage cantrips and spells undescribed: Fire Bolt, Ray of Frost, Sorcerous Burst, Hex, Bane, Counterspell, the smites, Spirit Shroud, Hypnotic Pattern, ... (45 at 8) | 9.16 | Now |
| 7 | ~~War Caster's Advantage on Concentration saves isn't counted, though the simulator rolls them (Clover)~~ **counted** (R170) | 9.2 | Field |
| 7 | Regeneration (11 monsters) isn't applied at turn start (reminded of; R176) | 9.5 | Field |
| 7 | ~~Evasion, Uncanny Dodge: not counted~~ **counted** (R176) | 9.5 | Field |
| 7 | ~~Invisibility doesn't end when the bearer attacks or casts~~ **ends then** (R177) | 9.6 | Field |
| 7 | ~~Divine Smite / Paladin's Smite have no hit trigger~~ **asked as a melee hit lands** (R172) | 9.1 | Now |
| 7 | ~~Spiritual Weapon's repeat attack on later turns~~ **a row** (R174; its move on the map is 9.14's) | 9.7 | Field |
| 7 | ~~Potions of Healing aren't in the picker~~ **rows** (R179) | 9.8 | Field (rows for items) |
| 7 | Breath Weapon, Reckless Attack, Great Weapon Master, Sharpshooter, Superiority Dice: read from text | 9.16 | Now / Field |

## Steps

The order (Decision 21: most critical first): the rank-9 gaps, which are
silently wrong in most fights (9.2, 9.3), then what the model can already
say (9.1: content only, cheap, no engine change), then by the highest rank
each step closes. A step whose design isn't settled starts with its open
question (Q70, Q71).
Two steps lean on other plans: 9.9 on
[summon-framework-plan.md](../summon-framework-plan.md), and 9.14 on
[combat-arena-plan.md](../../done/combat-arena-plan.md) and
[combat-area-gaps-plan.md](../../backlog/combat-area-gaps-plan.md), so check their
Status before starting either. The content sweep (9.16) waits for the
user's go (Decision 9); 9.1's sources are ones a step or a party needs,
which Decision 9 allows.

| # | Step | Top rank | Kind | Done when |
|---|---|---|---|---|
| 9.1 | What the model can already say: the strike features' hit triggers (**done**, R172), the party's `[]` features that need only rows, and the other **Now** rows | 8 | Now (+ a Finesse/Ranged gate) | Each source's rows do what its text says, with tests from the rules text; Sneak Attack is asked once per turn after a Finesse or Ranged hit, and its dice double on a Critical Hit by themselves; the picker goldens change only for these sources |
| 9.2 | Always-on modifiers on features, monster traits and armor (Decision 21, R170) | 9 | Field | **Saves done** (R170): a monster with Magic Resistance has Advantage on a save the dialog rolls against a spell, and against a feature's effect it's a note; War Caster's Advantage is in a Concentration save; the save's log line, the dialog's save row and the card's Concentration check name what gives it; nothing the sheet already counts is counted twice. Left: the attack and Critical Hit rows of its table |
| 9.3 | Actions and the turn order: Extra Attack, Action Surge, Haste's action, a lost turn, Initiative riders (Decision 22, R171) | 9 | Engine | **Attack action done** (R171): an Extra Attack owner's weapon row opens with Times 2 (3 with Two Extra Attacks, an extension) while the Action is unspent; Action Surge gives back the Action. Left: Command: Halt shows on the target's turn; Haste's extra action; the Initiative riders |
| 9.4 | Auras and Pack Tactics, with distances from the battle map (**done** but for Aura of Courage, R175) | 8 | Field/Engine | On the map, an ally within 10 feet of a Paladin with Aura of Protection adds the Paladin's Charisma modifier to a save the dialog rolls, and one 15 feet away doesn't; Pack Tactics gives Advantage with an ally within 5 feet of the target; off the map the GM is asked (principle 8). Needs 9.2 |
| 9.5 | Damage outcomes: Evasion, Uncanny Dodge, Regeneration, damage rerolls (**done** but for Regeneration's healing and the rerolls, R176) | 7 | Field | Evasion turns a successful Dexterity save for half into no damage and a failure into half; Uncanny Dodge halves a hit's damage and spends the Reaction; Regeneration heals at its turn's start, not after the damage types that stop it |
| 9.6 | "Ends early when ..." (`EndsWhen`, Decision 23; **done** but for the side-gated ones, R177) | 7 | Field | Invisibility ends as its bearer attacks, deals damage or casts; Sleep's target wakes when it takes damage; each in the same undo step as what ended it, and an old log replays the same |
| 9.7 | Rows used again on later turns, and marks that move (**done** but for moving on the map, R178) | 7 | Field | Spiritual Weapon's later attack is a row of the running spell, with no slot spent; Hunter's Mark moves to a new target when its target drops to 0 |
| 9.8 | Items in the picker (Decision 24; potions **done**, R179) | 7 | Field | A character with a Potion of Healing has a row that heals 2d4 + 2 and says it was drunk; a magic weapon's rider is a row after its weapon's, as Weapon Mastery's are |
| 9.9 | Spell summons (`summons()` on a spell's class) | 6 | Field/content | Per the summon-framework plan's steps: Find Familiar, Summon Beast and Conjure Animals bring a combatant with its stat block |
| 9.10 | Gates on saves and immunities, and saves at other times (**who saves done**, R183; **saves at other times done** but for the escape checks, R184) | 6 | Field | **Done**: Hold Person does nothing to a non-Humanoid; Shatter's save has Disadvantage for a Construct; Grease's save is asked as a creature enters the area (R174); Enlarge/Reduce asks an unwilling target for its save; Sleep's second save makes a failing target Unconscious; Tasha's target saves with Advantage as it takes damage. Left: Protection from Evil and Good's and Freedom of Movement's gated immunities, Sculpt Spells, Mantle of Majesty, Eldritch Strike, and the escape checks (Entangle, Ensnaring Strike) |
| 9.11 | Hit and damage riders, and one casting with several targets (**weapon cantrips done**, R185; **answers before damage done**, R186; **attacks with the weapon just used done**, R187) | 6 | Field/Engine | **Done**: Green-Flame Blade's and Booming Blade's attack takes the wielder's weapon row and its cantrip dice scale; Absorb Elements is asked before the damage it resists, and its Resistance counts against it; Horde Breaker is asked after a weapon attack, hit or miss, with that weapon's row. Left: Enlarge's +1d4 and Reduce's -1d4 count on weapon hits |
| 9.12 | What the bearer adds or chooses later, badge endings and resources | 6 | Field | Bardic Inspiration is asked after its bearer fails a D20 Test the simulator rolls, then spent; Haste's lethargy is given as Haste ends; Spare the Dying makes its target Stable |
| 9.13 | Monster abilities | 6 | Now (homebrew) / Engine (official) | The homebrew abilities in Appendix A.6 have effects or say why not (`monster-ability-converter`); DI-109, DI-110 fixed; the official ones are left to the runtime reading unless Q47 says otherwise |
| 9.14 | Positions and the map: areas that change ground or light, moves a target is made to take, the conditions' movement limits | 5 | Engine | Each row in its table is counted from the map or reminded at the moment it applies; planned in the arena and area-gaps plans, not twice |
| 9.15 | Tooling for the sweep | 5 | Tooling | `effects.py features --examples` lists every example build's features with their state; `notes` finds the repeated rules worded differently; `stats` knows the Dash and Disengage badges |
| 9.16 | The content sweep: the rest of the spells, features and homebrew abilities, by rank | 8 | Now | Waits for the user's go (Decision 9). Appendix A's rank 7-8 spells and rank 6+ features are described or say which step they wait for; `coverage` shows the new counts. **Subclass sweep started** (the user's go, 2026-11-27): see its tracker in 9.16 |
| 9.17 | Gaps from the subclass sweep that no step covers (bug and wiring rows **done**, R182) | 6 | Bug / wiring / Field | Each row in its table is built, and the features it names are described |

### 9.1 What the model can already say

Content only: every row here can be written with fields that exist.
Where a source's other gaps need a later step, the row says which.

**Built (R172, 2026-11-26), the strikes:** Sneak Attack, Divine Smite and
Paladin's Smite, Ensnaring Strike (with its turn-start damage) and Stunning
Strike are asked as a hit lands; a fired row rolls its dice twice on a
Critical Hit and takes its hit's weapon's damage type when its own is left
to choose. Sneak Attack's Finesse/Ranged gate is a `when` (the question
says it), not a field: the gates are in `combat/lasting_effects/triggers.py`, a
long file at its cap. Left:

| Rank | Source | What to write |
|---|---|---|
| - | ~~Grease, Moonbeam~~ | **Already done** (audit correction, R174): their kept areas act as a creature enters them, is moved onto by them or ends its turn in them (`AreaTiming.ENTERS`, `MOVED_ONTO`, `ENDS`, arena step 24); the note stays for a fight without the map |
| 5 | Exhaustion (rules condition) | Speed 5 feet lower per level: **not Now** after all (R174), since the level isn't tracked (its D20 penalty a level is a note for the same reason). Needs a tracked level first |
| 4 | Pushes and pulls still in text | `CombatPush` rows (DI-095) |
| 1 | "Without a spell slot" notes (Mapping Magic, Paladin's Smite, Fiendish Legacy, Magic Initiate, Fey Touched ×2) | Drop the note, the only one `notes --min 3` flags: `uses_per_long_rest` already counts it. Check Mapping Magic's and Favored Enemy's rows for the field |

### 9.2 Always-on modifiers on features, monster traits and armor

Save and attack rolls take their modifiers from rules conditions, cover
and badges only (`modifiers_on`,
[combat/lasting_effects/modifiers.py:181](../../../combat/lasting_effects/modifiers.py#L181)). A
feature has no always-on equivalent of a badge's modifiers: `Feature` has
`combat_effects`, `combat_adjustments` (then `adjust_combat_effect`) and `movement` only
([engine/features/feature.py:399-430](../../../engine/features/feature.py#L399-L430)).
Monster traits are the same: the structured `MagicResistance`,
`PackTactics`, `Regeneration`, `SunlightSensitivity`, `Rampage`,
`NimbleEscape`, `TinySwarm`, `SiegeMonster` and `Illumination` classes
exist in `engine/creatures/monster_abilities.py`, but no file in
`combat/fight`, `combat/lasting_effects`, `combat/ui` or `combat/arena`
reads them (Flyby and Pounce are read by name).

**Built (R170, 2026-11-25), the saves:** `Feature.combat_modifiers` and
`TRAIT_MODIFIERS` (`combat/lasting_effects/always_on.py`), read by `modifiers_on`;
`D20Mode`'s save gates (`against_spells`, `against_conditions`,
`concentration`, `unless_conditions`) settled by what the save is against
(`SaveAgainst`). Counted now: Magic Resistance (13 structured + 61
freeform monsters), War Caster, Brave, both Fey Ancestries, Dwarven
Resilience, Danger Sense, Gnomish Cunning, Dual Mind. The same hook
carries 9.4's auras and 9.5's Regeneration. Left:

| Rank | Trait | What isn't counted | Where it appears |
|---|---|---|---|
| 6 | Grappler (Kivi; Punch and Grab is a row since R173) | Advantage on attack rolls against a creature Grappled by you (the Grappled condition already names its grappler): an `AttacksAgainst`-like modifier, `by_caster` | Kivi |
| 6 | Improved Critical; Superior Critical (both left `None`, subclass sweep) | Critical Hit on 19-20; 18-20 with Superior Critical (an extension of it) | Champion 3, 15 |
| 6 | Abjurer: Spell Resistance (left `None`, subclass sweep) | Advantage on saving throws against spells, and Resistance to the damage of spells. `D20Mode.against_spells` reads Magic Resistance's "spells and other magical effects", so against a feature's or a monster's non-spell effect it would ask "the effect is magical" where Spell Resistance gives nothing; `Resistance` has no "from a spell" gate. **Field**: a spells-only save gate, and a `Resistance` gated on spell damage (the simulator knows a spell's row from a feature's or a monster's); both would be `combat_modifiers`, outside the sweep's methods | Abjurer 10 |
| 4 | Hunter: Escape the Horde (left `None`, subclass sweep) | Opportunity Attacks against its owner have Disadvantage: a `combat_modifiers` entry, plus a "was an Opportunity Attack" gate (9.14, as Sentinel's) | Hunter 7 |
| 4 | Hunter: Multiattack Defense (left `None`, subclass sweep) | After a creature hits its owner, that creature's other attack rolls against it this turn have Disadvantage. A `HIT_BY` row could badge the attacker, but `D20Mode` can't be limited to attack rolls against the badge's giver (the reverse of `AttacksAgainst.by_caster`) | Hunter 11 |
| 4 | Magic armor (4): Dragonscale Plate's Resistance, Stalwart's Aegis's save Advantage, Shadowplate Mail, Veteran's Chain Shirt | Text only (AC from the sheet is counted) | Items |
| 3 | Sunlight Sensitivity | Disadvantage in sunlight (a `when`, or the map's light: 9.14). Left out of R170 on purpose: as a `when` it adds a "not counted" note to every attack its monsters make; better once the map's light can settle it | 4 monsters |

### 9.3 Actions and the turn order

What a creature gets to do on its turn, and when its turn comes, isn't
modeled; the GM runs the turn (principle 8). Decision 22 keeps it so
and only fills in what's known.

**Built (R171, 2026-11-26):** `Feature.attacks_per_attack_action` on every
Extra Attack (Barbarian, Fighter, Monk, Paladin, Ranger, Armorer, Battle
Smith, Valor and Swords Bard, Bladesinger) and the Fighter's Two and Three
Extra Attacks; a weapon row's cost and Times from
`combat/fight/attack_action.py`; Action Surge's row (a self badge for the
turn) and `Feature.gives_actions`, which gives back the Action as it's
used. Left:

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 5 | Haste | One extra limited action per turn | **Field** |
| 5 | Command: Halt, Drop, Grovel | Takes no action, drops what it holds, ends its turn | **Field**: a "loses its turn / actions" modifier |
| 3 | Adventurer's Atlas (Obmar, `[]`) | Each map holder adds 1d4 to Initiative | **Engine** |
| 2 | Alert (Hanna, `[]`) | Initiative swap with an ally (the PB bonus is applied on the sheet) | **Engine** |
| 5 | Assassin: Assassinate (left `None`, subclass sweep) | In the first round, Advantage on attack rolls against a creature that hasn't taken a turn yet, and + Rogue level damage on Sneak Attack (the Initiative Advantage is on the sheet already) | **Field**: a first-round / "hasn't acted yet" gate |
| 4 | Assassin: Death Strike (left `None`, subclass sweep) | First round: a creature hit makes a Constitution save (DC 8 + Dexterity + PB) or the attack's damage is doubled | **Field**: the first-round gate above, and doubling the triggering hit's damage (`damage_reduction` only reduces; 9.11) |
| 6 | War: War Priest (left `None`, subclass sweep) | The Bonus Action attack itself: one attack with a weapon or an Unarmed Strike, Wisdom modifier (min 1) times per Short or Long Rest. The GM uses the weapon's row and ticks the use and the Bonus Action by hand | **Field**: a use that makes one attack with a weapon row its owner picks (that weapon's bonus, damage and masteries), at the use's action and cost rather than the Attack action's (`combat/fight/attack_action.py`) |
| 5 | Gloom Stalker: Dread Ambusher (left `None`, subclass sweep) | Ambusher's Leap: +10 Speed from the start of its owner's first turn of each fight until the end of that turn. Dreadful Strike (once per turn on a weapon hit, a use: 2d6 Psychic, 2d8 with Stalker's Flurry, `character.has_feature(StalkersFlurry)`) is writable **now** (`HIT`, `attacks=WEAPON`, `once_per_turn`); the Initiative bonus is on the sheet | **Engine**: an event as the owner's first turn of the fight starts. `ROLLS_INITIATIVE` can't stand in: it fires after the first turn has begun (turns_mixin.py:583), so an `until=(END, SOURCE)` badge lasts two turns when the owner is first in the order, and `(END, CURRENT)` ends with someone else's turn otherwise |
| 5 | Eldritch Knight: War Magic, Improved War Magic (left `None`, subclass sweep) | Replacing one attack of the Attack action with a Wizard cantrip of an action's casting time (two attacks with a level 1-2 Wizard spell from Fighter 18): the weapon row's Times goes down by hand and the spell's row spends the Action the Attack action already spent | **Field**: a spell cast in place of attacks of the Attack action (Times one or two lower, no Action spent), as 9.3's attack count is now; "you take the Attack action" isn't an event (Sacred Weapon's `untriggered`) |
| 4 | Ancients: Elder Champion, Swift Spells (left `None`, subclass sweep) | While it lasts, a spell with a casting time of an action can be cast as a Bonus Action | **Field**: a badge that changes its bearer's spells' casting time. Elder Champion's Regeneration (10 Hit Points as each of its turns starts) is writable now (`AtTurnStart` with a `spends_use=False` healing row); Diminish Defiance is 9.4's |
| 4 | Thief: Thief's Reflexes (left `None`, subclass sweep) | Two turns in the first round, the second at its Initiative minus 10 | **Engine**: a second place in the turn order for the first round |
| 3 | Dance: Tandem Footwork (left `None`, subclass sweep) | As Initiative is rolled, a Bardic Inspiration use spent to add its die to the Initiative of its owner and each ally within 30 feet who can see or hear it, not while Incapacitated | **Field**: an Initiative bonus (a `ROLLS_INITIATIVE` row can't add to the roll; Adventurer's Atlas' is the same), and the feature wired as an extension of Bardic Inspiration so it spends that use (DI-126, 9.17's wiring row) |

### 9.4 Auras and Pack Tactics, with distances from the battle map

These are always-on (9.2) but depend on where creatures stand. The battle
map already works out "within 5 feet" (combat-arena-plan step 16) and every
distance between tokens; off the map, or with a token not on it, the
simulator asks.

**Built (R175, 2026-11-26):** `Feature.aura` (Model's `Aura`), counted by
`combat/fight/auras.py` on a copy of the creature a save reads
(`Fight.covered`, `Fight.with_auras`); Pack Tactics in `Fight.range_check`.
Aura of Protection (10 feet, 30 from Paladin 18: Aura Expansion) and Pack
Tactics are done. Left:

| Rank | Source | What isn't counted | Where it appears |
|---|---|---|---|
| 6 | Aura of Courage | Immunity to Frightened for allies in the aura (an extension with no row): Immunity is checked as a condition lands, on the creature itself, not on the copy a roll reads, so it needs the aura read there too | Paladin 10 |
| 6 | Wild Heart: Rage of the Wilds (left `None`, subclass sweep) | Wolf: while raging, its allies have Advantage on attack rolls against its enemies within 5 feet of it. Bear (a Rage badge with `Resistance` to every type but Force, Necrotic, Psychic and Radiant) and Eagle (`take_actions(Dash, Disengage)` as part of the Rage's Bonus Action, and a Bonus Action row while raging) could be written now; the feature waits for Wolf. **Field**: an aura that lasts only while a badge (Rage) is on, and gives `AttacksAgainst` on enemies near its owner for attacks by its owner's allies (`Feature.aura` is always on and gives allies modifiers) | Wild Heart 3 |
| 6 | Ancients: Elder Champion, Diminish Defiance (left `None`, subclass sweep) | Enemies in its owner's Aura of Protection have Disadvantage on saves against its owner's spells and Channel Divinity options. **Field**: an `Aura` that gives its owner's enemies modifiers (it gives allies only), and a `D20Mode` save gate "against the aura owner's spells or Channel Divinity" (`against_spells` is anyone's spells) | Ancients 17 |
| 5 | Ancients: Aura of Warding (left `None`, subclass sweep; an extension of Aura of Protection) | Resistance to Necrotic, Psychic and Radiant damage for its owner and allies in the Aura of Protection. **Engine**: `Feature.aura` with a `Resistance`, read where damage is resisted (as Aura of Courage's Immunity: the aura is counted on the copy a roll reads, not where damage lands). `aura()` is outside a combat-effects agent's scope | Ancients 7 |
| 5 | Wild Heart: Power of the Wilds (left `None`, subclass sweep) | Lion: while raging, enemies within 5 feet of it have Disadvantage on attack rolls against anyone but it (or another Barbarian with Lion). Falcon (a Rage row whose badge also has `Movement(flies=True)`, if it wears no armor) could be written now. Ram (a `HIT` row, melee, `largest_target=LARGE`, Prone, `when` the Rage is active) can't yet: as an extension of Rage its `spends_use=False` row would still cost Rage's Bonus Action (DI-121). The feature waits for Lion and DI-121. **Field**: the Rage-gated aura above, giving enemies near its owner a `D20Mode` on attack rolls against targets other than the owner (the reverse of `AttacksAgainst.by_caster`, as Multiattack Defense needs) | Wild Heart 14 |
| 4 | Glory: Aura of Alacrity (left `None`, subclass sweep) | An ally that enters Aura of Protection for the first time on a turn or starts its turn there gets +10 feet of Speed until the end of its next turn (its owner's own +10 is on the sheet). **Field**/**Engine**: an aura whose modifier (`Speed(bonus=10)`) is given as an ally enters or starts its turn in it and then lasts to the end of its next turn, not only while it stands there; auras are read for saves only (9.4) | Glory 7 |
| 4 | Dance: Leading Evasion (left `None`, subclass sweep) | Evasion on its owner's Dexterity saves for half, shared with creatures within 5 feet of it making the same save. **Field**: the owner's part is 9.5's `Evasion` modifier, from `combat_modifiers` (not one of the sweep's methods); the share is an aura on other creatures' save outcomes within 5 feet, counted from the battle map as Aura of Protection's bonus is | Dance 14 |

### 9.5 Damage outcomes

**Built (R176, 2026-11-27):** the `Evasion` modifier (always on: the Rogue's and Monk's Evasion, a monster's Evasion trait by name), counted in a save's damage (`saves.evades`); Uncanny Dodge's `HIT_BY` row with a `damage_reduction` of `HALF_DAMAGE` (`attacks.apply_reduction`); a structured Regeneration's turn-start reminder. Left:

| Rank | Source | What isn't counted | Kind |
|---|---|---|---|
| 7 | Regeneration (1 structured + 10 freeform monsters) | Healing itself at the start of its turn. Every one is reminded of as its turn starts (the generated ones' `at_turn_start`, the structured one's since R176); doing it needs the damage types it took since its last turn tracked, since the trait famously stops for Acid or Fire | **Field** |
| 3 | Savage Attacker, Great Weapon Fighting | Reroll damage dice | **Field** |
| 5 | Evoker: Overchannel (left `None`, subclass sweep) | A level 1-5 Wizard spell's damage dice at their maximum, and its caster takes Necrotic damage that grows with each use since a Long Rest (a resource, 9.12). Supreme Healing, in this row before, is **described** (R180: `MaximizeDice(healing=True)`) | **Field**: `MaximizeDice(damage=True)` exists (Phase 10); variants are built (R181); Overchannel needs a variant that spends its own growing self-damage resource (9.12, Phase 10's table) |
| 5 | Champion: Survivor (left `None`, subclass sweep) | Heroic Rally: at the start of each of its turns while Bloodied (and not at 0), it regains 5 + Constitution modifier Hit Points, Regeneration's always-on healing; Defy Death's Advantage on Death Saving Throws (no D20 Test for a death save) | **Field**: as Regeneration above, from a feature (`combat_modifiers`) |
| 5 | Evoker: Potent Cantrip (left `None`, subclass sweep) | Half damage on a missed cantrip attack roll (half on a successful save is `half_on_success`, but writing only that half was left out on purpose) | **Field**: half damage on a miss |
| 6 | Abjurer: Arcane Ward (left `None`, subclass sweep) | A ward of 2 x Wizard level + Intelligence modifier Hit Points on its owner that takes damage first (after Resistances and Vulnerabilities), stays at 0 without absorbing, regains 2 x the slot's level whenever its owner casts an Abjuration spell with a slot, or as a Bonus Action spending a slot; created once per Long Rest as an Abjuration spell is cast with a slot | **Field**: a damage-absorbing pool on a badge, apart from Temporary Hit Points (they stack, and the ward recharges); and `CASTS_SPELL` (6.7's leftover, 9.17) with a school gate for creating and recharging it |
| 5 | Abjurer: Projected Ward (left `None`, subclass sweep) | Reaction: as a creature its owner can see within 30 feet takes damage, the Arcane Ward absorbs it (after that creature's Resistances and Vulnerabilities), the creature taking what's left | **Engine**: the before-damage `TAKES_DAMAGE` Absorb Elements needs (9.11), asked of another creature than the one damaged; and Arcane Ward's pool above |

### 9.6 "Ends early when ..."

**Built (R177, 2026-11-27):** the `EndsWhen(events)` modifier on a badge, ended by `cascade.end_when` where the fight sees each `EndEvent`: Invisibility, Sleep, Turn Undead, Armor of Agathys and Elemental Attunement. Left:

The most common gap. The `notes` tool misses it because the wording
differs every time (9.15). It's a missing field: something like
`CombatCondition.ends_on`, with events the simulator already sees (takes
damage, makes an attack roll, deals damage, casts a spell, is
Incapacitated, Speed 0, no Temporary Hit Points left). R168's
`loses_dodge` (Dodge's benefits stop while Incapacitated or at Speed 0) is
the first such ending built; Q70 suggests widening it.

| Rank | Source | Ends when | Kind |
|---|---|---|---|
| 5 | Cunning Action: Hide | It attacks or casts a Verbal spell (sound and being found: **Table**) | **Field** |
| 3 | Charm Person, Suggestion | You or your allies damage the target | **Field** (the "allies" part needs the side) |
| 3 | Patient Defense (Dodge) | Incapacitated; Speed 0 | Its own `loses_dodge` already (R168); Elemental Attunement's Incapacitated is R177's |
| 3 | Unconscious (rules condition) | Drops what it holds; stays Prone when it ends | DI-067 |
| 2 | Friends | The target takes damage, or you attack, deal damage or force a save | **Field** |
| 4 | Psi Warrior: Bulwark of Force (left `None`, subclass sweep) | Ends on every creature it shields when its giver has the Incapacitated condition | **Field**: an `EndsWhen` on the giver's events (`EndEvent`s are the bearer's). Its Half Cover is 9.17's |
| 4 | Shadow: Cloak of Shadows (left `None`, subclass sweep) | Ends when its bearer ends its turn in Bright Light (its Incapacitated ending is `EndsWhen` already) | **Engine**: the map's light (9.14) and an "ends its turn" `EndEvent`. Its Shadow Flurry is 9.12's |
| 4 | Zealot: Rage of the Gods (left `None`, subclass sweep) | The form ends when its bearer drops to 0 Hit Points | **Field**: an `EndEvent` for dropping to 0 Hit Points. Its form (`Movement(flies=True, hovers=True)`, `Resistance` to Necrotic, Psychic, Radiant) is writable; its trigger and Revivification are 9.17's |
| 3 | Thief: Supreme Sneak (left `None`, subclass sweep) | Stealth Attack (Cunning Strike, 1d6 of Sneak Attack): the attack doesn't end the Hide action's Invisible if its owner ends the turn behind Three-Quarters or Total Cover | **Field**: needs Cunning Strike described first, Hide's "ends when it attacks" (above), and a "kept if behind cover at its turn's end" exception (the cover is 9.14's) |

### 9.7 Rows used again on later turns, and marks that move

**Built (R178, 2026-11-27):** a later step of a Concentration spell (a row with `spends_use=False`) is held by its caster's concentration on the spell (`effects_given.hold_with_spell`); Hunter's Mark's and Hex's moves and Witch Bolt's later damage are such rows. Left:

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 7 | Spiritual Weapon | Moving the force 20 feet before it attacks again (the attack itself is a row since R174, a Bonus Action and no slot; typing a higher slot's extra 1d8 is DI-078's) | **Field**: a "use again on a later turn" row that remembers the casting |
| 5 | Moonbeam | A Magic action moves the Cylinder 60 feet | `CombatArea.move_ft` exists; the saves as it moves onto a creature are **Engine** (9.14) |
| 4 | Witch Bolt | Its end out of range or behind Total Cover (its later damage is a row since R178) | **Engine** (9.14) |
| 4 | Spirit Guardians | Its turn-end damage row can't upcast without spending a slot ("type it in") | DI-078 |

### 9.8 Items in the picker

No item class in `content/items` has `combat_effects`, and nothing
in `combat/fight`, `combat/ui` or `combat/PlayerCombatant.py`
reads a character's items other than its weapons. Magic armor's
always-on parts are 9.2's.

**Built (R179, 2026-11-27):** an item is a Feature, so its
`combat_effects()` says what using it does; a character's items that say
something (`_item_objects`) are picker rows, listed among the Features
until the picker's split (the refactor plan's 9a) gives them a heading of
their own. Potions done: Healing (all four), Invisibility, Speed (both),
Swiftness, Enlarge, Resistance (a row per type), Guarding, Resolve. Left:

| Rank | Items | What's missing | Kind |
|---|---|---|---|
| 3 | Cleansing, Refreshing, Feather Fall, Disguise, Teleportation potions | Ending a condition of the drinker's choice, a Short Rest, falling, looks and teleporting: the GM's | **Table** (no row) |
| 5 | 17 magic weapons with riders only in their text: Vampiric Edge's healing, Sulvesburg's Folly's Prone save, Bloodlust Blade's Advantage, Rampaging Blade's and Moradin's Wrath's stacks, A Hushed Bell, Lightning, Thunder, The Storm, ... | The weapon row deals its fixed `extra_damage` (Flame Tongue's 2d6 Fire is counted); everything else is the tooltip | **Field**: a weapon's own rider rows, as Weapon Mastery has |
| 4 | Wondrous items (19): Cloak of Protection, Bracers of Archery, Gauntlets of Strength, Button of Noble Sacrifice, ... | Sheet bonuses are counted; any activated effect is text | **Field** |
| 3 | Scrolls (2), Poisons (1) | No row | **Field** |

### 9.9 Spell summons

No spell class overrides `summons()` yet (a summoning spell's class calls a
factory in
[content/spells/spell_summons.py](../../../content/spells/spell_summons.py);
it was the `SPELL_SUMMONS` table until 2026-12-02), so no summon spell
(Find Familiar, Summon Beast, Conjure Animals, Animate Dead, Spiritual
Weapon's force, ...) brings a combatant with its stat block. Rank 6. The
factories and their steps are
[summon-framework-plan.md](../summon-framework-plan.md)'s (S4.x); this step
only tracks it. Class companions (Steel Defender, Drake Companion,
Reanimated Companion) are built elsewhere (`combat/fight/summons.py`).
DI-108 covers the catalog's 2024 summon stat blocks having no combat
effects.

### 9.10 Gates on saves and immunities, and saves at other times

**Who saves, and how.** **Done** (R183, 2026-11-29): `CombatEffect.gates`
(`combat_effects/gates.py`) says who an effect works on
(`creature_types`: the dialog passes over any other type and logs why) and
how a target's save goes (`SaveGate`: Advantage, Disadvantage, an
automatic success or failure, or no save for a willing target, by creature
type, size, an immunity, a held condition, the side of the fight, or a
`when` for the GM). Described with them: Hold Person, Charm Person and
Friends (Humanoids only; Charm Person's Advantage and Friends' success
against one its user is fighting), Turn Undead (Undead only), Shatter (a
Construct's Disadvantage), Ensnaring Strike (Advantage for Large or
larger), Sleep (a success for one immune to Exhaustion; noted for one that
doesn't sleep) and Enlarge/Reduce (both rows a Constitution save that a
target on its caster's side doesn't make). Ebon Blade's Paladin is Undead
(`creature_type` on Death Coil). Left:

| Rank | Source | Left to the GM |
|---|---|---|
| 4 | Protection from Evil and Good | Its condition immunity and the save Advantage apply only against six creature types: a gate on the badge's modifiers by the *attacker's* or the condition's giver's type (`ConditionImmunity` has no gate; `SaveGate` gates the effect's own save) |
| 3 | Freedom of Movement | Magic can't reduce its Speed or give it Paralyzed or Restrained: `ConditionImmunity` with a "from magic" gate |
| 5 | Evoker: Sculpt Spells (left `None`, subclass sweep) | 1 + the spell's level chosen creatures succeed on an Evocation spell's save automatically and take no damage instead of half (a per-target choice in the dialog) |
| 5 | Glamour: Mantle of Majesty (left `None`, subclass sweep) | Bonus Action: Command without a slot and a 1-minute Concentration mantle; Command again as a Bonus Action without a slot each turn; a creature Charmed by you automatically fails its save against those Commands; restored by a level 3+ slot. **Field**: `SaveGate(FAILS, conditions=(CHARMED,))` exists (R183), but not "from you" (a giver test on `conditions`), and the gate would go on Command's rows as cast by the mantle; also the later Commands held by the feature's own Concentration (9.7's `hold_with_spell` holds only a spell's later steps) and the slot restore (9.12) |
| 5 | Eldritch Knight: Eldritch Strike (left `None`, subclass sweep) | A creature hit with a weapon attack has Disadvantage on the next saving throw it makes against a spell its owner casts before the end of the owner's next turn. **Field**: `D20Mode.once` is for attack rolls only, and `against_spells` has no "cast by the badge's giver" gate (`by_caster`, as `AttacksAgainst` has); the `HIT` row itself (`attacks=AttackKind.WEAPON`, `until=(TurnEdge.END, TurnOf.SOURCE)`) exists |

**Saves at other times.** **Done** but for the escape checks (R184,
2026-11-29): `repeat_save` takes a `RepeatSave` beside `True`, which the
target's record keeps (`on_damage`, `on_fail`) and
`combat/fight/repeat_saves.py` rolls (`tests/combat/fight/test_saves_at_other_times.py`):

| Rank | Source | Left to the GM |
|---|---|---|
| - | ~~Grease, Moonbeam~~ | **Already done** on the map (R174: `AreaTiming` ENTERS, ENDS) |
| - | ~~Sleep~~ | **Done** (R184): `RepeatSave(on_fail=(UNCONSCIOUS,))`; its second save is rolled as its next turn ends, before its Incapacitated runs out, and a failure gives Unconscious, which the Sleep badge stands for (waking on damage, or Concentration ending, takes it off). A player's is a reminder; the GM gives Unconscious by hand (Q72) |
| - | ~~Tasha's Hideous Laughter~~ | **Done** (R184): `RepeatSave(on_damage=ADVANTAGE)`; a monster rolls the save with Advantage as it takes damage, a player's is a GM-only log line (Q72). "Can't end Prone on itself" stays a note |
| 5 | Entangle, Ensnaring Strike | An action to make a Strength (Athletics) check against your DC to end it: **Field**, a row the bearer of a badge gets (its check against the giver's DC, ending the badge), which nothing gives yet |

### 9.11 Hit and damage riders, and one casting with several targets

**Attacks with the weapon used in the casting.** **Done** (R185,
2026-11-29): `CombatEffect.weapon` (`WeaponAttack`) makes a spell's
attack row once per weapon of its caster's that fits, with the
weapon's attack bonus and damage and the spell's extra dice from
`cantrip`; its hit is a weapon attack with that weapon, so Sneak
Attack, Divine Favor and the weapon's mastery follow it
(`combat/fight/weapon_rows.py`, `tests/combat/fight/picker/test_weapon_cantrips.py`).
Described with it: True Strike (the spellcasting modifier, Radiant
or the weapon's type), Green-Flame Blade and Booming Blade (melee
weapons).

**Answers before the damage.** **Done** (R186, 2026-11-30):
`TriggerEvent.WOULD_TAKE_DAMAGE` is asked of a creature as any damage is
about to be dealt it (an attack's, a failed save's, typed in), before
Resistance counts, with a `damage_types` gate
(`combat/lasting_effects/damage_firings.py`, `tests/combat/lasting_effects/test_before_damage_triggers.py`):
Absorb Elements' row for the triggering type gives its Resistance badge,
which halves that damage; Stone's Endurance (moved from `HIT_BY`) takes its
1d12 + Constitution off any damage, not only a hit's; Superior Hunter's
Defense described (a row per type, until the end of the current turn).

**An attack with one of its owner's weapons.** **Done** (R187,
2026-11-30): a feature's `weapon` makes a row per weapon too, as a
spell's; `WeaponAttack(just_used=True)` makes each weapon's row come only
after a picked attack with that same weapon (its trigger's `after` is the
weapon), never after its own, and `unarmed=True` lets the Unarmed Strike
be one. `TriggerEvent.HIT_OR_MISS` fires after the owner's attack roll
either way. A triggered weapon row is asked as itself ("Retaliation
(Handaxe)") and counted once a turn as its feature
(`TriggerRow.counted_as`); a row aimed at another creature is asked
though the first target dropped (Cleave too). Described: Horde Breaker
(`HIT_OR_MISS`, weapon attacks, once per turn, on another creature) and
Retaliation (`TAKES_DAMAGE` within 5 feet, a Reaction, a melee weapon or
the Unarmed Strike) (`tests/combat/fight/test_weapon_just_used.py`). Left:

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 6 | ~~Green-Flame Blade, Booming Blade, True Strike~~ (**done**, R185); Psi Warrior: Telekinetic Master (left `None`, subclass sweep) | Telekinetic Master's weapon attack | **Field**: `WeaponAttack` exists (R185). Telekinetic Master: each turn it concentrates on Telekinesis (cast free once per Long Rest: `spell="Telekinesis"`, `uses_per_long_rest=1`, writable), one weapon attack as a Bonus Action held by the concentration (9.7); Telekinesis itself has no combat effects (A.1) |
| 5 | ~~Absorb Elements~~ (**done**, R186); Psi Warrior: Psionic Power, Protective Field (left `None`, subclass sweep) | Protective Field: "when you or another creature you can see within 30 feet of you takes damage", reduce it by the Psionic Energy Die + Intelligence | **Field**: `WOULD_TAKE_DAMAGE` and `damage_reduction` exist (R186), but they fire only on the creature damaged; an ally's row answering damage to another creature (`within_ft` of the one damaged) doesn't. Waits with Psionic Power |
| 4 | Eldritch Blast, Scorching Ray, Magic Missile | Splitting beams, rays or darts: lower Times and apply again | **Field**: per-instance targets |
| 4 | Elemental Attunement | Unarmed Strikes get 10 feet more reach | **Field**: no reach modifier |
| 4 | Enlarge/Reduce | +1d4 / -1d4 damage on weapon hits | **Field**: `ExtraDamageOnHit` needs a fixed type and can't subtract |
| 4 | Chill Touch | Can't regain Hit Points until the end of your next turn (its badge has no modifier) | **Field**: a "no healing" modifier |
| 3 | Absorb Elements | The first melee hit next turn deals 1d6 more (upcast) and ends it | **Field**: `ExtraDamageOnHit` has no `once` and takes only ANY/WEAPON |
| 3 | Sacred Weapon, Elemental Attunement, True Strike | A hit can deal another damage type instead of its own (3 sources: principle 7's threshold) | **Field** |
| 3 | Chromatic Orb | Leaps to another target when two d8s match, up to the slot level | **Engine**: the dice are rolled, the match isn't read |
| 3 | Shield | No damage from Magic Missile | **Field** (immunity to a named spell) |
| 2 | Resistance (cantrip) | Reduces damage of a chosen type by 1d4, once per turn | **Field**: `damage_reduction` exists only on a `HIT_BY` row, not a badge |
| 5 | ~~Hunter: Horde Breaker~~ (**done**, R187) | The new creature's distance from the first target is the GM's (9.14) | |
| 5 | ~~Berserker: Retaliation~~ (**done**, R187); Vengeance: Soul of Vengeance (left `None`, subclass sweep) | Soul of Vengeance: a Reaction melee attack against the Vow of Enmity's target right after it hits or misses with an attack roll (no event for "a creature under your badge attacks") | **Field**: the row is writable now (`WeaponAttack(melee=True, unarmed=True)`, a Reaction); the event is an answer to another creature's attack roll after it, gated by the badge its owner gave it (`ATTACKS` fires before the roll, and on anyone's) |
| 3 | Assassin: Envenom Weapons (left `None`, subclass sweep) | +2d6 Poison on a failed save against Cunning Strike's Poison option, ignoring Resistance to Poison | **Field**: "ignores Resistance" damage; needs Cunning Strike described first, and its 2d6 also lands on the repeat saves (9.10) |
| 5 | Dance: Dazzling Footwork (left `None`, subclass sweep) | Bardic Damage: an Unarmed Strike with Dexterity, dealing the Bardic Inspiration die + Dexterity Bludgeoning; Agile Strikes: one Unarmed Strike as part of the action, Bonus Action or Reaction that expends a Bardic Inspiration use; only while unarmored and without a Shield (Unarmored Defense is on the sheet) | **Field**: a feature that changes its owner's weapon row (adjustments don't reach weapon rows, Phase 10; the sheet's Unarmed Strike doesn't say it either, DI-125), and a `USES` trigger after another source's row (Bardic Inspiration's; `after=` names only the same source's) |
| 5 | Psi Warrior: Telekinetic Adept, Telekinetic Thrust (left `None`, subclass sweep; an extension of Psionic Power) | After Psionic Strike deals damage: a Strength save (DC 8 + Intelligence + PB) or Prone, or moved up to 10 feet | **Field**: an extension's row `after=` a row of its parent (`after` names rows of the same source only; 9.17), and Psionic Power described first. Psi-Powered Leap is 9.12's and 9.14's. Psionic Strike is writable now (HIT, `attacks=WEAPON`, `once_per_turn`, `needs_damage`, `within_ft=30`, `with_bonus(die, INT)` Force, `when` "it's your turn") but waits with its feature |
| 4 | Gloom Stalker: Stalker's Flurry (left `None`, subclass sweep) | With Dreadful Strike, one of: Sudden Strike (another attack with the same weapon against a different creature within 5 feet of the original target) or Mass Fear (the target and each creature within 10 feet of it: Wisdom save or Frightened until the start of your next turn). Its 2d8 belongs in Dread Ambusher's own row (9.3) | **Field**: Sudden Strike is writable as Horde Breaker is (`WeaponAttack(just_used=True)`, R187) but for its `after` Dreadful Strike's row, another feature's; Mass Fear needs an extension's row to come `after` its parent's row (`trigger_problems` refuses an `after` naming a row of another feature; 9.17) |
| 4 | Glamour: Unbreakable Majesty (left `None`, subclass sweep) | For 1 minute (ends if Incapacitated: `EndsWhen` exists), the first attack roll that hits you each turn: the attacker makes a Charisma save or the attack misses instead | **Engine**: a badge's answer before the hit's damage (`WhenHit` fires after it), with a save whose failure turns the hit into a miss; "the first time on a turn" per attacker-turn |
| 4 | Archfey: Beguiling Defenses (left `None`, subclass sweep) | Reaction after a seen attacker hits you: halve the damage (`HALF_DAMAGE` exists), then the attacker makes a Wisdom save or takes Psychic damage equal to the damage you take; once per Long Rest or a Pact Magic slot restores it. Charmed immunity is on the sheet | **Field**: damage equal to the damage the triggering hit dealt; the slot restore is 9.12's |

### 9.12 What the bearer adds or chooses later, badge endings and resources

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 6 | Bardic Inspiration | Added after a failed D20 Test, then spent | **Field**: a trigger on the bearer's badge |
| 5 | Haste: lethargy | Picked by hand as Haste ends | **Field**: an "as the badge ends" trigger (Fly's fall at the end is the same event) |
| 5 | Spare the Dying | The target becomes Stable; the row applies nothing, though `combat/fight/health.py` tracks Stable | **Field**: a "stabilizes" outcome |
| 5 | Lay on Hands | The Hit Point pool (typed each time; "20 after a Long Rest") | **Field**: a pool resource |
| 4 | Combat Inspiration (Valor Bard) | The bearer spends the die as it hits or is hit | **Field**: the same badge trigger as Bardic Inspiration (its `untriggered` says so) |
| 3 | Toll the Dead; Hunter: Colossus Slayer | Toll the Dead: pick the d8 or d12 row by whether the target is missing HP. Colossus Slayer (described, subclass sweep) is asked on every weapon hit "if it was missing any of its Hit Points before this hit", where the gate would apply it by itself | **Field**: a row gate on the target's HP (before the hit), which the simulator knows |
| 6 | Lore: Cutting Words (left `None`, subclass sweep) | Reaction: subtract a Bardic Inspiration die from a creature's damage roll, or from its ability check or attack roll, and re-settle it | **Field**: a Reaction trigger on another creature's roll, after it's rolled (Bardic Inspiration's family); no event for a damage roll or for a check |
| 6 | Stars: Starry Form, with Twinkling Constellations and Full of Stars (left `None`, subclass sweep) | Archer, Chalice and Dragon; a Wild Shape use spent. DI-119: meanwhile its text-read row gives its druid Incapacitated | **Field**: Starry Form is an extension of Wild Shape since R182 (DI-037's wiring, DI-119 gone with it), so its rows will spend the use; Chalice needs `CASTS_SPELL`, Dragon a "d20 of 9 or lower counts as 10" modifier (no step); its light is 9.14 (DI-099). The two extensions only change Starry Form's badge |
| 5 | Life: Preserve Life (left `None`, subclass sweep) | 5 × Cleric level Hit Points split among creatures within 30 feet, none above half its Hit Point maximum | **Field**: a pool split among targets (Lay on Hands' pool, above) and a "heals up to half the maximum" cap |
| 5 | Stars: Cosmic Omen (left `None`, subclass sweep) | Reaction: +1d6 or -1d6 on one creature's D20 Test | **Field**: `D20Bonus` with `once`, and a trigger before a save or check (`ATTACKS` covers attack rolls only) |
| 4 | Lore: Peerless Skill (left `None`, subclass sweep) | Add a Bardic Inspiration die to its owner's failed ability check or missed attack; not spent if it still fails | **Field**: Bardic Inspiration's trigger, with a spend that depends on the result |
| 4 | Life: Blessed Healer (left `None`, subclass sweep) | After casting a level 1+ healing spell on another creature, its caster regains 2 + the slot's level | **Field**: `CASTS_SPELL` (6.7's leftover); the slot-scaled amount is Disciple of Life's `AddHealing` (R180) |
| 3 | Resourceful (Clover, `[]`); Champion: Heroic Warrior (left `None`, subclass sweep) | Heroic Inspiration after a Long Rest; Heroic Warrior gives it as each of its owner's turns starts, if it has none. Heroic Inspiration isn't tracked at all | **Field** |
| 3 | Jolt to Life | The revived creature's 3 Hit Points, healed by hand (one amount box per row) | **Field** |
| 2 | Guidance; Glory: Peerless Athlete; Trickery: Blessing of the Trickster (left `None`, subclass sweep) | 1d4 on ability checks with one chosen skill | **Field**: `D20Bonus` filters by ability, not skill |
| 2 | Martial Arts | Only unarmed or with Monk weapons, no armor or Shield | **Field**/sheet: an equipment gate |
| 2 | Wild Companion | Spend a spell slot or a Wild Shape use by hand | **Field** |
| 6 | Glory: Inspiring Smite (left `None`, subclass sweep) | Right after casting Divine Smite, a Channel Divinity use: 2d8 + Paladin level Temporary Hit Points divided among creatures of its choice within 30 feet (itself too) | **Field**: a pool split among targets (Preserve Life's, Lay on Hands'), and a trigger after a casting of another source's spell (`USES` is the same source's rows only; `CASTS_SPELL` isn't built: 9.17) |
| 5 | War: Guided Strike (left `None`, subclass sweep) | +10 to an attack roll that missed (its owner's, or, with a Reaction, a creature's within 30 feet), spending Channel Divinity; whether it now hits | **Field**/**Engine**: a `MISS` row that adds a bonus to the missed roll and rechecks the hit (as Shield's `HIT_BY` rechecks against the new AC), and an event for another creature's miss (`MISS` fires only for the attacker), with `within_ft=30` and the Reaction only then |
| 5 | Shadow: Cloak of Shadows, Shadow Flurry (left `None`, subclass sweep; an extension of Monk's Focus) | While it lasts, Flurry of Blows costs no Focus Points | **Field**: a badge that makes another row of its bearer's cost nothing. The rest (Invisible, `Movement(through_creatures=True)`, `EndsWhen` Incapacitated, `uses_spent=3`) is writable; its Bright Light ending is 9.6's |
| 4 | Glamour: Mantle of Inspiration (left `None`, subclass sweep) | Bonus Action, a Bardic Inspiration use: up to Charisma modifier (min 1) others within 60 feet each gain twice the Bardic Inspiration roll as Temporary Hit Points, then may use a Reaction to move up to their Speed without Opportunity Attacks | **Field**: Hit Points "twice one roll" (`CombatHitPoints` has no multiplier; "2d6" is two rolls); and it's an extension of Bardic Inspiration since R182 (DI-123), so its row will spend that use |
| 4 | Sea: Oceanic Gift (left `None`, subclass sweep) | Wrath of the Sea's Emanation around one willing creature within 60 feet instead of its owner, that creature making the spray (a Bonus Action on its turns, the druid's spell save DC and Wisdom modifier, pushed away from it); or around both for two Wild Shape uses (`uses_spent=2`) | **Field**: a row a badge's bearer uses with its giver's DC and modifier (pushing away from the bearer); and Wrath of the Sea wired first (above) |
| 4 | Psi Warrior: Psionic Power, Telekinetic Movement; Telekinetic Adept, Psi-Powered Leap (left `None`, subclass sweep) | Once per Short or Long Rest free, then a Psionic Energy Die for each use after | **Field**: a row's own free use regained on a Short or Long Rest (`uses_per_long_rest` counts Long Rests only). Telekinetic Movement's move is the table's (principle 6); the Leap's Fly Speed is 9.14's |
| 4 | Zealot: Rage of the Gods, Revivification (left `None`, subclass sweep; an extension of Rage with uses of its own) | Spends a use of Rage, not one of Rage of the Gods' | **Field**: a row of an extension with uses of its own that spends its parent's (`spends_use` / `uses_spent` count the row's own feature). Its event is 9.17's |
| 4 | Celestial: Searing Vengeance (left `None`, subclass sweep) | As its owner or an ally within 60 feet is about to make a Death Saving Throw: it regains half its Hit Point maximum and can end Prone; each creature of the owner's choice within 30 feet of it takes 2d8 + Charisma modifier Radiant and is Blinded until the end of the turn | **Field**: a "before a Death Saving Throw" event, healing of half the target's Hit Point maximum (`CombatHitPoints` takes dice or a number), and a burst around the revived creature, not its owner (`TriggerAim.ALSO_OTHERS` would include the revived one) |
| 3 | Trickery: Improved Duplicity, Healing Illusion (left `None`, subclass sweep) | When the Invoke Duplicity illusion ends, its owner or a creature of its choice within 5 feet of the illusion regains Hit Points equal to its Cleric level | **Field**: an "as the badge ends" trigger (Haste's lethargy, above); the distance from the illusion is 9.14's |
| 3 | Mercy: Hand of Ultimate Mercy (left `None`, subclass sweep) | A Magic action, 5 Focus Points and its once-per-Long-Rest use: a creature dead less than 24 hours returns to life with 4d10 + Wisdom Hit Points, free of Blinded, Deafened, Paralyzed, Poisoned and Stunned | **Field**: a "revives with N Hit Points" outcome (`combat/fight/health.py`'s `revive` gives 1; Jolt to Life's 3 is healed by hand), and a row spending both its own use and its parent's Focus Points (an extension with uses of its own counts only those; wired to Monk's Focus in R182) |
| 3 | Land: Natural Recovery (left `None`, subclass sweep) | Its one free casting a Long Rest of a level 1+ Circle spell (the Short Rest slot recovery isn't a fight's) | **Field**: one free casting shared among several spells (`uses_per_long_rest` counts each row under its own name, so a row per spell would give one each), with the spells following the land chosen at each Long Rest (`CircleOfTheLandSpells.land_type`) |
| 3 | Restoring a use by spending another resource: Zealot's Zealous Presence (described), Berserker's Intimidating Presence, Vengeance's Avenging Angel, Draconic's Dragon Wings (described); and the left-`None` Bulwark of Force, Telekinetic Master, Elder Champion, Beguiling Magic (a Bardic Inspiration use), Beguiling Defenses (a Pact Magic slot), Mantle of Majesty and Living Legend (a spell slot) | "With no use left, you can expend a use of Rage (a Psionic Energy Die, a level 5 spell slot, 3 Sorcery Points) (no action required) to restore it" as a note, now on 4 described rows: principle 5's repeated note | **Field**: a restore that spends another feature's use or a slot (a `regains` row costing another pool) |

### 9.13 Monster abilities

Monster abilities use the same `CombatEffect` model. A plain
`MonsterAbility(name, description)` with no `combat_effects` is read from
its text at runtime: attacks, and riders in a sentence of their own (6.4).
Some are traits with nothing to apply.

| Rank | File | Abilities | Structured subclass | Plain, with effects | Freeform |
|---|---|---|---|---|---|
| 5 | `monsters.py` (generated, official) | 2,194 | 291 | 775 | 1,128 |
| 6 | `monsters_homebrew.py` | 204 | 65 | 37 | 102 |

Official monsters can't be hand-edited (`generate_monsters.py` overwrites
them); their freeform abilities need the generator or the runtime reading
(Q47). The homebrew ones are used in the campaigns and can be converted
(the `monster-ability-converter` agent); they're listed in Appendix A.6.
DI-109 and DI-110 cover the homebrew save prose and save-rolling traits;
DI-061 is Mira's 6 abilities.

Structured traits nothing reads yet, beside 9.2's and 9.5's (rank 3,
1-4 monsters each): Nimble Escape (Bonus Action Disengage or Hide:
R169's `take_actions` could say it **now**), Rampage (a move and bite
after a kill), Tiny Swarm (swarm rules), Siege Monster (double damage to
objects), Illumination (light: 9.14).

### 9.14 Positions and the map

What needs the battle map to see a position, a move or the light. The map
work belongs to [combat-arena-plan.md](../../done/combat-arena-plan.md); areas that
change the ground are [combat-area-gaps-plan.md](../../backlog/combat-area-gaps-plan.md)'s
step 2 (DI-105). This table keeps them in view from the effects' side.

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 5 | Entangle, Grease, Spike Growth, Ice Storm | The area is Difficult Terrain (Ice Storm only to the end of your next turn) | **Field**: `CombatArea.difficult` exists for Walls only (area-gaps plan step 2) |
| 5 | Spike Growth | 2d4 Piercing per 5 feet moved in the area | **Engine** (map movement) |
| - | ~~Moonbeam~~ | ~~The save as it moves onto a creature~~ **already done** (R174: `AreaTiming.MOVED_ONTO`) | |
| 4 | Spirit Guardians | Other creatures' Speed is halved in the Emanation | **Engine** |
| 4 | Booming Blade | Ends, dealing its Thunder, when the target willingly moves 5 feet | **Engine**: no "moves" event, though the battle map sees moves |
| 4 | Sentinel: Halt | After you hit with an Opportunity Attack | **Engine**: no "was an Opportunity Attack" gate, though `combat/arena/arena.py` knows who can make one |
| 4 | Dissonant Whispers | Uses its Reaction to move as far away as it can | **Engine** |
| 4 | Command: Approach, Flee; Turn Undead | Moves toward / away on its next turn | **Engine** (or **Table**) |
| 4 | Frightened (rules condition) | Can't willingly move closer to the source | **Engine** (the map could refuse the move) |
| 4 | Charmed (rules condition) | Can't attack or target the charmer with harmful effects | **Engine** (the dialog could warn) |
| 4 | Invisible (rules condition) | Concealed: unaffected by effects that need a seen target | DI-101 |
| 4 | Witch Bolt | Ends out of range or behind Total Cover | **Engine** |
| 3 | Silence | Take Deafened and the badge off as a creature leaves; no Verbal spells inside | **Engine** |
| 3 | Faerie Fire, Starry Wisp, Fire Shield, Sacred Weapon | The target sheds Dim or Bright Light | **Field**/DI-099 |
| 3 | Steady Aim | Only if you haven't moved this turn | **Engine**: the map tracks this turn's movement (`combat/arena/arena.py`) |
| 3 | Stonecunning (Obmar, `[]`) | Bonus Action: Tremorsense 60 feet for 10 minutes, PB uses | **Field**: `Vision` has no tremorsense |
| 3 | Grappled (rules condition) | The grappler drags it at extra cost | **Engine** |
| 2 | Prone (rules condition) | Crawl only, or half its Speed to stand | Check the map (`Movement.stands_up_ft` exists) |
| 2 | Freedom of Movement | 5 feet of movement to escape a grapple | **Field** |
| 2 | Radiance of the Dawn | Dispels magical Darkness in the Emanation | DI-099 |
| 2 | Fly and Swim Speeds from other sources than Fly | Text only, so the map can't move by them | DI-098 |
| 4 | Vengeance: Relentless Avenger (left `None`, subclass sweep) | After hitting with an Opportunity Attack: the target's Speed is 0 to the end of the turn, and its owner moves up to half its Speed as part of the same Reaction | **Engine**: Sentinel: Halt's "was an Opportunity Attack" gate, and a row that costs no Reaction of its own |
| 3 | Champion: Remarkable Athlete (left `None`, subclass sweep) | After a Critical Hit, move up to half its Speed without provoking Opportunity Attacks (the Advantage on Initiative and Athletics is on the sheet) | **Engine**: a move the map gives |
| 4 | Hunter: Superior Hunter's Prey (left `None`, subclass sweep) | Once per turn, Hunter's Mark's extra damage also to another creature within 30 feet of the first, as its owner deals damage | **Engine**: a distance from the marked creature (`within_ft` measures from the owner), a "has your Hunter's Mark" gate, and "deals damage" wider than a hit |
| 5 | Shadow: Shadow Arts, Darkness (left `None`, subclass sweep; an extension of Monk's Focus) | Darkness for 1 Focus Point, no components; its caster sees within its area; at the start of each of its turns it can move the area to a space within 60 feet of itself | **Field**: a `Vision` that sees through its own area's darkness, and an area moved as its owner's turn starts (`CombatArea.move_ft` moves for an action). Darkness itself has no combat effects (A.1, rank 8). Darkvision is the sheet's, Minor Illusion `[]` |
| 5 | Trickery: Invoke Duplicity, with Trickster's Transposition (left `None`, subclass sweep) | A Channel Divinity use: an illusion of its owner in a space within 30 feet for 1 minute (ends early if Incapacitated, `EndsWhen` can say it). Advantage on attack rolls against a creature that can see the illusion while the owner and the illusion are both within 5 feet of it; spells cast as if from the illusion's space; a Bonus Action moves it 30 feet. Trickster's Transposition (level 6): teleporting to swap places with it as it's made or moved | **Engine**: the illusion as a point on the battle map, and distances from it (`within_ft` measures from the owner); the swap a token move. Trickster's Transposition is a rider with no row of its own (its Trigger fact will want an `untriggered` reason or a `USES` row once the illusion has one) |
| 4 | Shadow: Shadow Step (left `None`, subclass sweep) | After teleporting (Dim Light or Darkness to Dim Light or Darkness: the map's light), Advantage on the next melee attack before the end of the turn | **Field**: a `D20Mode` limited to melee attack rolls (it has no attack kind), so that `once` isn't used up by a ranged roll |
| 4 | Gloom Stalker: Umbral Sight (left `None`, subclass sweep) | While entirely in Darkness, Invisible to any creature that relies on Darkvision to see it there (the Darkvision itself is on the sheet) | **Engine**: the map's light and senses (combat/arena/senses.py) would have to settle "seen only by Darkvision, in Darkness" |
| 4 | Land: Nature's Sanctuary (left `None`, subclass sweep) | Half Cover for you and your allies in the 15-foot Cube, and your Nature's Ward Resistance for your allies in it; moved 60 feet as a Bonus Action | **Field**/**Engine**: an area that gives the creatures in it modifiers while they're there (`CombatArea.cover` is a Wall's only); the move is `move_ft=60, move_action=BONUS_ACTION` already. Also costs a Wild Shape use: DI-037 (not wired as an extension, 9.17's wiring row) |
| 4 | Trickery: Improved Duplicity, Shared Distraction (left `None`, subclass sweep) | Its owner and its allies have Advantage on attack rolls against a creature within 5 feet of the illusion | **Engine**: as Invoke Duplicity above, an aura from the illusion's point (9.4's `Aura` measures from a creature) |
| 3 | Dance: Inspiring Movement (left `None`, subclass sweep) | Reaction as an enemy it can see ends its turn within 5 feet: a Bardic Inspiration use spent to move up to half its Speed, then one ally within 30 feet may use its Reaction to move up to half its Speed, none of it provoking Opportunity Attacks | **Engine**: an "an enemy ends its turn" event, the moves on the map, and the feature wired as an extension of Bardic Inspiration so it spends that use (DI-126, 9.17's wiring row) |
| 3 | Psi Warrior: Telekinetic Adept, Psi-Powered Leap (left `None`, subclass sweep) | A Fly Speed of twice its Speed until the end of the turn | **Field**: `Movement`'s Fly Speed is a number of feet or equal to its Speed, not a multiple of it |

### 9.15 Tooling for the sweep

- (rank 5) `features`, `triggers`, `coverage` and `notes` only look at
  party members. Nothing lists the features no party has, so there is no
  `todo` for features class by class (Phase 4.3). The audit walked every
  `builds/examples` build through the same `walk_features` /
  `feature_state` / `trigger_state` the tool uses. Suggestion: a
  `features --examples` mode.
- (rank 4) `notes` groups by the first words, so it misses repeated rules
  worded differently: "ends early" (9.6, 12+ sources), "can deal X damage
  instead" (9.11, 3), "sheds light" (9.14, 4), creature-type gates (9.10,
  7).
- (rank 3) `stats` marks Cunning Action's and Step of the Wind's Dash notes
  **NOTE ONLY**, but the battle map already counts Dash and Disengage
  (`combat/arena/arena.py`, `movement_ft` and the Disengage badge). The
  tool doesn't know those badges by name, so these are false alarms.
- `compare` (described spells against the text reading) shows only
  differences made on purpose, except Enlarge/Reduce's missing save
  (9.10).

### 9.16 The content sweep

Phase 4.3's "spells level by level and features class by class", ranked.
It waits for the user's go (Decision 9). Order:

1. **Quick wins: about 70 of the 424 features read from text only need
   `[]`** (or `passive=True`), rank 2. They grant spells, proficiencies,
   languages or senses, and still get a row read from their text: every
   "<Subclass> Spells" / "Domain Spells" / "Expanded Spell List" / "Circle
   Spells", Bonus Proficiencies, Spellcasting (Sorcerer, Eldritch Knight,
   Mystic Arts), the Barbarian's Weapon Mastery and Unarmored Defense, the
   Orc's Darkvision, the Savants, Magical Secrets, Ritual Adept, Signature
   Spells, Spell Mastery, Trance, Sentry's Rest, Tools of the Trade,
   Universal and Telepathic Speech, Replacing Cantrips/Invocations, and the
   like. Cheap, and each stops a guessed row.
2. **The rank 7-8 spells (69, Appendix A.1) and rank 6+ features (30,
   Appendix A.2).** Several wait for a step: the smites for 9.1's hit
   trigger, Hex for 9.7's mark that moves, the summons (Conjure Animals,
   Find Familiar) for 9.9. Many of the high features are other steps'
   gaps: Extra Attack, Two Extra Attacks and Action Surge are 9.3; Uncanny
   Dodge and Evasion 9.5; Danger Sense 9.2; Aura of Protection and Aura of
   Courage 9.4. A source that needs a missing field goes in that step's
   table instead of a note.
3. **Then by rank**: the rest of Appendix A.1, A.3-A.5, and the homebrew
   abilities in A.6 (9.13).

**Subclass sweep (the user's go, 2026-11-27): 2024 subclasses, every
feature addressed.** Each feature of a swept subclass gets rows, `[]`,
a `combat_adjustments` adjustment (Phase 10; an `adjust_combat_effect` hook before R180), stays `None` because it's passive, or, when
the model or engine can't yet say all of it, is left `None` on purpose and
gets a row "(left `None`, subclass sweep)" in the table of the step that
would close it (9.17 for a gap no step covers). No partial rows that paper
over a missing field with a note. When a step lands, its sweep rows are
the features to describe next. No party has these subclasses, so
`features --campaign` doesn't list them (9.15): each file's classes are
read directly.

| Subclass | Described (rows, `[]`, hook) | Passive `None` | Left `None`: waits for |
|---|---|---|---|
| Barbarian: Berserker | Intimidating Presence (Wisdom save or Frightened, repeat save, 30-foot Emanation); Mindless Rage `[]` + a hook adding Charmed/Frightened immunity to Rage's badge and ending them; Frenzy (R182: HIT, once per turn, Rage Damage d6s of the weapon's type, free); Retaliation (R187: `TAKES_DAMAGE` within 5 feet, a Reaction attack, a row per melee weapon and the Unarmed Strike) | | |
| Fighter: Champion | Additional Fighting Style `[]` | | Improved Critical (9.2), Remarkable Athlete (9.14), Heroic Warrior (9.12), Superior Critical (9.2), Survivor (9.5) |
| Monk: Open Hand | Open Hand Technique: Addle, Push, Topple (asked as an Unarmed Strike hits, `when` it was Flurry of Blows'; Focus save DC); Wholeness of Body (Martial Arts die + Wisdom, self); Fleet Step `[]` + a variant of each Step of the Wind row with no action (R181); Quivering Palm (R182: an Unarmed Strike `HIT` badge for 4 Focus Points, two ending rows (an action; an attack, no action) each followed by a `USES` Constitution save for 10d12 Force, half on a success) | | |
| Paladin: Vengeance | Oath of Vengeance Spells `[]`; Vow of Enmity (R182: a 1-minute `AttacksAgainst(ADVANTAGE, by_caster=True)` badge, a Channel Divinity use); Avenging Angel (R182: a 10-minute self badge with Fly 60 and hover, and an `AtTurnStart` Frightful Aura row on enemies: Wisdom save (spell save DC) or Frightened, attacks against it with Advantage, ends on damage) | | Relentless Avenger (9.14), Soul of Vengeance (9.11) |
| Ranger: Hunter | Colossus Slayer (asked: HIT, weapon, once per turn, `when` missing HP; 9.12 would make it automatic); Hunter's Lore `[]`; Superior Hunter's Defense (R186: a `WOULD_TAKE_DAMAGE` row per damage type, a Resistance badge until the end of the current turn); Horde Breaker (R187: `HIT_OR_MISS`, weapon attacks, once per turn, a row per weapon after that weapon, on another creature) | | Escape the Horde (9.2), Multiattack Defense (9.2), Superior Hunter's Prey (9.14) |
| Rogue: Assassin | Assassin's Tools `[]`; Infiltration Expertise `[]` + Roving Aim's `DropModifier(Speed)` on Steady Aim (R180) | | Assassinate (9.3), Death Strike (9.3), Envenom Weapons (9.11) |
| Bard: Lore | Magical Discoveries `[]` | Bonus Proficiencies | Cutting Words (9.12), Peerless Skill (9.12) |
| Cleric: Life | Life Domain Spells `[]`; Disciple of Life `[]` + `AddHealing(2, per_slot_level=1)` on healing spells cast with a slot; Supreme Healing `[]` + `MaximizeDice(healing=True)` on spells and Channel Divinity (both R180) | | Preserve Life (9.12), Blessed Healer (9.12) |
| Druid: Stars | Star Map: "Guiding Bolt (Star Map)", casts it with no slot, Star Map's own uses | | Starry Form, Twinkling Constellations, Full of Stars (9.12), Cosmic Omen (9.12) |
| Wizard: Evoker | Evocation Savant `[]`; Empowered Evocation `[]` + a hook adding the casting modifier to the first damage part of a Wizard-list Evocation spell's casting (not later-turn rows, not Magic Missile's or Scorching Ray's instances) | | Potent Cantrip (9.5), Sculpt Spells (9.10), Overchannel (9.5) |
| Barbarian: Zealot | Warrior of the Gods (a row per number of d12s, self, `uses_spent`); Zealous Presence (badge: Advantage on attacks and saves to the start of your next turn, up to 10 others); Divine Fury (R182: HIT, once per turn while raging, 1d6 + half the level, Necrotic or Radiant given in the pop-up's Edit); Fanatical Focus (R182: `FAILS_SAVE` reroll + Rage Damage, free) | | Rage of the Gods (9.6, 9.12, 9.17) |
| Fighter: Psi Warrior | Guarded Mind (R182: self, ends Charmed and Frightened, a Psionic Energy Die, no action; `untriggered`) | | Psionic Power (9.11, 9.12), Telekinetic Adept (9.11, 9.12, 9.14), Bulwark of Force (9.6, 9.17), Telekinetic Master (9.11) |
| Monk: Shadow | | | Shadow Arts (9.14), Shadow Step (9.14), Improved Shadow Step (9.17), Cloak of Shadows (9.6, 9.12) |
| Paladin: Ancients | Nature's Wrath (Strength save or Restrained, repeat save, 15-foot Emanation, a Channel Divinity use); Oath of the Ancients Spells `[]`; Undying Sentinel (`DROPS_TO_ZERO`, drops to 1 + 3 x Paladin level) | | Aura of Warding (9.4), Elder Champion (9.3, 9.4) |
| Ranger: Gloom Stalker | Gloom Stalker Spells `[]` | Iron Mind | Dread Ambusher (9.3), Umbral Sight (9.14), Stalker's Flurry (9.11, 9.17), Shadowy Dodge (9.17) |
| Bard: Glamour | | | Beguiling Magic (9.17), Mantle of Inspiration (9.12, 9.17, DI-123), Mantle of Majesty (9.10), Unbreakable Majesty (9.11) |
| Warlock: Archfey | Archfey Spells `[]` | | Steps of the Fey (9.17), Misty Escape (9.17), Beguiling Defenses (9.11), Bewitching Magic (9.17) |
| Cleric: War | War Domain Spells `[]` | Avatar of Battle | Guided Strike (9.12), War Priest (9.3), War God's Blessing (9.17) |
| Druid: Land | Circle of the Land Spells `[]`; Land's Aid (R182: thorns, a Constitution save for half in a 10-foot Sphere within 60 feet, a Wild Shape use; flowers, the same dice healed on one creature, no action) | Nature's Ward | Natural Recovery (9.12), Nature's Sanctuary (9.14) |
| Sorcerer: Draconic | Draconic Spells `[]`; Elemental Affinity `[]` + a hook adding the Charisma modifier to one damage roll of a spell dealing its type; Dragon Wings (self badge, Fly Speed 60) | Draconic Resilience | Dragon Companion (9.17) |
| Barbarian: Wild Heart | Animal Speaker `[]`; Nature Speaker `[]` | | Rage of the Wilds (9.4), Aspect of the Wilds (9.17), Power of the Wilds (9.4, 9.17) |
| Fighter: Eldritch Knight | Spellcasting `[]`; War Bond `[]`; Arcane Charge `[]` + a hook adding its teleport note to Action Surge | | War Magic (9.3), Eldritch Strike (9.10), Improved War Magic (9.3) |
| Monk: Mercy | Implements of Mercy `[]`; Hand of Harm (R182: Unarmed Strike `HIT`, once per turn, Martial Arts die + Wisdom Necrotic, 1 Focus Point); Hand of Healing (R182: heal Martial Arts die + Wisdom, 1 Focus Point; a free Flurry of Blows row); Flurry of Healing and Harm (R182: both, free, its own uses) | | Physician's Touch (Phase 10: a change adding a condition to another feature's row), Hand of Ultimate Mercy (9.12) |
| Paladin: Glory | Oath of Glory Spells `[]` | | Inspiring Smite (9.12, 9.17), Peerless Athlete (9.12), Aura of Alacrity (9.4), Glorious Defense (9.17), Living Legend (9.17) |
| Cleric: Trickery | Trickery Domain Spells `[]` | | Blessing of the Trickster (9.12), Invoke Duplicity (9.14), Trickster's Transposition (9.14), Improved Duplicity (9.12, 9.14) |
| Druid: Sea | Circle of the Sea Spells `[]`; Wrath of the Sea (R182: a 10-minute self badge ending if Incapacitated, a Wild Shape use; a spray as it's made and a Bonus Action spray later: Constitution save or (Wisdom)d6 Cold and pushed 15 feet; 5 or 10 feet by Druid level); Stormborn `[]` + `AddBadgeModifiers` (Fly, Cold/Lightning/Thunder Resistance) on it; Aquatic Affinity (`movement()` Swim Speed) | | Oceanic Gift (9.12) |
| Wizard: Abjurer | Abjuration Savant `[]` | | Arcane Ward (9.5, 9.17), Projected Ward (9.5), Spell Breaker (9.17), Spell Resistance (9.2) |
| Bard: Dance | | | Dazzling Footwork (9.11, 9.17, DI-125), Inspiring Movement (9.14, 9.17, DI-126), Tandem Footwork (9.3, 9.17, DI-126), Leading Evasion (9.4) |
| Rogue: Thief | Fast Hands `[]`; Second Story Work `[]` (its Climb Speed is `movement()`); Use Magic Device `[]` | | Supreme Sneak (9.6), Thief's Reflexes (9.3) |
| Warlock: Celestial | Celestial Spells `[]`; Healing Light (a row per number of d6s, `uses_spent`); Radiant Soul `[]` + a hook adding the Charisma modifier (asked: one target, once per turn) to a spell dealing Radiant or Fire; Celestial Resilience (rows: you; others, up to 5) | | Searing Vengeance (9.12) |

### 9.17 Gaps from the subclass sweep that no step covers

Found while sweeping the 2024 subclasses (9.16). Each needs a field, a
hook, or a fix to a bug or a subclass's wiring that no other step's table
names. The bug and wiring rows are cheap and unlock features already
designed: do them first.

| Rank | Source | Left to the GM | Kind |
|---|---|---|---|
| 5 | Wild Heart: Power of the Wilds (left `None`; DI-121 fixed in R182, which unblocked Frenzy, Avenging Angel, Fanatical Focus, Divine Fury and Land's Aid, now described) | Ram alone is writable (a melee `HIT` row, `largest_target=LARGE`, Prone, `when` the Rage is active); the feature waits for its other two options | **Field**: Lion's "Disadvantage on attack rolls against targets other than you" for enemies within 5 feet is an enemy aura (9.4's `Aura` gives allies only) with Taunting Step's inverse-`by_caster` gate (the `CASTS_SPELL` row below); Falcon's Fly Speed holds only while wearing no armor, which no badge modifier can say |
| - | ~~Frenzy, Avenging Angel, Fanatical Focus, Divine Fury, Land's Aid (DI-121, DI-122)~~ | Described (R182, 9.16's tracker) | **Done** |
| - | ~~Wiring: not granted as extensions~~ **done** (R182): every feature below is now granted with `extends=`; described since: Hand of Harm, Hand of Healing, Wrath of the Sea, Land's Aid, Guarded Mind, Vow of Enmity, Quivering Palm. Still `None` for other steps' reasons: Mantle of Inspiration (9.12), Inspiring Movement and Tandem Footwork (9.3, 9.14), Hand of Ultimate Mercy (9.12), Nature's Sanctuary (9.14), Starry Form (9.12). The old row: | Their rows would spend nothing of their parent's: Mantle of Inspiration and Inspiring Movement, Tandem Footwork (Bardic Inspiration: DI-123 in `BardGlamour.py:26`, DI-126 in `BardDance.py:30`); Hand of Harm, Hand of Healing, Hand of Ultimate Mercy (Monk's Focus: DI-124 in `MonkMercy.py`); Wrath of the Sea, Land's Aid, Nature's Sanctuary (Wild Shape: DI-037, `DruidSea.py`, `DruidLand.py`); Guarded Mind (Psionic Power, `FighterPsiWarrior.py`); Vow of Enmity and Quivering Palm are the DI-120 row below | **Wiring**: `extends=` on each, then their rows can be written (Hand of Ultimate Mercy also keeps its own use; DI-123 asks to check whether Mantle of Majesty's own `extends=` is intended). Guarded Mind, once wired: if its owner starts its turn Charmed or Frightened, a Psionic Energy Die ends every effect giving it those conditions (`ends_conditions=(Charmed, Frightened)`, `targets_self`); its Psychic Resistance is the sheet's |
| 5 | Zealot: Rage of the Gods, Revivification (left `None`, subclass sweep) | Reaction as a creature within 30 feet would drop to 0 Hit Points: it drops to the Barbarian level's Hit Points instead | **Engine**: `DROPS_TO_ZERO` asked of others within N feet (it's asked of the owner only), with `drops_to` on that creature |
| 5 | `CASTS_SPELL` (6.7's leftover): Life: Blessed Healer; Stars: Starry Form's Chalice; Glamour: Beguiling Magic; Archfey: Steps of the Fey, Misty Escape, Bewitching Magic; Glory: Inspiring Smite; Abjurer: Arcane Ward (left `None`, subclass sweep) | Beguiling Magic: right after you cast an Enchantment or Illusion spell with a slot, a creature you can see within 60 feet makes a Wisdom save or is Charmed or Frightened (a row each) for 1 minute, repeating the save at the end of each of its turns; once per Long Rest, or a Bardic Inspiration use restores it. Steps of the Fey: its free Misty Steps (Charisma modifier per Long Rest: writable now, as Star Map's), and with every casting of Misty Step, slot or not, Refreshing Step (you or one creature within 10 feet: 1d10 Temporary Hit Points) or Taunting Step (creatures within 5 feet of the space you left: Wisdom save or Disadvantage on attack rolls against creatures other than you until the start of your next turn). Misty Escape: Misty Step as a Reaction to taking damage (with a slot or a Steps of the Fey use), and Disappearing Step (Invisible until the start of your next turn or right after you attack, deal damage or cast: `EndsWhen` exists) and Dreadful Step (creatures within 5 feet of the space left or arrived in: Wisdom save or 2d10 Psychic). Bewitching Magic: right after you cast an Enchantment or Illusion spell with an action and a slot, Misty Step as part of the same action, without a slot. The others' own text is in their rows (9.12, 9.5) | **Engine**: `CASTS_SPELL` is data only (CombatTriggers.py), with spell-name, school, slot and action gates; a `USES` `after=` the free Misty Steps row misses slot castings, and its `aim` can't pick "others, not the caster" for a self-targeted spell. **Field**: Taunting Step's "against creatures other than the giver" (a `D20Mode` gate, the inverse of `AttacksAgainst.by_caster`; as Power of the Wilds' Lion needs), a Reaction casting of a spell with a slot (a feature's `spell=` row is a free casting; the spell's own row keeps its Bonus Action), and a free casting that costs no action (DI-121's family). The rows themselves are writable now |
| 5 | Dance: Dazzling Footwork (left `None`, subclass sweep) | Its Unarmed Strike isn't Dexterity-based or the Bardic Inspiration die's on the sheet's weapon row, so the combat picker's row is wrong for a Dance Bard | **Bug, DI-125**: `Unarmed.py` and the sheet's Unarmed Strike (`building/starting_equipment.py`) don't say it; a feature's adjustments don't reach weapon rows (Phase 10). The feature's own rows are 9.11's |
| 5 | War: War God's Blessing; Draconic: Dragon Companion (left `None`, subclass sweep) | War God's Blessing: Shield of Faith or Spiritual Weapon cast with a Channel Divinity use instead of a slot, as a Bonus Action, without Concentration for 1 minute; ends early if cast again, on Incapacitated or death. Dragon Companion: its free casting of Summon Dragon (once per Long Rest, `uses_per_long_rest=1`) without Concentration for 1 minute. A row with `spell=` would hold the caster's Concentration (Concentration saves, ending another Concentration spell): silently wrong | **Field**: a feature row that drops its spell's Concentration is **built** (R181: `concentration=False`; Dragon Companion's choice at casting is a variant, Phase 10). Still waiting: Spiritual Weapon's later attacks are held by the casting's Concentration (R178), so War God's Blessing's casting would leave them nothing to hold them: they need holding by its 1-minute badge; the early end on Incapacitated is 9.6's `EndsWhen`. Summon Dragon has no combat effects and brings no stat block (the summon registry is 9.9's) |
| 5 | Glory: Glorious Defense (left `None`, subclass sweep) | Reaction (Charisma modifier uses): as its owner or a creature it can see within 10 feet is hit by an attack roll, + Charisma modifier (minimum 1) to the target's AC against that attack; if it then misses, one weapon attack against the attacker | **Engine**: `HIT_BY` is asked of the creature hit only, so another creature's hit needs an event asked of those near it (`within_ft=10`, `sees=True`); the counterattack is 9.11's attack with a weapon, after the hit turned into a miss |
| 4 | Zealot: Rage of the Gods; Psi Warrior: Telekinetic Thrust; Gloom Stalker: Stalker's Flurry (Mass Fear) (left `None`, subclass sweep) | Rage of the Gods comes "when you activate your Rage"; Telekinetic Thrust after Psionic Strike; Mass Fear after Dreadful Strike | **Field**: an extension's `USES` / `HIT` row `after=` its parent's row |
| 4 | Wild Heart: Aspect of the Wilds (left `None`, subclass sweep) | Owl: Darkvision 60 feet, or 60 feet more; Panther: a Climb Speed equal to its Speed; Salmon: a Swim Speed equal to its Speed. Chosen at a Long Rest, always on | **Field**: the Long Rest choice isn't recorded on the sheet, so `movement()` can't return Panther's `Movement(climbs=True)` or Salmon's `Movement(swims=True)`, and Owl's Darkvision is a sense of the sheet's (GrantSense), not a `Vision` |
| 4 | Psi Warrior: Bulwark of Force (left `None`, subclass sweep) | Half Cover for up to Intelligence modifier (minimum 1) creatures, its owner included, for 1 minute | **Field**: a "has Half Cover" badge modifier counted as the dialog's cover is (+2 AC and Dexterity saves, not with other cover, not against `ignores_cover`); `ArmorClass(2)` would stack with the dialog's cover. Its ending is 9.6's |
| 4 | Gloom Stalker: Shadowy Dodge (left `None`, subclass sweep) | Reaction as a creature makes an attack roll against you: Disadvantage on it (Warding Flare's one-roll badge), then teleport up to 30 feet (table) | **Field**: an `ATTACKS` gate for a roll against the owner (`AttackRollOutcome.target` is known); a `when` would ask on every enemy attack roll in the fight |
| 4 | Abjurer: Spell Breaker (left `None`, subclass sweep) | Counterspell and Dispel Magic always prepared (in the picker as spells); Dispel Magic as a Bonus Action with the Proficiency Bonus added to its ability check; a slot used for either isn't expended if it fails to stop a spell | **Field**: the Bonus Action is ready (a `CostsAction(BONUS_ACTION)` variant of Dispel Magic, R181); left: the Proficiency Bonus on its ability check, and a slot given back when the spell fails; Counterspell and Dispel Magic aren't described yet, and hooks don't reach text-read spell rows |
| 3 | Shadow: Improved Shadow Step (left `None`, subclass sweep; an extension of Shadow Step) | 1 Focus Point drops Shadow Step's Dim Light requirement and adds an Unarmed Strike after the teleport | **Field**/wiring: an extension of Shadow Step whose row spends Monk's Focus' points (two parents); Shadow Step itself waits (9.14) |
| 3 | Glory: Living Legend (left `None`, subclass sweep) | Bonus Action, 10 minutes, once per Long Rest or a level 5 slot: Advantage on Charisma checks; a Reaction to reroll a failed save (`FAILS_SAVE`, `reroll_save=0`, could be written); once on each of its turns, a missed weapon attack roll hits instead | **Field**: a "the miss hits instead" outcome on a `MISS` row (Unerring Strike), and restoring the use with a spell slot (Wild Companion's, 9.12) |

### Left to the table, by design (rank 1-2)

Not simulated, on purpose (principle 8), so nothing to build: Feather Fall
and Slow Fall (falling), Fly's fall as it ends, Divine Sense, Tinker's
Magic, Portal Step's teleport, Misty Step's teleport (`[]`; the map could
move the token later), Hunter's Mark's Perception Advantage, Lethargy
Resilience's save at the table, Burning Hands' burning objects, Moonbeam's
revert of a shape-shifter, Mage Armor ending as the target dons armor,
Sacred Weapon ending as you stop carrying the weapon, Luck's (Halfling)
reroll of a 1 (`untriggered`), Zone of Truth's Charisma save (`[]`; it
only matters for lying), Tavern Brawler's reroll of 1s on Unarmed Strike
damage, War Caster's spell instead of an Opportunity Attack, Powerful
Build's Advantage on checks to end Grappled, Incapacitated's "can't
speak", and Spider Climb's ceilings (`Movement(climbs=True)` covers it;
the note is flavor).
