# Structured MonsterAbility subclasses

The `engine/creatures/monster_abilities/` package holds `MonsterAbility` (free text: `name`, `description`) and structured subclasses that *generate* the standard 5e stat-block sentence from typed fields. The combat UI and the balance tools read those fields (attack bonus, DC, dice), which they can't do reliably from free text.

## Get the current list from the code, not from memory

```bash
python .claude/skills/monster-stat-blocks/abilities.py                    # every subclass
python .claude/skills/monster-stat-blocks/abilities.py MeleeAttack Pounce # just these
```

For each subclass this prints its fields with defaults, the options every ability takes, whether `name` is written by the class, its docstring, and the exact text it generates. It reads the module itself, so it is always current. An earlier hand-copied reference here silently went stale: it missed seven subclasses and the second damage type on attacks.

## Rules the code doesn't tell you

- **Never pass `description=`** to a subclass; the class always writes it from its fields. A subclass's arguments are keyword-only.
- **Derived name** (the script marks it): don't pass `name=`. Pass `creature_name=` (the monster's lowercase self-reference, e.g. `"aboleth"`, `"young gold dragon"`) and any `name_suffix=` / `per_day=` the name is built from (`LegendaryResistance` and `Rampage` build their "(3/Day)" from the `per_day` the combat UI counts, so it's written once). A field the class writes itself (an attack's or save's `combat_effects`, `Regeneration`'s `at_turn_start`, `NamedAttackAction`'s `uses_ability`) is a TypeError when passed, and pyright flags it. To change an ability, use `dataclasses.replace(ability, hp=10)`: it writes those fields again.
- **Free name** (attacks, `SavingThrowEffect`, `CastSpellLegendaryAction`, `NamedAttackAction`): pass the flavour name (`"Bite"`, `"Chain Lash (Costs 1 Action)"`).
- **A proper-name monster** whose text omits "The" ("Garron makes two..."): set `use_article=False` where the class has it (`Multiattack`, `NamedAttackAction`) and pass the exact display name as `creature_name`.
- **An attack's damage is `damage=`**, one `CombatDamage` per damage type, as its attack row has it: `damage=(CombatDamage("2d8 + 5", DamageType.PIERCING), CombatDamage("1d8", DamageType.FIRE))` writes "14 (2d8 + 5) Piercing damage plus 4 (1d8) Fire damage". It is required, and each needs its `damage_type`. A `SavingThrowEffect`'s `damage=` is the same, for what a failure deals (optional: leave it out for a condition-only save); `half_on_success=True` writes "Success: Half damage." ("Half damage only." when `failure_effect` says more), so don't also write it in `success_effect`. A damage type to choose, or damage written as prose, isn't a clean fit: keep a plain `MonsterAbility`.
- **Never pass `combat_effects=`** to an attack (`MeleeAttack`, `RangedAttack`, `MeleeOrRangedAttack`, all `AttackAbility`) or a `SavingThrowEffect`: its row is built from its fields (see below).
- **Free text that names a DC** but doesn't fit `SavingThrowEffect`: a plain `MonsterAbility` whose `combat_effects` has the save with its `dc` (the More Info dialog's save-chance table and the picker read it there, never from the text). A casting ability's DC is the stat block's `spell_save_dc`.

## When to use a subclass (writing or converting)

**Only on a clean match.** The subclass must reproduce the original text *exactly*, whitespace included. Leftover rider text is allowed only in a field built for it (`additional_ruling`, `extra_ruling`, `exception_note`, `name_suffix`, `attack_bonus_note`). Otherwise keep a plain `MonsterAbility`; don't force a lossy fit.

Signals, matched against `name` and `description`:

| Text | Subclass |
|---|---|
| `Melee Attack Roll: +N, reach X ft. Hit: ...` | `MeleeAttack` |
| `Ranged Attack Roll: +N, range X ft. Hit: ...` | `RangedAttack` |
| `Melee or Ranged Attack Roll: +N, reach X ft. or range Y ft. Hit: ...` | `MeleeOrRangedAttack` |
| `<Ability> Saving Throw: DC N, ... Failure: ...` | `SavingThrowEffect` (condition-only failures use `failure_effect` with no `damage`) |
| `The <creature> makes ...` under the name Multiattack | `Multiattack`, with `attacks=(AttackSet(2, ("Rend",)),)`, which its text is written from; `attacks_text` only for attacks no `AttackSet` fits ("two Claw attacks and uses Roar"). Other verbs ("uses Eye Rays twice") stay plain. A plain `MonsterAbility` whose attacks fit takes `attacks=` too: the simulator plays them |
| `The <creature> makes one X attack.` under its own action name | `NamedAttackAction` |
| `The <creature> uses Spellcasting to cast X. ... until the start of its next turn.` | `CastSpellLegendaryAction` |
| Magic Resistance, Legendary Resistance (N/Day), Regeneration, Pack Tactics, Amphibious, Water Breathing, Sunlight Sensitivity, Rampage, Nimble Escape, Spider Climb, Illumination, Siege Monster, Pounce, Web Walker, Flyby, Primal Bond, Swarm (Tiny creatures) | the subclass of that name (Swarm is `TinySwarm`). Check that its generated text matches |

**After converting, verify** that the rendered text equals the original, in one batched check at the end:

```bash
python -c "
from content.monsters.cr_<tier>.<module> import <MonsterClassName>
m = <MonsterClassName>()
for ab in m.traits + m.actions + m.bonus_actions + m.reactions + m.legendary_actions:
    print(repr(ab.name), '->', repr(ab.description))
"
```

Imports: add the subclasses to the `from engine.creatures.monster_abilities import (...)` block (alphabetical). Before you remove `MonsterAbility` from it, grep the file to confirm no entry still uses the plain class.

## What the combat UI does with an ability (`combat_effects`)

The combat UI never reads an ability's text (Notes/active/explicit-attributes-plan.md, Phase 4.3). Its Custom Effect dialog and the turn column's buttons fill in from fields:
- **Attacks, saves, damage, conditions, Hit Points, areas:** `combat_effects`, one `CombatEffect` (`combat_effects/combat_effect.py`, the model features and spells use) per way to use it. The first is its attack or save; then come the rows applied as it hits, one per condition its hit gives in a sentence of its own (`trigger=CombatTrigger(TriggerEvent.HIT, optional=False, after="Tree Club")`, `spends_use=False`) and one for a save its hit forces.
- **Spells it casts:** `casts=` (below), at the stat block's spell save DC.
- **Another action it makes or uses:** `uses_ability=` (below).

**Every action, bonus action, reaction and legendary action whose text has an attack, save, damage, condition or Hit Points needs `combat_effects`**: `tests/content/monsters/test_effect_text.py` fails otherwise. It also fails for an attack whose effect's reach and range (`CombatEffect.reach_ft`, `range_ft`, `long_range_ft`) aren't its text's.

Who writes them: `generate_monsters.py` reads them from the standard stat-block sentences ("Melee Attack Roll: +5 ... Hit: 7 (1d8 + 3) Slashing damage"; `combat/fight/monster_effect_text.py`). A structured subclass builds them from its fields. A hand-written stat block sets them by hand, also where the text says more than that reader understands (an old-style "must succeed on a DC 11 Wisdom saving throw or ...", healing from a pool, a badge, a condition the text only gives sometimes) and for an ability with several uses (a cleric's Life Domain Magic: Cure Wounds, Bless, ...).

**A structured attack builds its own** (Notes/done/monster-ability-effects-plan.md): its attack row (attack bonus, damage, reach and range) comes from its fields, and you add only what they can't say:
- `hit_conditions=(CombatCondition(Condition.PRONE),)`: a condition its hit gives, on the attack row itself;
- `hit_notes=("Also: ...",)`: the attack row's notes, for a rider the picker can't apply;
- `extra_effects=(CombatEffect(...),)`: rows after it, such as a condition or save its hit brings (`trigger=CombatTrigger(TriggerEvent.HIT, optional=False, after="Bite", largest_target=CreatureSize.MEDIUM)`, `spends_use=False`) or a variant of the attack (Harald's "Clanbreaker Axe (Vessel active)").

The draft below shows what the reader makes of the text: its first row's `conditions` and `notes` go in `hit_conditions` / `hit_notes`, and the rows after it go in `extra_effects`.

**A `SavingThrowEffect` builds its own** the same way: its save row (ability, DC, damage, half on a success) comes from its fields; `dc=None` writes a summon's "DC equals your spell save DC" and leaves the row's `dc` to its source. Add `failure_conditions=` (the conditions a failure gives), `save_notes=`, `area=CombatArea(...)` and `repeat_save=` as the draft's row has them.

Any other ability writes its `combat_effects` itself. Draft them from the text, then check and fix the draft by hand:

```bash
python -m tools.monsters.draft_monster_effects "Bite" "Melee Attack Roll: +5, reach 5 ft. Hit: 7 (1d8 + 3) Piercing damage."
```

A hand-written one says what the text means where the reader can't:

```python
MonsterAbility(
    name="Compelled Duel (1/Day)",
    description="The paladin challenges one creature ... must succeed on a DC 11 Wisdom saving throw or ...",
    combat_effects=(
        CombatEffect(
            roll=EffectRoll.SAVE, save_ability=Ability.WISDOM, dc=11,
            conditions=(CombatCondition("Compelled Duel", duration_seconds=60),),
            concentration=True,
            notes=("It has Disadvantage on attack rolls against creatures other than the paladin ...",),
        ),
    ),
)
```

- **Fix the draft by hand** (in a hand-maintained file only) for: old-style prose ("must succeed on a DC 11 Wisdom saving throw or", which the reader misses); healing from a pool (`healing=CombatHitPoints()`, with no dice, lets the GM type the amount); a badge that isn't a rules condition; a condition the text gives only sometimes ("if it had Advantage": a `CombatTrigger(..., when="it had Advantage")` row, not the attack's own condition); and an ability with several uses (a cleric's Life Domain Magic gets one `CombatEffect` per use, each with a `name=`). Examples are the Time Loop PR monsters: `HumanPaladinOfDevotion`, `DwarfLifeCleric`, `MirelleTheGildedKnight` and `MiraPrincessOfTheLoop`, and the summons in `content/` (Steel Defender, Primal Companion), whose numbers follow their owner (`dice_plus("1d8", 2 + intelligence_modifier)`).
- **An attack's effect says how far it goes:** `reach_ft=10` for "reach 10 ft.", `range_ft=80, long_range_ft=320` for "range 80/320 ft.", both for "Melee or Ranged". The battle map checks reach and range, and opportunity attacks use the longest reach, from these fields only, never from the text. A structured attack's attack row has its own `reach_ft` / `range_ft`. The draft writes them; `tests/content/monsters/test_effect_text.py::test_every_attack_says_how_far_it_goes` fails when one is missing or differs from the text.
- **A trait is listed only once it has `combat_effects`** (a Divine Smite that's used, not a Pack Tactics that just is). A `SavingThrowEffect` trait always has its save row (a Troglodyte's Stench, rolled as a creature starts its turn in it).
- **Never write them by hand in a generated `monsters.py`**: `generate_monsters.py` writes them from the text, and the test holds each to what its text says.
- **Costs, casts and uses are fields; the name is shown.** A recharge, uses per day and a legendary action's cost stay in the name for display ("Fire Breath (Recharge 5-6)"), but the combat UI spends `recharge=5`, `per_day=2` and `legendary_cost=2` on the ability. Likewise `at_turn_start=` (a trait's sentence saying what it does at the start of the monster's turn, which the turn column reminds of), `casts=(MonsterCast("Fear"),)` (`MonsterCast(spell, level=None, per_day=None)`, the spell's name as the spell list has it), and `uses_ability="Rend"` (the other ability whose use this is, as in "makes one Rend attack"; add `moves_first=True` for "moves up to half its Speed, and"). Write only the ones the name or text gives, after `description=` / `combat_effects=` (an attack's `hit_*` / `extra_effects`); `generate_monsters.py` emits them, and `tests/content/monsters/test_ability_text.py` fails when the fields and the text disagree. The stat-block section is the action.
- **It doesn't change the balance score.** `monster_score.py` doesn't read `combat_effects`, but check the score anyway if you also changed the text.
- **Check it** by running `./run_tests.sh -q tests/combat/fight/picker/test_monster_combat_effects.py tests/content/monsters/test_effect_text.py`.

## Adding a new subclass

Add one only for a pattern with 3+ real occurrences that no subclass covers, or when the user asks. A one-off is simpler as plain text. (Frightful Presence was checked and rejected: its real stat blocks split across two inconsistent phrasings with fewer than 3 occurrences each. Re-check before proposing it again.)

```python
@dataclass(kw_only=True, repr=False)
class NewPattern(MonsterAbility):
    """The sentence it writes, with X for the creature, and when it fits."""

    creature_name: str = "creature"
    # ...whatever varies between instances...
    # Written by the class, not passed in:
    name: str = field(init=False, default="New Pattern")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = f"{subject(self.creature_name)} ..."
```

- Every ability is a dataclass, so `dataclasses.replace`, `==` and `dataclasses.fields` work on it with no code of its own. Pass `repr=False` so it keeps `MonsterAbility`'s short repr; `tests/combat/fight/picker/test_monster_combat_effects.py` checks that, and that `replace` makes it again.
- Declare its arguments as fields. It also takes the options every ability takes (`recharge=`, `per_day=`, `combat_effects=`, ...), which it inherits.
- Declare each field it writes from the others as `field(init=False)`, under the "Written by the class, not passed in" comment: `name` and `description`, and any option it works out itself (`combat_effects` for a roll, `at_turn_start` for a trait whose text is its reminder, `uses_ability` for "makes one X attack"). Set them in `__post_init__`, where every field is already set. pyright asks for a `default=` on one that overrides a field with a default (`field(init=False, default="")`). A caller can't pass a written field, and `replace` writes it again.
- Place it at the end of the package module it belongs to (`traits.py` for a passive trait, `actions.py` for an action, bonus or legendary action, `attacks.py` / `saving_throws.py` for a roll), add it to the imports and `__all__` in the package's `__init__.py`, and give it a docstring that says when it fits. `abilities.py` shows the docstring to every future user.
- Derive `name` only when it is always the same templated text. Take `name` as an argument when it varies per monster (like an attack's name).
- Write phrases with the functions in `stat_block_text.py` (`dice_with_average` for "7 (1d10 + 2)", `damage_text`, `range_text`, `signed`, `subject`) and `utils/wording.py` (`joined`, `and_list`, `a_or_an`, `if_clause`, `plural`, `name_with_note`) instead of new f-string patterns.
- Then convert the monsters that motivated it, and verify as above.
