---
name: combat-effects
description: Combat effects - what a spell or feature does in a fight (saving throw or attack roll, which ability, damage dice and types, half on a save, a condition or badge and how long it lasts, what the badge does while it's on, upcasting, cantrip scaling, healing, Temporary Hit Points, a use that casts a spell, when it's used by itself (its trigger - on a hit, as its owner is hit, drops to 0, rolls Initiative, fails a save - or why it has none), or nothing to apply at all), written as CombatEffect objects in the spell's class (content/spells/spell_classes) or the feature's class (its combat_effects() method), and used by the combat UI's Custom Effect picker instead of reading the rules text. The same CombatEffect model monster abilities use. Holds the format, the design principles, the rubric for each field and for features, and a script that checks every spell's and party feature's effects, lists spells without them (by level, class or campaign) and a party's features still read from their text, gives a coverage line per campaign, reports notes repeated often enough to be a missing field, lists notes about a stat (AC, a defense, Speed, Hit Point maximum, size) and whether a badge's modifier counts it, lists party features whose Trigger has no triggered row and no stated reason, drafts spells' effects from the text as Python for review, writes reviewed drafts into each spell's class and compares them with the text reading. Use when adding, reviewing or fixing a spell's or feature's combat effects, when a spell or feature fills the Custom Effect form wrongly, when a campaign's spells or features should be checked, or when someone asks why a picker row says "Read from its rules text".
---

# Combat effects (spells and features)

The combat UI's Custom Effect dialog fills its form from a spell
(`spell_option()` in `combat/fight/picker/spell_rows.py`). A spell whose
`combat_effects()` returns a list is filled from it; any other spell is read
from its rules text with regexes, which the GM then has to check. Combat
effects replace that guess with checked data, so every one must be right.

Spells, features and monster abilities all describe themselves with the same
model, `CombatEffect` (`combat_effects/combat_effect.py`; its docstring has every
field). The plan behind this is `Notes/active/combat-effects-plan/`.

## Principles

From `Notes/active/combat-effects-plan/design.md` (Design principles); each is a reason a
draft gets sent back:

1. **One vocabulary.** Spells, features and monster abilities all return
   `CombatEffect`s; a spell and a feature that do the same thing are
   written the same way.
2. **The model describes the rules, not the form.** Say what happens; the
   picker decides what fits the dialog and turns the rest into notes.
3. **Caster numbers are worked out when used.** No DC, attack bonus or
   modifier written in; a feature may work out its own from `character`.
4. **`None`, `[]` and a list mean the same everywhere:** not described yet
   / nothing to apply / one picker row per item.
5. **Notes are the escape hatch, and a repeated note is a missing field.**
   `notes` lists the ones written for three or more spells or features;
   report any you add to.
6. **The simulator never guesses positions or table decisions.** What
   depends on where creatures are, or on a choice at the table, is a note
   or a trigger with a `when` (a prompt), never counted.
7. **Nothing lands on a target unless the effect says so.**
8. **An extension's uses are its parent's.** An extension that is another
   way to use its parent describes its own rows (they spend the parent's
   uses unless it has its own); one that only changes the parent's effect
   says so in `combat_adjustments` (`Adjustment(PARENT, ...)`) and returns
   `[]`.

## Where they live

In the spell's **class**, `content/spells/spell_classes/<level>.py`
(`cantrips.py`, `level1.py`, ...; see `engine/spells/class_spell.py`):

```python
class Fireball(ClassSpell):
    rules = SpellRules(...)

    def combat_effects(
        self, character: CharacterView | None = None
    ) -> list[CombatEffect]:
        return [
            CombatEffect(
                roll=EffectRoll.SAVE,
                save_ability=Ability.DEXTERITY,
                half_on_success=True,
                damage=(CombatDamage("8d6", DamageType.FIRE, upcast="1d6"),),
            )
        ]
```

The list holds:

- one effect per way to cast it: usually one; several for options with
  different mechanics (Command's five, each `name="Command: Grovel"`) or
  steps of one casting (Ice Knife's shard, then its explosion), or
- nothing (`[]`) when the spell has nothing to apply to a creature in a fight.

A spell whose `combat_effects()` returns `None` (no method, or a JSON spell)
is "not described yet" and is read from its text.

**Every spell is a class** (since 2026-11-09). A spell scraped since, a
record with no class yet, isn't converted by hand: `add` turns it into a
class (with `tools/spell_class_converter.py`, which checks
the class says what the record said) and gives it your effects. One the
converter can't write (a malformed record) is refused, and `todo` says why;
its record wants a scraper fix. There is no JSON for combat effects any
more: never edit the source spell JSON by hand.

Leave out every number that belongs to the caster (`dc`, `attack_bonus`): the
picker works those out. Leave out every field at its default.

Dice may be written as text (`"8d6"`, `"1d10 + 3"`): the field turns it into
a `Dice` (`rules/dice.py`) as the effect is built. Dice the code computes are
`Dice(count, Die.D8)`, added to with `+` (`MARTIAL_ARTS_DIE.at(character) *
2`, `dice + modifier`), never text glued together.

## Tools

```bash
S=.claude/skills/combat-effects/effects.py
python $S todo --campaign time_loop_pr          # what's missing, and where each goes (also --level N, --class Wizard, --name X)
python $S draft --level 2 --out <scratchpad>/draft.py   # drafts as Python + a review sheet with each spell's full text
python $S add <scratchpad>/draft.py             # check the reviewed EFFECTS, write each into its class
python $S compare --level 2                     # where the effects and the text reading disagree
python $S check                                 # run before you report: exit 1 on any problem
python $S features --campaign curse_of_the_lich [--member Kivi] [--all]   # a party's features still read from text, with file:line
python $S coverage                              # one line per campaign: spells and features described, and their triggers
python $S triggers --campaign curse_of_the_lich [--all]  # features with a Trigger fact but no triggered row and no reason; exit 1 if any
python $S notes [--min 3]                       # notes on 3+ spells/features: a field the model may be missing
python $S stats [--campaign curse_of_the_lich]  # notes naming AC, a defense, Speed, HP maximum or size; NOTE ONLY = no modifier counts it
```

The draft file is a Python module: `EFFECTS = {"Spell name": [CombatEffect(...), ...]}`,
each spell's checks as comments above it, imports included. Write drafts in
the scratchpad, never the repo. A draft the model refuses (a damage type to
choose with no choices yet) is left as a dict with the reason; `add` refuses
it until you write it as `CombatEffect(...)`. `add` writes nothing if any
spell in the file has a problem, and refuses to replace effects a spell has
already unless you pass `--force`. Use that only when you are fixing that
spell on purpose; it replaces the whole `combat_effects()` method, hand
edits included.

To fix one spell that has a class, you can also edit its `combat_effects()`
directly; then run `check` and the tests below.

## Procedure

1. `todo` for your filter, then `draft --out`.
2. For **every** spell, read its full description on the review sheet and fix
   the draft field by field against the rubric below. The draft comes from the
   regex reading these effects exist to replace. "Improved description agrees"
   only means the two automatic readings agree, not that they are right.
3. `add`, then `compare` for your filter. Every difference it lists must be one
   you made on purpose (the reason is usually in the effect's notes).
4. `check`, and `./run_tests.sh -q tests/content/spells/spell_classes/test_spell_classes.py tests/combat/fight/picker/test_spell_combat_effects.py tests/combat/ui/test_effect_options.py tests/combat/fight/picker/test_picker_rows.py`.
   A picker-row golden that changes is a spell now described: read the
   diff (the `snapshot-diffs` skill) before `UPDATE_SNAPSHOTS=1`.

## Features

A feature's effects live in its class's `combat_effects(self, character)`
(`engine/features/feature.py` has the contract). There is no draft or `add`
for features: write the method by hand, then `check` and
`./run_tests.sh -q tests/combat/fight/picker/test_feature_combat_effects.py tests/combat/fight/picker/test_picker_rows.py`.
Work party by party: `features --campaign <name>` lists what's left, with
where each class is.

The rubric above applies; on top of it:

- **`[]` for a feature with nothing to put on a creature in a fight**:
  senses (Darkvision), proficiencies, languages, a feature that only grants
  spells (its spells are in the picker as spells: Cartographer Spells),
  one used from its own control (Wild Shape, a summon), Spellcasting
  itself, or a rider that only changes another feature (then also
  `combat_adjustments`). A passive feature that only changes the stat
  block can stay `None` (no row either way); give it `[]` only when it has
  no `trigger=FeatureTrigger.PASSIVE`.
- **Work numbers out from `character`**: the level's dice
  (`SNEAK_ATTACK_DICE.at(character)`), a pool (Lay on Hands' `5 x Paladin
  level`, said in a note), a DC through `calculate_dc`. A
  computed amount is a `Dice`, never text built with an f-string or
  `str()`: Radiance of the Dawn's `Dice(2, Die.D10) + level`, Healing
  Light's `Dice(count, Die.D6)`, a flat `Dice(bonus=level)`. Text such as
  `f"2d10 + {wisdom}"` reads `"2d10 + -1"` for a negative modifier, which
  doesn't parse.
- **A use that casts a spell** sets `spell="Hunter's Mark"` and only what
  differs: its `name` ("Divine Smite (Paladin's Smite)"), a note ("Without
  a spell slot, once per Long Rest."), another action. The spell's own
  effect, badge and modifiers come along. A feature that lets its owner
  cast a level 1+ spell it grants without a slot (Fey Touched, Fiendish
  Legacy) gives one such row per spell; a cantrip's needs none.
- **A feature's own attack** (Martial Arts' Bonus Unarmed Strike, Flurry of
  Blows) sets `attack_bonus` itself, worked out from `character`: the
  picker's default is the spell attack bonus.
- **A badge its owner puts on itself** (Patient Defense's Dodge, Sacred
  Weapon) says "pick yourself as the target" in a note; what it does only
  some of the time is a modifier with a `when` (Dodge's Disadvantage "if
  it can see the attacker"), which the simulator shows but doesn't count.
- **Several ways to use one feature** are several effects, each with a
  `name` (Channel Divinity's "Divine Spark: heal", "Divine Spark: harm", "Turn Undead"); an extension's ways go
  in the extension's own `combat_effects()`, not the parent's.
- **A choice at the table** (which damage type, which of two options) is
  `CombatDamage(dice, None, choices)` or one effect per option, never a
  guess.
- **A feature that changes another's effect** (Combat Inspiration on
  Bardic Inspiration, Empowered Evocation on Evocation spells) returns it
  as data from `combat_adjustments(character)`: see "Adjustments" below.
  Never check names or walk another feature's effect by hand.
- **Badges and their modifiers** work as for spells: a feature that lasts
  and marks its targets (Sacred Weapon, Rage) gives a `CombatCondition`
  named after the feature, with its `modifiers` when the model has them.
- **Weapon Mastery** isn't a feature's row: each mastery property is
  written once, in `engine/items/weapon_mastery_effects.py`, and the picker
  adds its row ("Longsword: Sap", `after=` the weapon) under each weapon
  its wielder has the mastery of. A feature that grants masteries (Weapon
  Mastery) gives `[]`. Nothing yet changes a mastery's row or a weapon's
  (adjustments reach spell and feature rows only): say so in the feature's
  notes.
- **Subclasses with no party member** aren't listed by `features
  --campaign`: read the feature file's classes directly, and run each
  `combat_effects()` on a bare `Character` at levels 3, 11 and 20.
  `check`, `notes` and `triggers` skip them too, so an OK proves nothing:
  run `trigger_problems(feature.name, effects)`
  (combat_effects/triggers.py) and `effect_options(...)` on the
  example build in a scratch script. For a species, set
  `builder.species_builder` on a registered build: a level-20 one and a
  level-3 example (some Barbarian/Monk builds have no Unarmed Strike,
  DI-164).

### Adjustments (one feature changing another's effect)

`engine/features/combat_adjustments.py` (its docstring has the design; plan
Phase 10). A feature returns `(Adjustment(applies, changes), ...)`:

- **`applies`**: `PARENT` (the feature it's granted onto with `extends=`:
  Mindless Rage on Rage), `Applies(features=(ActionSurge,))` (by class:
  Arcane Charge), `Applies(spells=Spells(school=School.EVOCATION,
  on_list=CharacterClass.WIZARD))`, or several of these at once (Supreme
  Healing: `features=(ChannelDivinity,), spells=Spells()`). Then only rows
  that deal one of `deals`, or heal (`heals=True`). `rows=Rows.CASTING`
  (default: the use or casting itself, `spends_use`) or `Rows.ALL` (later
  turns' rows too). `Spells(with_slot=True)` leaves out a feature's free
  casting; `min_level`/`max_level` bound the spell's level.
- **`changes`**, made in a fixed order whatever order features come in:

| Change | Phase | For |
|---|---|---|
| `DropModifier(Speed)` | drop | Roving Aim: Steady Aim's badge loses `Speed(set_to=0)`; only from the source's own effect |
| `MaximizeDice(healing=True)` / `(damage=True)` | set | Supreme Healing; Overchannel. The same twice is once |
| `CostsAction(ActionType.BONUS_ACTION)` | set | another action, or `ActionType.NO_ACTION` (part of another action: Fleet Step). Two different ones conflict (`Change.conflicts`): the first by name counts, and the row says which wasn't made |
| `AddNote(text)` | add | Combat Inspiration's two more ways to spend the die |
| `AddDamage(CombatDamage(...))` | add | a damage part more |
| `AddToOneDamageRoll(amount, types, when=)` | add | "add X to one damage roll": Empowered Evocation, Elemental Affinity, Radiant Soul. It finds the part (a chosen type gets a `when`), and on a row of instances it's a note. Nothing for 0 or less |
| `AddHealing(amount, per_slot_level=)` | add | Disciple of Life's 2 + slot level (`upcast` becomes "2d8 + 1") |
| `AddBadgeModifiers(modifiers, badge=)` | add | Mindless Rage's `ConditionImmunity` on the Rage badge (the source's own name unless `badge`) |
| `AlsoEnds(conditions)` | add | Mindless Rage ends Charmed and Frightened |

A change decides from the row as its phase found it, never from what
another change in the same phase made (`AdjustContext.before`): one
damage roll is one of the row's own. A new SET change that can't be made
with another overrides `conflicts` and `describe`; nothing else in
`adjusted` knows change classes.

**A variant: another way to use the row**, not a change to it:
`Adjustment(applies, changes, variant="Fleet Step")` keeps the row as it
was and adds "<row> (Fleet Step)" after it, with every in-place change and
its own. It spends what its row spends. Use it when the text gives a
choice at use time ("you can also ...", "when you cast it, you can modify
it so ..."); change the row in place when the text always applies
("whenever you cast ..."). Fleet Step:
`Adjustment(Applies(features=(StepOfTheWind,), rows=Rows.ALL),
(CostsAction(ActionType.NO_ACTION), AddNote("Fleet Step: ...")),
variant="Fleet Step")`. A card's Use or Cast button gives the row itself,
never a variant.

**Which mechanism**:

| The feature's text | Write |
|---|---|
| A use of its own | its `combat_effects()` rows |
| Another way to spend its parent's uses (Radiance of the Dawn) | its rows, granted with `extends=` |
| Always changes how its parent works (Mindless Rage) | `Adjustment(PARENT, ...)`, `[]` rows |
| Always changes other features' or spells' rows (Empowered Evocation) | `Adjustment(Applies(features=/spells=), ...)` |
| Adds a choice of another way to use them (Fleet Step, Overchannel) | an Adjustment with `variant=` |
| Changes stats while its badge or another's is on | the badge's `modifiers`; on another's badge: `AddBadgeModifiers` |
| Always-on stats, movement | `movement()`, always-on modifiers (plan 9.2) |
| Happens as something else happens (a hit, a failed save) | a row with a `trigger` |

A feature row that casts a spell without its Concentration says
`concentration=False` (None, the default, is the spell's own). The
row's own fields win over the spell's (`CombatEffect.over`).

The row's tooltip ends "Changed by <feature>." A change the vocabulary
can't say yet (an area made larger: Aquatic Affinity; a weapon's row:
Dazzling Footwork) is a missing change: leave the feature `None` and add
it to the plan's Phase 10 list, never a note standing in for it.

## Triggers

A row says *what*, its `trigger` says *when* (`combat_effects/triggers.py`,
plan Phase 6). Every feature whose improved description has a `("Trigger",
...)` fact gets one, or says why not: `triggers --campaign <name>` lists
those that do neither, and a test runs it for each party.

**The event** is what the "Trigger" fact names, from the owner's side:

| The text says | Event | The row fires against |
|---|---|---|
| "you hit ... with an attack roll" | `HIT` | the creature hit |
| "you miss" | `MISS` | the creature missed |
| "when you make an attack" (hit or miss, after it: Horde Breaker) | `HIT_OR_MISS` | the creature attacked |
| "an attack roll hits you" (before its damage: Shield, Deflect Attacks) | `HIT_BY` | the attacker |
| "a creature makes an attack roll" (before it's rolled: Warding Flare) | `ATTACKS` | the attacker |
| "you take damage from a creature" (after it: Hellish Rebuke) | `TAKES_DAMAGE` | the one that dealt it |
| "when you take damage" and what it gives or takes off counts against that damage (before it, before Resistance: Absorb Elements, Stone's Endurance, Superior Hunter's Defense) | `WOULD_TAKE_DAMAGE` | its owner |
| "you are reduced to 0 Hit Points" | `DROPS_TO_ZERO` | its owner |
| "you reduce a creature to 0 Hit Points" | `REDUCES_TO_ZERO` | the one reduced |
| "you become Bloodied" | `BLOODIED` | its owner |
| "you fail a saving throw" | `FAILS_SAVE` | its owner |
| "you roll Initiative" | `ROLLS_INITIATIVE` | its owner |
| a later step of the same casting or use ("Hit or miss, the shard explodes") | `USES` with `after=` the step before | that step's target |

**The mode** follows from the text and the costs, never set by hand:

- **AUTO** (applied, no pop-up): `optional=False` ("it happens", "you
  regain", a monster's rider), no `when`, nothing spent (no uses counted,
  no Reaction, no slot) and every gate checked. Dark One's Blessing,
  Superior Inspiration, Tree Club's Prone.
- **ASK** (one pop-up per Apply): "you can" (`optional=True`, the
  default), or it spends something (a use, a slot, a Reaction: Shield,
  Uncanny Metabolism), or it has a `when`, or a gate couldn't be checked
  (a typed hit's row, a creature's size), or it's aimed past its target.
  With the setting off, a turn-column button.

**Gates**, from the words of the trigger, each checked by the simulator:
"with a melee/ranged/weapon/unarmed/spell attack" `attacks=AttackKind...`;
"a Large or smaller creature" `largest_target=`; "and deal damage to it"
`needs_damage=True`; "a Critical Hit" `critical_only=True`; "once per
turn" `once_per_turn=True`; "an enemy" `enemy_only=True`; a Reaction its
action doesn't say `reaction=True`; "a different creature", "each creature
within 5 feet of it" `aim=TriggerAim.ANOTHER` / `ALSO_OTHERS` (the GM picks
them in the pop-up); "each creature within 10 feet of it" as it drops to 0
(a Death Burst: Curse Burst) `aim=TriggerAim.OTHERS`, which a
`DROPS_TO_ZERO` row may have too and which goes off even when its owner is
killed outright; "when you take Fire or Cold damage"
`damage_types=(DamageType.FIRE, DamageType.COLD)` (`WOULD_TAKE_DAMAGE`
only; when what it gives depends on the type, as Absorb Elements'
Resistance does, a row per type, each gated by its own). A row that only heals or gives uses back is left out
when it would give nothing, and one with uses is left out with none left
(the status line says so).

**A `when`** is for what only the GM can judge, written as what follows
"if": a damage type the dialog may have retyped, what its user did
earlier this turn ("you used Reckless Attack"), a roll it doesn't make
(Relentless Rage's DC 10 Constitution save). A `when` always asks: don't
add one for something a gate checks, or the row stops being AUTO for
nothing.

**Distance and sight are fields, never words in a `when`** (explicit-
attributes plan Phase 2). The other creature within N feet of the row's
owner is `within_ft=N` on the `CombatTrigger` (Hellish Rebuke's 60, Storm's
Thunder's 60) or on a badge's `WhenHit` (Fire Shield's 5). The owner seeing
it ("you can see it") is `sees=True`. Once the battle map is in use, they're
settled from it (the distance, and the owner's sight of the other creature,
combat/arena/senses.py): the row fires as if they weren't there, or not at
all. Off the map they're asked, worded for the GM by `CombatTrigger.asks`
("you can see it within 60 feet of you"). `check` flags a `when` that still
says "within N feet" or "you can see it". A rules condition's "if the
attacker is within 5 feet of it" is the same on a modifier: `within_ft` /
`farther_than_ft` on `AttacksAgainst` and `CriticalHitsAgainst`
(combat_effects/rules_conditions.py: Prone, Paralyzed, Unconscious). On a
modifier, sight is the `sight` field, not a `when`: `SightGate.ATTACKER_SEES`
/ `ATTACKER_DOESNT_SEE` on the target's AttacksAgainst (Faerie Fire,
Invisible), `TARGET_SEES` / `TARGET_DOESNT_SEE` on the attacker's own
D20Mode (Invisible). The map settles it, and the GM is asked its phrase
("the attacker can see it") otherwise.

**Leave it untriggered, and say why** (`untriggered = "..."`, a class
attribute on the feature) when the event is one the simulator can't see or
doesn't make: moving or falling (Slow Fall), taking the Attack action as
such (Sacred Weapon), a d20
showing 1 (Luck), a save the player rolls at the table (Lethargy
Resilience), a change to a spell's casting (Jolt to Life), or a die the
*creature with the badge* spends (Combat Inspiration: a badge's trigger,
not built). The row stays in the picker for use by hand; its notes say
when. A position event never gets a trigger (principle 8).

## Rubric

Names are the Python ones; `Ability`, `Condition` and `DamageType` come from
`rules.abilities`, `rules.conditions` and `rules.damage`, the rest from
`combat_effects.combat_effect`.

- **`roll`.** `EffectRoll.ATTACK` when the caster makes a spell attack, or a
  weapon attack the spell grants (True Strike). `EffectRoll.SAVE` when the
  *target* rolls a save that decides the effect. Leave it out
  (`EffectRoll.NONE`) when it just happens: healing, buffs, auto-hit damage
  (Magic Missile), or a condition with no save (Invisibility). If a spell has
  both an attack and a save, give each its own effect (Ice Knife: "Ice Knife:
  shard", then "Ice Knife: explosion").
- **`save_ability`** (with a save): `Ability.DEXTERITY`. **`half_on_success`**
  only when the text says half as much damage on a success. **`repeat_save`**
  only for "at the end of each of its turns, the target repeats the save,
  ending the effect on a success" (Hold Person). A `RepeatSave` in its place
  says more: `on_damage=RollMode.ADVANTAGE` when it also repeats the save as
  it takes damage (Tasha's Hideous Laughter), `on_fail=(Condition.UNCONSCIOUS,)`
  when the save is made once at the end of its next turn and failing it
  gives those conditions (Sleep: give the badge that should stand for them
  no `until`, so it outlasts the first condition). An Athletics check to
  escape goes in `notes`; a save as it enters the area is the area's
  (`AreaTiming`).
- **`damage`.** A tuple of `CombatDamage(dice, damage_type)`, only the damage
  the hit or failed save deals *now*. Damage on later turns, on moving
  through an area, or on a later hit goes in `notes` (Witch Bolt's 1d12,
  Spike Growth, Ensnaring Strike), or in the badge's modifiers when the
  model has it (Hunter's Mark's `ExtraDamageFrom`, a turn's damage as a
  trigger row: see Triggers). One part per damage type.
  `upcast="1d6"` goes only on the part the higher-level paragraph names.
  `cantrip=((5, "2d8"), (11, "3d8"), (17, "4d8"))` only when the dice
  themselves grow (Eldritch Blast's extra beams are `instances`). `add_modifier=True`
  when the text adds "your spellcasting ability modifier"; damage equal to
  the modifier alone is dice `"0"` with it (Green-Flame Blade's leaping
  fire, `cantrip` giving its dice from level 5). When the caster
  picks the type: `CombatDamage("2d6", None, (DamageType.ACID, DamageType.COLD,
  ...))`. Damage only some targets take is a part with `when`, what follows
  "if": Divine Smite's `CombatDamage("1d8", DamageType.RADIANT, when="the
  target is a Fiend or an Undead")`. When the dice *replace* the others for
  some targets, make a second effect instead ("Toll the Dead (hurt target)"
  with d12s).
- **`instances`.** `CombatInstances(count, upcast=0, cantrip=..., noun="")`
  when one casting rolls and deals its damage several times, at one target or
  several: Scorching Ray `CombatInstances(3, upcast=1, noun="ray")`, Magic
  Missile's darts, Eldritch Blast `CombatInstances(1, cantrip=((5, 2), (11,
  3), (17, 4)), noun="beam")`. The damage is one instance's. The dialog fills its
  Times box with the count. Extra *targets* per slot level are not
  instances: they go in `notes`.
- **`healing`.** `CombatHitPoints(dice, upcast=..., add_modifier=...)` for Hit
  Points each target regains now (Cure Wounds, Healing Word); the picker
  fills the form's amount box with it, set to Healing. `upcast` is dice
  or a number, as text (Heal's `upcast="10"`). Hit Points regained later, or "equal to half the
  damage dealt" (Vampiric Touch), go in `notes`.
- **`temp_hp`.** The same for Temporary Hit Points (False Life, Armor of
  Agathys), with the Temp HP box. An effect has at most one of `damage`,
  `healing` and `temp_hp` (the form has one amount box): a spell that deals
  damage puts its Hit Points in `notes`. When the caster gets them ("You gain
  ..."), say so in `notes`: the dialog gives them to its targets.
- **`conditions`.** A tuple of `CombatCondition(...)`, each a rules condition
  (`CombatCondition(Condition.PRONE)`) the effect gives, **or the spell's own
  name as a badge** on its targets (`CombatCondition("Bless")`; also Faerie
  Fire, Shield, Hunter's Mark). Use a badge when the spell lasts and marks its
  targets with something the form can't show (a bonus, a rider), and not for
  an area (Spike Growth), for healing or damage that's over when cast, or for
  a spell that's instantaneous. Nothing is put on a target unless the effect
  says so. Use `until` only when it lasts until the start or end of a turn
  (`until=(TurnEdge.END, TurnOf.TARGET)` = the end of the target's next turn;
  `TurnOf.SOURCE` = the caster's; `(TurnEdge.END, TurnOf.CURRENT)` = "until
  the end of the current turn", Steady Aim's and Sentinel's Halt's Speed 0);
  otherwise it lasts the spell's duration.
  List every condition it gives (Tasha's: Incapacitated and Prone): the
  dialog applies them all, for the same time, and one repeat save ends them
  all. A spell whose option only lasts the target's next turn (Command: Halt)
  marks it with its own name until `(TurnEdge.END, TurnOf.TARGET)`.
- **`needs_conditions`.** The conditions its user must have for it to be
  used, by name, all of them: the badge an earlier use of the user's gave
  (Frenzy's `("Rage",)`, Wrath of the Sea's later spray). Its trigger
  doesn't fire without them, and the row's note says so, so don't also
  write it in a `when` or `notes`.
- **`ends_conditions`.** The conditions it ends, by name, on the targets its
  conditions would land on (every target with no roll): Lay on Hands'
  `(Condition.POISONED,)`. "End one of ..." is a row per condition
  (Lesser Restoration: Blinded, Deafened, Paralyzed, Poisoned), not one row
  ending them all. Don't also write "take it off by hand" in `notes`.
  On a save row they end only on the targets that fail; for "end it,
  then it saves" use a row with no roll that ends it and a `USES` save
  row `after=` it (Quivering Palm).
- **`targets_self=True`** when it goes on its user, whoever is targeted
  ("You gain ...", "you regain ...", a buff on yourself: Second Wind, Rage,
  Patient Defense, Large Form, False Life, See Invisibility). The dialog
  applies it to the source alone and the row says so, so don't write "pick
  yourself as the target" in `notes`. Not for a self-centred area that hits
  others (it has a save or attack against them).
- **`targets`.** `CombatTargets(count, upcast=0)` when the spell says how
  many creatures it may target: Bless `CombatTargets(3, upcast=1)`, Command
  `CombatTargets(1, upcast=1)`, Aid `CombatTargets(3)`. The dialog shows
  "Targets: 4 at level 2" beside the slot box and warns when more are
  targeted. Don't also write "one more target per slot level" in `notes`.
- **A badge's `modifiers`** (`combat_effects.modifiers`): what it does
  while it's on, which the simulator counts: `D20Bonus` (Bless),
  `ArmorClass` (Shield of Faith), `ExtraDamageFrom` (Hunter's Mark, on the
  target), `ExtraDamageOnHit` (Divine Favor, on the caster),
  `ConditionImmunity` (Heroism's Frightened), `Speed(bonus, multiplier,
  set_to)` (Longstrider `bonus=10`, Haste `multiplier=2`, a Speed of 0
  `set_to=0`; every special speed changes with it) and `Size(steps,
  becomes)` (Enlarge `steps=1`, Large Form `becomes=CreatureSize.LARGE`;
  the trigger size gates read the size in use). Never on a rules condition.
  A spell's badge keeps the spell's name even when its rows differ
  (Enlarge/Reduce's two rows both give "Enlarge/Reduce").
  **"The next attack roll"** is `once=True` on its `D20Mode` (of attack
  rolls only: Vicious Mockery's and Sap's Disadvantage on the bearer's
  next roll) or `AttacksAgainst` (Guiding Bolt's Advantage on the next roll
  against it): the badge ends once that roll is made, rolled or typed in.
  "Your next attack roll against that creature" (Vex) adds
  `by_caster=True`: only the creature that gave the badge gets it, or uses
  it up. Its `until` is the "before the end of your next turn".
- **Stat changes** (plan Phase 7). What a lasting spell or feature changes
  on its bearer is a modifier on its badge, never a note: the simulator
  works the stat out from the stored one plus the badges, so it goes back
  by itself when the badge ends. Which modifier:

  | The text says | Modifier | Example |
  |---|---|---|
  | "+N bonus to AC" | `ArmorClass(N)` | Shield of Faith 2, Shield 5, Haste 2 |
  | "your base AC becomes 13 + your Dexterity modifier" | `ArmorClassBase(13, (Ability.DEXTERITY,))` | Mage Armor (counts only when better than the AC it has) |
  | "AC can't be less than N" | `ArmorClassMinimum(N)` | Barkskin 17 |
  | "Resistance to X damage" | `Resistance((DamageType.X, ...))` | Stoneskin, Rage, Protection from Energy and Absorb Elements (a row per type to choose) |
  | "Immunity to X damage" / "Vulnerability" | `DamageImmunity(...)` / `Vulnerability(...)` | Silence's Thunder |
  | "immune to the X condition" | `ConditionImmunity((Condition.X,))` | Heroism's Frightened |
  | "Speed increases by 10 feet" / "doubled" / "is 0" | `Speed(bonus=10)` / `Speed(multiplier=2)` / `Speed(set_to=0)` | Longstrider, Haste, Steady Aim |
  | "size increases by one category" / "becomes Large" | `Size(steps=1)` / `Size(becomes=CreatureSize.LARGE)` | Enlarge/Reduce, Large Form |
  | "Hit Point maximum increases by 5" | `HitPointMaximum("5", upcast="5")` | Aid, Heroes' Feast's `"2d10"` |
  | "move through creatures and objects as if they were Difficult Terrain" / "unaffected by Difficult Terrain" / "a Climb Speed equal to its Speed" / "stand up by spending 5 feet" | `Movement(through_creatures=True, through_objects=True)` / `Movement(ignores_difficult=True)` / `Movement(climbs=True)` / `Movement(stands_up_ft=5)` | Incorporeal forms (Ghost Walk), Freedom of Movement, Spider Climb, Hop Up. The battle map counts it. An always-on feature returns it from `movement()` instead of a badge (Halfling Nimbleness `past_larger=True`; Speedy `ignores_difficult=True, after="Dash"`) |
  | "has Darkvision with a range of 150 feet" / "you see creatures ... that have the Invisible condition" / "can't benefit from the Invisible condition" | `Vision(darkvision_ft=150)` (also `blindsight_ft`, `truesight_ft`) / `Vision(sees_invisible=True)` / `Vision(outlined=True)` | The Darkvision spell, See Invisibility, Faerie Fire. The battle map's sight counts it (who sees whom, and so Invisible's and the dark's Advantage and Disadvantage). A feature's own sense is the sheet's (GrantSense), not a Vision |

  A badge that lasts "until the start of your next turn" says so with
  `until=(TurnEdge.START, TurnOf.SOURCE)` (Shield, Absorb Elements). Write
  a note about a stat only for what no modifier can say, and then say
  what the GM does: a change the simulator can't gate (Shield's "including
  against the triggering attack": take the hit back if it now misses;
  "no damage from Magic Missile"), an area it doesn't track (Spirit
  Guardians' halved Speed), or a stat read as a gate rather than changed
  (Patient Defense's "ends if your Speed is 0", Sleep's "immune to
  Exhaustion"). Shield's `HIT_BY` trigger counts its +5 against the hit
  that triggered it; its note is for a Shield picked by hand after the hit.
  Don't repeat in a note what the modifier already counts
  (Shield of Faith has no note). The owner's own always-on traits (a
  species' Resistance, Unarmored Defense) stay on the sheet, not here.
  `effects.py stats [--campaign X]` lists every note naming AC, a
  defense, Speed, the Hit Point maximum or size, and whether the row's
  badge already has a modifier for it.
- **Turn triggers** are modifiers: `AtTurnStart(effect, whose, when)` and
  `AtTurnEnd(...)` for what the badge does as a turn starts or ends. `effect`
  names a second effect of the same spell with `spends_use=False`, which is
  what happens: Heroism's `AtTurnStart("Heroism: Temporary Hit Points")`
  with that row's `temp_hp=CombatHitPoints(add_modifier=True)` (no dice: the
  modifier alone). `whose=WhoseTurn.ENEMY` is each turn of a creature not on
  the caster's side (Spirit Guardians' `AtTurnEnd("Spirit Guardians:
  damage", WhoseTurn.ENEMY, when="it ends its turn in the Emanation")`).
  The simulator gives Hit Points itself; a row that rolls or deals damage,
  or a trigger with a `when` (where creatures are), is a prompt the GM
  answers. Damage on later turns that isn't tied to a turn (moving through
  Spike Growth) stays a note.
- **A badge that answers a hit** is a `WhenHit(effect, attacks, when)`
  modifier: as a creature hits the bearer with an attack roll of `attacks`
  (`AttackKind.MELEE` by default), the bearer uses `effect`, a
  `spends_use=False` row of the same spell, on the attacker, once the hit's
  damage is dealt. Armor of Agathys: `WhenHit("Armor of Agathys: Cold
  damage")` with that row's `CombatDamage("5", DamageType.COLD,
  upcast="5")`; the slot it was cast with is kept on the badge, so its
  upcast counts. Fire Shield adds `when="it's within 5 feet of you"`, so it
  asks. Never a note "a creature that hits you takes ...". Ending the spell
  with its last Temporary Hit Point is a note.
- **`[]`.** Use it only when the spell has nothing the form could put on a
  creature in a fight (Alarm, Message, Minor Illusion, Thaumaturgy, Disguise
  Self, Speak with Animals, Fog Cloud). The spell is hidden from "All spells"
  but stays in its caster's own list, so casting it still spends the slot.
- **`notes`.** A tuple of short, complete sentences, taken from the text,
  about what the form can't hold: riders, who is affected, extra targets per
  slot level, how the spell ends early. Don't restate what the form already
  shows (the damage, the ability, the condition). When you write the same
  kind of note for a third spell, report it: it is a field the model is
  missing (`Notes/active/combat-effects-plan/design.md`, principle 7).
- **`spends_use=False`** only on a later step of one casting (Ice Knife's
  explosion): that row spends no slot, no action and counts no cast.
- **`uses_per_long_rest=N`** (a named row): a feature's free casting of a
  spell, "once per Long Rest without a spell slot" each (Fey Touched's
  Misty Step and its level 1 spell, Fiendish Legacy's, Magic Initiate's),
  counted under the row's own name, not the feature's uses: `name=f"{spell}
  (Fey Touched)", spell=spell, uses_per_long_rest=1`. It spends no slot;
  with none left the GM casts the spell's own row. A triggered spell's free
  row (Magic Initiate's Shield) is the one asked while it has a use left.
- **`uses_spent=N`**: a use that spends N of its feature's uses, or of its
  parent's for an extension without uses of its own ("expend 2 Focus
  Points": Elemental Burst, an extension of Monk's Focus, says
  `uses_spent=2`; Superior Defense 3, Quivering Palm 4). Never a note "Costs
  2 Focus Points". A row that spends another feature's pool is wired as an
  extension of it (`data.add_feature(Child(), extends=Parent)`), not given a
  field naming that feature.
- **`trigger`** (`combat_effects/triggers.py`, plan Phase 6): when a
  row is used, in place of a "Right after you hit ..." note (a row says
  what, a trigger says when). `CombatTrigger(TriggerEvent.HIT,
  needs_damage=True, largest_target=CreatureSize.LARGE)` is Hill's Tumble's
  "When you hit a Large or smaller creature with an attack roll and deal
  damage to it, you can ...". `optional=True` (the default) is "you can":
  the GM is asked as the hit lands; `optional=False` is "it happens" (a
  monster's rider), applied without asking when every gate is checked and
  nothing is spent. Gates: `attacks` (an `AttackKind`), `largest_target`,
  `needs_damage`, `critical_only`, `once_per_turn`, `reaction`,
  `enemy_only` (the other creature is an enemy of the owner: "you reduce an
  enemy to 0"); what only the GM can judge is a `when` (it always asks). `after="Tree Club"` makes it
  come only after that other row of the same source (`check` refuses one
  naming no row). `HIT`, `MISS` and `HIT_OR_MISS` fire for the attacker; `HIT_BY` (as an
  attack roll hits the owner, before its damage) and `TAKES_DAMAGE` (after
  damage from another creature, against that creature) for the one hit or
  damaged; `WOULD_TAKE_DAMAGE` (as any damage is about to be dealt the
  owner, before Resistance, so a Resistance its row gives counts against
  it) on itself. A row whose action is a Reaction (Shield, Hellish Rebuke, Deflect
  Attacks) isn't offered once the Reaction is used this round or while its
  owner is Incapacitated, and is spent as it's used: `reaction=True` is
  only for a row whose action doesn't say so. Shield: `HIT_BY` on its
  `targets_self` badge with `ArmorClass(5)`; the window rechecks the hit
  against the new AC, so a 20 against AC 18 + 5 misses. Hellish Rebuke:
  `TAKES_DAMAGE, when="you can see it within 60 feet"`. Hit Points at 0
  (6.6): `DROPS_TO_ZERO` is asked as damage would drop the owner to 0,
  before it does, and not when it's killed outright (damage past 0 at
  least its Hit Point maximum); `REDUCES_TO_ZERO` fires for the creature
  that dealt the knockout, against the one knocked out (Dark One's
  Blessing: `optional=False, enemy_only=True` on a `targets_self`,
  `spends_use=False` row with its `temp_hp`, so it's given at once; its
  "someone else reduces an enemy within 10 feet of you" is
  `others_within_ft=10`, counted from the battle map, else asked). `BLOODIED` is asked of the creature
  damage leaves Bloodied (not at 0), on itself: Harvest Undead.
  `ROLLS_INITIATIVE` (6.7) is given or asked once as the fight starts, and
  a row that only heals or `regains` isn't offered when there's nothing to
  get back. `FAILS_SAVE` is asked as a save the dialog rolls fails (not
  one typed in from the table), with `reroll_save`. `USES` comes after
  another row of the same source is picked and applied (`after=` names
  it): Ice Knife's explosion after its shard, hit or miss. A spell's
  later step (`after=` on a spell's row) follows only the casting picked
  in the dialog, never a hit typed in. `aim`: who it goes on,
  `TriggerAim.TARGET` (the other creature of the event), `ANOTHER` (one
  other creature near it the GM picks in the pop-up: Green-Flame Blade's
  leaping fire), `ALSO_OTHERS` (it and those the GM adds: Ice Knife's
  explosion) or `OTHERS` (those the GM picks and not it: a Death Burst);
  any but `TARGET` asks. A monster's Reaction row says
  `action_type=ActionType.REACTION` (Black Mending); `reaction=True` is for
  a row whose action can't say it, and either way the Reaction is spent as
  it's used. `ATTACKS` is asked of everyone else
  in the fight as a creature is about to make an attack roll the dialog or
  a monster's button rolls (not one typed in): Warding Flare,
  `enemy_only=True, when="you can see it within 30 feet of you"`, gives the
  attacker a badge with `D20Mode((D20Test.ATTACK_ROLL,), DISADVANTAGE,
  once=True)`, which the roll then counts and uses up. `CASTS_SPELL` is
  still data.
- **An extension's uses are its parent's**: a row of an extension with no
  uses of its own spends its parent's (Radiance of the Dawn spends Channel
  Divinity). A row that costs nothing (Superior Inspiration, Ever-Ready
  Shot, Persistent Rage's regain) says `spends_use=False`, or it spends the
  very use it gives back.
- **`damage_reduction`** (with a `HIT_BY` or `WOULD_TAKE_DAMAGE` trigger
  only): dice it takes off the hit's damage (`HIT_BY`: "when an attack
  roll hits you", Deflect Attacks' `Dice(1, Die.D10) + DEX + Monk level`)
  or off any damage (`WOULD_TAKE_DAMAGE`: "when you take damage", Stone's
  Endurance's `Dice(1, Die.D12) + CON`), before Resistance. The window
  rolls it as the hit lands or the damage is about to be dealt, and logs
  it. Picked by hand, it takes nothing off (its row's note says so).
- **`drops_to`** (with a `DROPS_TO_ZERO` trigger only, on a `targets_self`
  row): the Hit Points its owner drops to instead of 0, worked out by the
  feature: Relentless Endurance's `1`, Relentless Rage's `2 * level` (with
  its DC 10 Constitution save as the trigger's `when`: the GM rolls it).
  The hit leaves the owner there, so it isn't knocked out (no Unconscious,
  Concentration kept, a Concentration save as usual). Picked by hand for an
  owner already at 0 (asked too late), it brings them back up to that many.
- **`regains`** (on a `targets_self` row): `CombatRegain(feature, up_to,
  count)`, the owner's feature uses it gives back, by the feature's name
  (use the class's `.name`: `MonksFocus().name`). No limits: every
  expended use (Uncanny Metabolism's Focus Points, Persistent Rage's Rage);
  `up_to=2`: until 2 are left (Superior Inspiration; Archdruid's "if you
  have none, one" is `up_to=1`); `count=1`: one use (Ever-Ready Shot).
  Applied, each use comes back with a log line, as a rest's do.
- **`reroll_save`** (with a `FAILS_SAVE` trigger only): the bonus a failed
  save is rerolled with, which the owner must keep (Indomitable's Fighter
  level). The pop-up has a box for the new total rolled at the table.
  Picked by hand it does nothing.
- **`push`.** `CombatPush(feet, up_to=False, toward=False, largest=None)`
  when it moves each target its conditions would land on (a failed save, a
  hit, every target with no roll) straight away from its user: Thunderwave
  `CombatPush(10)`, the Push mastery `CombatPush(10, up_to=True,
  largest=CreatureSize.LARGE)`, a Shove's `CombatPush(5)`; `toward=True`
  for a pull (Thorn Whip). The battle map moves the tokens on Apply (a
  Push move: no movement spent, no Opportunity Attack), so don't also
  write "pushed 10 feet" in `notes`. A push from somewhere else than its
  user (Force Ballista's cannon), a direction of the user's choice (Gust
  of Wind's Line) or one that grows with the slot stays in `notes`.
- **`area`.** `CombatArea(shape, size_ft, ...)` (combat_effects/area.py)
  when the use covers an area on the battle map: Radiance of the Dawn
  `CombatArea(CombatAreaShape.EMANATION, 30)`. A spell says its area once,
  in `SpellRules.area` (the converter drafts it from the text with
  combat_effects/area_text.py: check it); give a row its own `area` only
  where it differs from the spell's. The fields are what the map acts on,
  never the text: `point_within_ft` (when the point isn't at the spell's
  range), `acts` (when a kept area acts: `AreaTiming.ENTERS`, `MOVED_ONTO`,
  `STARTS`, `ENDS`; empty is enters or starts), `move_ft` and `move_action`
  (Moonbeam's 60 feet for an Action), `obscures` (`AreaSight`), and a
  Wall's `ring_ft`, `side_ft`, `blocks`, `cover`, `difficult`.
- **`ignores_cover`**: what it rolls takes no benefit from Half or
  Three-Quarters Cover (Sacred Flame). Don't also say so in `notes`.
- **`reach_ft`, `range_ft`, `long_range_ft`** (an `attack` only): how far
  its attack goes, which the battle map checks (past the reach warned
  about, long range's Disadvantage counted). A melee attack's reach
  (`reach_ft=10`), a ranged one's range ("range 80/320 ft.":
  `range_ft=80, long_range_ft=320`), both for "Melee or Ranged". Melee or
  ranged follows from them (`attack_kind`). Every monster attack gives
  them (a MeleeAttack / RangedAttack's own fields count); a spell's attack
  is still checked against the spell's range, so leave them off a spell's.
- **`gates`** (combat_effects/gates.py): who it works on, and how a
  target's save goes by what the target is. `CombatGates(creature_types=
  (CreatureType.HUMANOID,))` when the text says only creatures of a type
  are affected (Hold Person, Turn Undead, Friends' "succeeds if it isn't a
  Humanoid"): the dialog passes over any other type and logs why. A
  `SaveGate(gives, ...)` per sentence that changes the save (a `save` only):
  `gives` is `ADVANTAGE`, `DISADVANTAGE`, `SUCCEEDS` (the success's outcome,
  no roll), `FAILS`, or `NO_SAVE` (no roll and the failure's outcome:
  "an unwilling creature saves", so a willing one takes it); its tests are
  `creature_types` (Shatter: Construct), `size_at_least` (Ensnaring Strike:
  Large), `immune_to` (Sleep: Exhaustion), `conditions` (held by the
  target), `side` (`GateSide.USERS`: on its user's side, willing;
  `GateSide.OTHER`: one its user is fighting), and `when` for what the GM
  judges ("it doesn't sleep"). Tests in one gate all hold; "or" is two
  gates. The picker row says each gate itself, so don't repeat it in
  `notes`. Not yet: a gate on a repeat save, or by who gave a condition
  ("Charmed by you").
- **`weapon`** (an `attack` with no `attack_bonus`): `WeaponAttack(melee,
  proficient, spellcasting, damage_type)` when the attack is made with "the
  weapon used in the spell's casting" (True Strike, Green-Flame Blade,
  Booming Blade). The picker makes a row per weapon of the caster's that
  fits ("Booming Blade (Shortsword)": `melee=True` leaves out a bow,
  `proficient=True` one it isn't proficient with; an Unarmed Strike never
  fits), with the weapon's attack bonus and damage (`spellcasting=True`:
  the spellcasting modifier instead of Strength or Dexterity), and its hit
  is a weapon attack with that weapon, so Sneak Attack, Divine Favor and
  the weapon's mastery follow it. `damage_type`: "it can be Radiant damage
  or the weapon's normal damage type (your choice)". The extra damage on a
  hit goes in `damage` as `CombatDamage("0", type, cantrip=((5, "1d8"), ...))`
  ("0" before level 5 is left off the row). Don't say the weapon or the
  extra dice in `notes`: the rows say them, and with no weapon known (a
  monster casting) the one row says what to give. A feature's attack with
  one of its owner's weapons takes it too (R187): `unarmed=True` when "a
  weapon or an Unarmed Strike" will do (Retaliation: a row each, the
  Unarmed Strike's no weapon attack), and `just_used=True` for "another
  attack with the same weapon" (Horde Breaker), whose trigger is the
  owner's own attack (`HIT`, `MISS` or `HIT_OR_MISS`, no `after=`): each
  weapon's row comes only after a picked attack with that weapon (a
  spell's made with it too), never after its own, and a `once_per_turn`
  counts the feature once, not each weapon.
- **Not for spells:** `dc`, `attack_bonus` (the caster's), `action_type` and
  `concentration` (the spell's casting time and duration say them), and
  `spell` (for a feature's use that casts one).
