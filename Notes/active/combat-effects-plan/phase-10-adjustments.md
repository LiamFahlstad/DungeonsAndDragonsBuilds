# Adjustments: one feature changing another's effect (Phase 10, 2026-11-28, Decision 26)

Part of the [combat effects plan](README.md).

**Why.** Many features don't do anything of their own in a fight: they
change what another feature, or a spell, does. Mindless Rage makes Rage
give Immunity to Charmed and Frightened; Empowered Evocation adds the
Intelligence modifier to an Evocation spell's damage; Supreme Healing uses
the highest number on healing dice; Roving Aim stops Steady Aim setting
Speed to 0. Until now that was `Feature.adjust_combat_effect(character,
source, effect)`, a hook that saw every row of the character and returned
it changed. The subclass sweep (9.16) showed what was wrong with it:

- **It matched by name** (`if source != "Rage"`), and spells by looking
  themselves up (`SPELL_CLASSES[name].rules.school`), so every hook
  re-did the same matching, and a rename broke it silently.
- **Three hooks repeated the same walk** to find "one damage roll" of a
  spell, each skipping later-turn rows and instances by hand (Empowered
  Evocation, Elemental Affinity, Radiant Soul).
- **It could only add**, to stay order-insensitive. So nothing could take
  away (Roving Aim), set (Supreme Healing's highest numbers; another
  action) or scale with the slot (Disciple of Life's 2 + slot level:
  `upcast` was dice or a number, never both). The sweep left those
  features `None`.
- **Only the picker ran it.** A badge given straight from a card's Use or
  Cast button read the raw `combat_effects()`, so Rage used that way had
  no Mindless Rage immunities.
- **Nothing showed it.** A row changed by a hook didn't say so.

**The design** (`engine/features/combat_adjustments.py`):

- A feature says what it changes as data: `combat_adjustments(character)
  -> tuple[Adjustment, ...]`, each `Adjustment(applies, changes)`.
- **`Applies`** is the selector: `parent` (the feature it's granted onto
  with `extends=`, so a rider needs no name at all), `features` (by
  class), `spells` (`Spells(school, on_list, min_level, max_level,
  with_slot)`), then filters on the row: `deals` (a damage type it deals
  or lets be chosen), `heals`, and `rows` (`CASTING`, the use itself, or
  `ALL`, later turns' rows too).
- **`Change`s** are small frozen dataclasses in three phases, made in a
  fixed order whatever order the features were granted in (the house rule
  for `apply()`): DROP (`DropModifier`, from the source's own effect
  only, so it never takes away another adjustment's addition), SET
  (`MaximizeDice`, `CostsAction`: the same twice is once; two different
  actions keep the first by feature name and say so in a note, rather
  than crash the GM's dialog), ADD (`AddNote`, `AddDamage`,
  `AddToOneDamageRoll`, `AddHealing`, `AddBadgeModifiers`, `AlsoEnds`), by
  the adjusting feature's name.
- **`EffectSource`** says where a row comes from: its feature (an
  extension's own), the spell it casts (a spell's row or a feature's
  `spell=` row), and whether with a slot. The caller builds it, so the
  model never looks a spell up by name.
- **One way in**: `adjusted(sheet, source, effect) -> Adjusted(effect,
  by)`. The picker's spell rows, feature rows, extension rows and triggered
  rows (they're built from those) and the Use/Cast buttons' badges
  (`adjusted_effects`) all go through it. The row's tooltip ends "Changed
  by Empowered Evocation."
- **Amounts**: `upcast` may be dice and a number ("2d8 + 1"), and
  `with_dice` adds both per slot level, so Disciple of Life's Cure Wounds
  is "2d8 + 3" with "2d8 + 1" more per slot level; amounts are summed by
  parsing them (`_plus`), never by appending text.
- `effects.py check` checks each party feature's adjustments build,
  and that one applying to its parent is granted as an extension.

**Built (R180, 2026-11-28).** The six hooks are adjustments now (Combat
Inspiration, Mindless Rage, Empowered Evocation, Elemental Affinity,
Arcane Charge, Radiant Soul) and `adjust_combat_effect` is gone. Newly
described with it: Disciple of Life, Supreme Healing, and Infiltration
Expertise's Roving Aim. Tests: `tests/combat/fight/picker/test_combat_adjustments.py`.

**Second pass (R181, 2026-11-28, Decision 27).** A review of R180 against
"no hacky solutions" found four places where the code, not the model,
kept a rule, or where the model couldn't say what the waiting features
need:

- **SET conflicts were a special case.** `_settle_sets` knew `CostsAction`
  by name, though the docstring promised each change says how two of its
  kind combine. Now `Change.conflicts(other)` (default: never) and
  `Change.describe()` ("a Bonus Action", "take no action") are each
  change's own, and `_settle_sets` keeps the first by feature name of any
  that conflict and notes the rest without knowing a change class. A new
  SET change (`AreaAtLeast`) needs nothing in `adjusted`.
- **Order-independence leaned on the sort.** Within ADD,
  `AddToOneDamageRoll` read the running row, so a part another feature's
  `AddDamage` made could take Elemental Affinity's bonus, or not,
  depending on which feature's name sorts first (a Fire part added to
  Lightning Bolt). Now every change gets `AdjustContext.before`, the row
  as its phase found it, and decides from that: "one damage roll" is one
  of the row's own. Changes that only append commute anyway; the sort by
  name is left only to make notes come out in the same order.
- **Changes could only edit the row in place.** Fleet Step, Overchannel,
  Spell Breaker and Dragon Companion each give a *choice* of another way
  to use the source. Now `Adjustment(applies, changes, variant="Fleet
  Step")` keeps the row and adds "<row> (Fleet Step)" after it:
  - built from the source's row with every in-place change and the
    variant's own, made together in the one DROP/SET/ADD order (so
    Overchannel's maximized dice would come after Empowered Evocation's
    Intelligence, as with any SET before ADD);
  - it spends what its row spends (uses are worked out before adjusting;
    no change touches them), and is counted under the row's own name;
  - variants don't combine with each other (no Fleet Step + another
    variant row);
  - a card's Use or Cast button gives the row itself, never a variant
    (`adjusted_effects`); the picker lists `Adjusted.rows`;
  - when to use one: the text offers a choice at use time ("you can
    also ...", "you can modify it so ..."); a change in place is for
    what always applies ("whenever you cast ...").
  A separate `Variant` class was rejected: it would have the same
  `applies`, `changes` and checks, and every feature would return two
  kinds.
- **"No action" and "no Concentration" couldn't be said.** A row's
  `action_type=None` already means "the source's", and `concentration`
  could only add (`effect.concentration or spell's`). Now
  `ActionType.NO_ACTION` is an action of its own (none at all: part of
  another), and `CombatEffect.concentration` is `None` (the source's: the
  spell's own), `True` or `False` (a feature that casts the spell without
  it), read through `CombatEffect.holds_concentration(source)`. Old fight
  logs wrote `"concentration": false` on every effect (asdict); only
  monster rows are read back from them, and a monster row's source
  Concentration is False too, so they read the same.
- The picker's `_casting` (a feature row over the spell it casts, its set
  fields winning) is model logic, so it's `CombatEffect.over(base)` now;
  that, and the tooltip line moving to `Adjusted.changed_by`, brings
  `effect_options.py` back under its line cap (2060 of 2072; R180 left it
  at 2075).

Not done, on purpose: a `Concentration(holds, duration)` change. No
feature can be fully described with it yet (Decision 25): Dragon
Companion's variant waits for Summon Dragon (9.9), and War God's
Blessing, which only needs its own rows' `concentration=False`, waits
for Spiritual Weapon's later attacks to be held by its 1-minute badge
instead of by Concentration (R178 holds them by Concentration). A known
wrinkle: `Rows.CASTING` reads `spends_use`, which also marks a free use
of the source itself (Step of the Wind's Dash without a Focus Point), so
Fleet Step applies to `Rows.ALL`. Split "is the use itself" from "spends
a use" if a third feature trips on it.

**Which mechanism**, for a feature that builds on another (the
`combat-effects` skill has the same table):

| The feature's text | Written as |
|---|---|
| A use of its own | its `combat_effects()` rows |
| Another way to spend its parent's uses (Radiance of the Dawn) | its rows, granted with `extends=` |
| Always changes how its parent works (Mindless Rage) | `Adjustment(PARENT, ...)`, `[]` rows |
| Always changes other features' or spells' rows (Empowered Evocation) | `Adjustment(Applies(features=/spells=), ...)` |
| Offers another way to use them (Fleet Step, Overchannel) | an `Adjustment` with `variant=` |
| Changes stats while a badge is on | the badge's `modifiers`; on another source's badge, `AddBadgeModifiers` |
| Always-on stats or movement | `movement()`, always-on modifiers (9.2) |
| Happens as something else happens (a hit, a failed save) | a row with a `trigger` (Phase 6) |

**Not built yet: the changes the sweep needs next**, each a small `Change`
once a feature needs it:

| Rank | Change | Features waiting | Why it isn't an existing change |
|---|---|---|---|
| 5 | A variant that spends its adjusting feature's own resource | Overchannel (`MaximizeDice(damage=True)` as a variant of a level 1-5 Wizard spell; its growing Necrotic self-damage, 9.12) | A variant spends what its row spends (R181); Overchannel's cost is its own and grows |
| 5 | A casting without Concentration, as a change (`Concentration(holds, duration_seconds)`) | Dragon Companion (a variant of Summon Dragon lasting 1 minute; waits for 9.9) | The field is built (R181: `concentration=False`); the change waits for a feature it would fully describe. War God's Blessing needs only the field, and waits for Spiritual Weapon's later attacks to be held by its badge (9.17) |
| 5 | A condition added to another feature's row (`AddConditions`) | Physician's Touch on Hand of Harm (also Poisoned until the end of your next turn); its Hand of Healing half (a variant per condition, `AlsoEnds`) is writable already | No change adds a condition; the feature can't be half described |
| 4 | An area made larger (`AreaAtLeast(feet)`, combining by the larger) | Aquatic Affinity on Wrath of the Sea (5 to 10 feet; R182 reads it from the Druid level meanwhile) | Wrath of the Sea is described (R182); the change waits for a second feature that needs it |
| 4 | Badge modifiers on a parent with no rows yet | Full of Stars, Twinkling Constellations | `AddBadgeModifiers` is ready; Starry Form waits for 9.12 (Stormborn is done, R182, on Wrath of the Sea's badge) |
| 4 | Nothing new: a `CostsAction(BONUS_ACTION)` variant of Dispel Magic | Spell Breaker | Waits for Dispel Magic to be described (adjustments don't reach text-read spell rows) and for its Proficiency Bonus on the ability check |
| 3 | Reaching weapon rows | Dazzling Footwork's Bardic Damage (DI-125), magic weapons' riders (9.8) | Adjustments reach spell and feature rows only; a weapon row has no `EffectSource` yet |
