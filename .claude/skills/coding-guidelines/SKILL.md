---
name: coding-guidelines
description: This repo's coding guidelines - the clean-code principles P1-P16 every Python change follows (standard tools over home-made machinery, one fact one field, one value one shape, named value objects over tuples and dicts, rules the type checker can see, no construction-order traps, text built from values, fail loudly at the boundary, a hierarchy that says what is shared, small modules, docstrings that say what and when, simple over clever, one rule one place, layers that point down, rules as fields not parsed text, readers that don't change state), the signals to grep for, how to change existing code safely (behaviour kept, moves apart from design apart from fixes, callers found by pattern, import paths, logs, generated files), the standard for tests (expected values from the rules, strict xfail for a bug) and the repo's conventions (rules/numbers.py constants, order-independent apply(), module names, typecheck and format). Use before writing or changing any Python code or test here, when designing a class, data shape or module, when reviewing a change or hunting code smells, when planning a cleanup or refactor, and whenever someone asks "is this clean?", "how should I structure this?", "how should I test this?" or "what are the coding rules?".
---

# Coding guidelines

These are the rules for all code in this repo, written by every agent and the main session. The user (2026-12-07): "Rather have readable, clean, well designed, maintainable, understandable code that requires refactoring and more code rather than having hacky, weird, difficult to understand code."

**The measure:** can a newcomer read a module top to bottom, understand it, and change it without tripping over something hidden? Fewer lines is not the goal. More code is fine when it is plainer. Where two principles pull against each other, **readable beats short** and **standard beats clever**.

The examples come from the `engine/creatures/monster_abilities/` cleanup ([its plan](../../../Notes/done/monster-abilities-cleanup-plan.md)) and the `combat/` cleanup ([its plan](../../../Notes/done/combat-clean-code-plan.md)), where these principles were worked out.

## How they apply

- **New and changed code follows them.** Old code that breaks one is not precedent: don't copy its pattern into new code.
- **Don't widen your change to clean up the neighbourhood.** A problem outside your task's files goes into the code-smells log (`code-smells` skill, `smells.py add`), naming the principle it breaks. Whole-area cleanups are planned and done in steps, as [combat-clean-code-plan.md](../../../Notes/done/combat-clean-code-plan.md) does for `combat/`.
- **Don't add a new smell** to get your task done: use the declared attribute, annotate the parameter, convert the value where it enters.
- **A principle that proves wrong or incomplete** is revised here, in the same change as the code that showed it, with the reason in the commit. Agents propose the change in their report's **Lessons**; the main session makes it.
- Below the principles: the **Signals** to grep for, **Changing existing code safely**, the standard for **Tests**, and the **Repo conventions** that are about this codebase rather than clean code in general.

## Principles

### P1. Standard tools over home-made machinery

If the language or a well-known library already does it, use that. Don't rebuild it with reflection or conventions: program logic never inspects our own types (no `getattr`/`hasattr` on them, no `vars()` walks, no MRO or module-path sniffing), because a rule found by reflection is one nobody can see or check (P5).
- *Smell:* `inspect.signature`, `typing.get_type_hints`, `vars(self)`, `__dict__`, a hand-written `__eq__`/`__repr__`/`__hash__` that a dataclass would generate, `raise NotImplementedError` standing in for `abc`.
- *Treatment:* dataclasses (or attrs), `dataclasses.replace`, `dataclasses.fields`, `abc.ABC` with `@abstractmethod`, `enum`. Use what the package already uses (attrs in `engine/` and `combat_effects/`, mostly dataclasses in `combat/`); don't convert existing types only for consistency.
- *Example:* `ability_arguments()` read every `__init__` signature to build `replace()`, `==` and `repr`. Making every monster ability a dataclass deleted it.

### P2. One fact, one field

A value lives in one place. If it can be worked out from other fields, it is worked out, never stored as a second argument that can disagree.
- *Smell:* two fields that must agree (`uses` and `per_day`); a caller who has to repeat a value; a value set after `super().__init__` that a copy or `replace()` keeps stale.
- *Treatment:* a derived field (`field(init=False)` set in `__post_init__`) or a property. Never an argument.
- *Example:* `LegendaryResistance` and `Rampage` build their "(3/Day)" from the one `per_day`.

### P3. One value, one shape

A field or parameter has one type. "Sometimes a number, sometimes prose" or "an object here, a dict there" is two fields, or one type that covers both cases by name.
- *Smell:* `int | str`, `bool | RepeatSave`, an object-or-log-dict, an enum-or-text, `isinstance` checks that branch on which shape arrived, an amount kept as text and split later.
- *Treatment:* one type; `Optional[X]` with a stated meaning for None; or a small type naming each case. Convert where the value enters (a field converter, `Dice.parse`), so everything past that point sees one shape.
- *Example:* `SavingThrowEffect.dc: int | str` became `Optional[int]`, where None means "the source's spell save DC".

### P4. Name it: value objects over bare tuples and dicts

When several values travel together, they get a type with named fields. A function returns one thing: two results get a small record with named fields.
- *Smell:* `tuple[int | None, int | None, int | None]` read as `x[0]`; `dict[str, Any]` with known keys; a function returning a tuple that callers unpack by position.
- *Treatment:* a frozen dataclass (`AttackDistances(reach_ft, range_ft, long_range_ft)`), or a TypedDict where the dict has to stay (logs, JSON).
- *Example:* `AttackDistances` in `engine/creatures/monster_abilities/attacks.py`.

### P5. Let the type checker see the rules

A rule the code relies on is one pyright can check, not one held up by a comment, a naming convention or a test alone.
- *Smell:* `# pyright: ignore`, `# type: ignore`, `cast(...)`, a parameter typed `object` or `Any`, a `getattr`/`hasattr` with a literal name, a convention ("keep each argument as an attribute of the same name") that only a test enforces, a TypeError you only get at runtime.
- *Treatment:* types that make the wrong call a type error: `field(init=False)` for what a caller mustn't pass, abstract methods for what a subclass must provide, an `Enum` for a closed set the code chooses between (never a string compared in several places, nor a `Literal` plus a tuple of its values; `Literal` only where the text itself is the interface, such as a JSON key or a value an external API takes), precise parameter types, the declared attribute instead of a probe.
- *Example:* four `# pyright: ignore[reportCallIssue]` lines went away once the derived options were `init=False` fields.

### P6. No construction-order traps

An object is complete before anything reads it. A base class never calls an overridable method while the subclass is still half built.
- *Smell:* "set this before calling `super().__init__`" in a docstring; hooks called from a base `__init__`; attributes mutated after `super().__init__` to patch up what the base computed.
- *Treatment:* compute in `__post_init__` (every field is set by then), or pass the values in explicitly. Better still, a property that is always current.
- *Example:* `AttackAbility.__init__` called `_roll_text()`/`_distances()` mid-construction. Now `__post_init__` reads an abstract `distances` property.

### P7. Build text from values; never glue fragments

Text is written in one place from typed values, with helpers named for what they write. A fragment never carries punctuation or spacing for its neighbour.
- *Smell:* a field that "has to start with a space"; `f" {x}" if x else ""` repeated; `"+" + str(n)` (which gives "+-1"); `str.replace` to patch text the code itself wrote; parsing back text the code generated.
- *Treatment:* a module of small pure text functions with a docstring example each (`utils/wording.py`: `joined`, `and_list`, `a_or_an`, `if_clause`, `plural`, `name_with_note`; stat blocks' `stat_block_text.py`: `signed`, `dice_with_average`); list the parts and join them.
- *Example:* `engine/creatures/monster_abilities/stat_block_text.py`.

### P8. Fail loudly at the boundary

Invalid input is rejected where it enters, with a message naming what is wrong. Nothing silently fixes it up or swallows the error.
- *Smell:* `x or default` that hides a None the caller shouldn't pass; `except Exception: pass`; a fallback that quietly picks a value; `.get(key, default)` on a key the record always has; checks scattered across the code that use the value.
- *Treatment:* validate in the constructor or at the entry point; raise `ValueError`/`TypeError` naming the thing; narrow `except` clauses; read required keys with `[]`.
- *Example:* `LegendaryResistance(per_day=None)` raises instead of quietly becoming 1. An attack with no damage raises, naming the attack.

### P9. A class hierarchy that says what is shared

Shared fields and behaviour live once, in a base that can't be built by accident. Code tests against the base, never against a list of subclasses. Each subclass says what is its own, so adding a case is one class, not edits in several chains that must agree.
- *Smell:* the same 7 parameters written out in 4 classes; "never build this base itself" in a docstring; `isinstance(x, (A, B, C))` where A, B and C share a base; several `isinstance` chains over the same classes; the same override hand-written in many subclasses.
- *Treatment:* an abstract base (`ABC`) holding the shared fields and declaring what each subclass answers; subclasses that add only what differs; `isinstance(x, Base)`; one generic method on the base instead of N overrides.
- *Example:* `AttackAbility` declares the attack fields once, and each attack class is its roll type and its distances. In `combat/lasting_effects/outcomes.py`, each outcome record says whose trigger rows it fires, replacing three chains.

### P10. Small modules, grouped by what things are

A module holds one kind of thing, and its imports point one way. Loose helpers move next to their callers' shared concept (or into a module of their own), not between unrelated classes.
- *Smell:* one file mixing a base class, reflection, text helpers and several families of subclasses; private (`_name`) helpers imported across modules; a function-level import that dodges an import cycle.
- *Treatment:* a module per family; pure helpers in their own module; a private name another module needs becomes public under a name for what it gives. A package's `__init__.py` holds only its docstring: importers name the module a thing lives in, so importing one module never imports its whole package (a re-export also turns two sibling packages that use each other's modules into an import cycle).
- *Example:* `MonsterAbilities.py` (968 lines) became a package of 7 modules. `combat/lasting_effects/modifiers.py` (1,089 lines) became seven modules by job.

### P11. Docstrings and comments say what, when and why, not history

A docstring says what the thing is, when to use it (and when not), and the arguments that aren't obvious. A comment says why, not what the next line does. History, plan step numbers, issue ids and "in the current corpus" claims go in commits and plans.
- *Smell:* "plan step 9.5", "DI-081", "Phase 4.3", "for now" in a docstring; a 38-line class docstring; a docstring that describes code that has moved; a comment that restates the code.
- *Treatment:* a sentence or two, plus an example; background moves to the skill doc or the plan.

### P12. Simple over clever, explicit over implicit

No dynamic class factories, no metaprogramming, no dense one-liners to decode. Repeating a few plain lines is better than a trick that hides them. Repeating a *rule* is not: see P13. The best fix is a design in which the repetition never arises (P9).
- *Smell:* a chained assignment that also mutates a dict; a comprehension doing three jobs; `next(x for x in ... if ...)` or a nested comprehension where a loop would read plainly; behaviour that depends on a Python quirk; a function over ~60 lines doing several jobs; nesting over 3 levels; names that don't say what a thing is (`data`, `tmp`, `x2`); a flag argument that switches behaviour.
- *Treatment:* plain statements, one job each; a loop with a condition written as a loop; a named helper; one function per job.
- *Example:* `per_day = options["per_day"] = options.get("per_day") or 1` became a redeclared field and one check.

### P13. One rule, one place

A rule of the game or of the code is written once, and everything that needs it calls that one place. There is one way to do each thing: one way to grant, to record a bonus, to read a value.
- *Smell:* the same check in two modules (losing Dodge, an ability modifier); two helpers that do the same job under different names; a second way to grant something beside the builder's.
- *Treatment:* one function or method, in the lowest layer that needs it; the copies call it.
- *Example:* `ability_modifier_of` lives once, in `combat/lasting_effects/ability_scores.py`, and the AC rules and the UI call it (CS-059). One `counted_once` collector in `combat/lasting_effects/modifiers.py` replaced three.

### P14. Layers point down; describe apart from render

Every module belongs to a layer, and imports only point down (`tests/codebase/test_layering.py`). Data and rules describe; presentation renders.
- *Smell:* content importing `Combat`; a Qt import in `combat/fight/`, `combat/lasting_effects/` or `combat/arena/`; HTML or widget code inside a feature; a view refresh that changes the fight; a `TYPE_CHECKING` block hiding an upward import.
- *Treatment:* move the code to its layer; the lower layer owns the interface (a Protocol such as `engine/character/view.py`'s `CharacterView`) and the higher one implements it; rules return results and the UI draws them.
- *Example:* `combat/lasting_effects/` and `combat/arena/` are Qt-free and imported by the UI, never the other way round. The counter-example: `_refresh_views` lands whoever falls (`_land_fallers`), so drawing the views changes the fight.

### P15. Rules are fields, not parsed text

A rule the code acts on is a typed field. Text is parsed at most once, where it enters: content as written, a log or JSON file, what the GM types, a scraper or generator, where a person or a golden test reviews the result. Past that point nobody parses it. Amounts are `Dice`. (P3 is about one type per value and P7 about writing text; this is about reading it.)
- *Smell:* a regex or `in` test on rules text at runtime; splitting on `"d"` or `" + "`; a `when` string compared against known phrases.
- *Treatment:* a field on the content object, filled by the author or the generator; `Dice.parse` or a field converter at the boundary; `str(dice)` only for display.
- *Example:* `CombatDamage("2d6 + 3", ...)` turns its text into a `Dice` as it is built (`converter=Dice.coerce`). Sight is a `SightGate` field (`combat_effects/modifiers.py`), not matched `when` text.

### P16. Readers don't change state; values don't change

A function that reads doesn't change what it read, and doesn't hand back live state for its caller to change. Value objects are frozen.
- *Smell:* a getter that returns the stored list (or a throwaway `[]` when there is none) and a caller that mutates it; a value object with setters; a "query" that also records something.
- *Treatment:* frozen dataclasses or attrs classes for values; a reader returns a copy or a tuple; a writer is named for what it changes and works on the stored state itself.
- *Example:* `active_effects(char)` returns the stored list or a throwaway `[]`, so `set_duration` changing what it returned was lost when there was none. `set_duration` now works on `char`'s stored list itself.

## Signals: what to grep for

Not every hit is a problem. Each hit is a question: answer it before you add code like it, and when reviewing or hunting smells.

| Signal | Principle |
|---|---|
| `inspect.`, `get_type_hints`, `vars(`, `__dict__`, `__subclasses__` outside tests | P1 |
| hand-written `__eq__`, `__repr__`, `__hash__` | P1 |
| `raise NotImplementedError` | P1, P9 |
| `# pyright: ignore`, `# type: ignore`, `cast(` | P5 |
| parameters or fields typed `object`, `Any`, bare `dict`, bare `list` | P4, P5 |
| `int \| str`, `bool \| ...`, `X \| dict` unions | P3 |
| `tuple[... \| None, ...]` returned or stored, `[0]`/`[1]` on a result | P4 |
| `getattr(`/`hasattr(` with a literal name | P5 |
| `except Exception`, bare `except:`, `except ...: pass` | P8 |
| `or default` / `.get(key) or ...` that hides a None | P8 |
| `f" {`, `+ " "`, `.replace(` on text the code built | P7 |
| `self.x = ...` after `super().__init__(` | P2, P6 |
| a base `__init__` calling `self.<method>()` a subclass overrides | P6 |
| `isinstance(x, (A, B, ...))` | P9 |
| the same parameter list in several signatures | P9 |
| an `import` inside a function, `from <module> import _private` | P10 |
| a docstring with "plan", "step", "Phase", "DI-", "currently", "for now" | P11 |
| a function over ~60 lines, or nesting over 3 levels | P12 |
| `next(` with a generator and a condition | P12 |
| `Literal[` beside a tuple of the same values; `== "SOME_STATE"` | P5 |
| the same condition or formula in two modules | P13 |
| `import PyQt6` under `combat/fight/`, `combat/lasting_effects/` or `combat/arena/`; HTML in `engine/`, `combat_effects/` or `content/` | P14 |
| `re.` or `in` on rules text outside a scraper, generator or parser; `.split("d")` | P15 |
| a function returning a stored list or dict that callers append to | P16 |
| a rulebook number outside `rules/numbers.py` | Repo conventions |

## Changing existing code safely

- **Behaviour doesn't change** unless the change says so and lists it: what a player or GM sees, what a fight does, what a log holds, the character sheets. A `repr`, logging text or tool output that nothing reads back may change.
- **One kind of change per commit.** A pure move (code relocated, names renamed) is separate from a design change, and both are separate from a bug fix. A bug found on the way goes into the discovered-issues log and gets its own change, so a diff never mixes "cleaned" with "fixed".
- **Safety net first.** Before a refactor, pick what proves it changed nothing by accident: the goldens (`tests/combat/fight/picker/test_picker_rows.py`, the build snapshots), a scratchpad script that dumps the code's outputs before and after, and the tests that cover it.
- **Probe type-system designs first.** For anything type-shaped (a generic, a TypedDict union, a frozen dataclass over an ABC), try a tiny file in the scratchpad through Python and pyright before promising it.
- **Find callers with a pattern for the call** (`\.replace\((\*\*|[a-z_]+=)`), not by excluding the uses that don't match. Rewrite imports with a script that parses them, never a repo-wide regex, and skip `.claude/` and `.git/`. To rename a module or package folder, use `rename_modules.py` beside this skill: it moves the files with `git mv` and rewrites every import, every use of a module imported by name, and every path to it in code, strings and docs, from a reviewed map (`rename_map.json`). Run it with `--dry-run --diff` first; it refuses a rename whose new name a file already uses. [naming-convention-plan.md](../../../Notes/done/naming-convention-plan.md) has its procedure. To move a module or folder elsewhere, merge modules into one, or move single top-level names to another module, use `move_modules.py` beside it: it works from named steps in `folder_structure_map.json`, rewrites imports (relative ones too, and `module.Name` uses of a module whose names moved), merges imports and refuses a name two merged modules define, moves untracked files in a moved folder after backing them up, and stops on any import cycle the new tree has that today's doesn't. Run `apply --step <s> --dry-run --diff` first. [folder-structure-plan.md](../../../Notes/done/folder-structure-plan.md) has its steps.
- **Callers include the scripts no check covers:** `.claude/skills/*/` scripts and the root `run_*.py` scripts. Neither the tests nor `./typecheck.sh <folder>` reads them, so grep them by hand and run pyright on them by name. A changed return shape (a tuple becoming a record) breaks callers that unpack it (`for a, b in fn(`), and a grep for removed names won't find those.
- **Import paths:** when a name moves, every importer changes in the same commit (or the package keeps re-exporting it, P10).
- **Logs and saved files stay readable.** Old encounter logs, party logs and build files must still load. A change to anything written to one says how old ones load, converting once where they are read.
- **Layering stays:** `tests/codebase/test_layering.py` (imports point down; no `TYPE_CHECKING` blocks) and `tests/codebase/test_combat_ui_structure.py` keep passing.
- **Generated files are never hand-edited:** change their generator.
- **Verify:** the tests the change touches, `./typecheck.sh <folder>` with no new errors, and the snapshot or goldens identical unless the change lists why not.

## Tests

The `test-bughunter` agent's prompt has the full method; this is the standard every test meets.
- **Expected values come from the rules** (the PHB's tables and text, the Rules Glossary, a spell's or feature's own text) or from hand arithmetic shown in a comment, typed into the test. Never from the code's own output or its own table.
- **Every test calls the code under test.** A test that works the answer out with the code's own formula, or never calls the code, proves nothing.
- **A confirmed bug** becomes `@pytest.mark.xfail(strict=True, reason="BUG: ...")` with the correct expected value, and goes into the discovered-issues log. Never change the expected value to make it pass.
- **New behaviour comes with a test.** A refactor comes with an unchanged safety net (**Changing existing code safely**, above).
- **Parametrize a rules table** instead of writing one test per row.
- **A test lives in the folder that mirrors the code it tests, at every depth** (`tests/combat/arena/` for `combat/arena/`, `tests/content/classes/cleric/subclasses/test_cleric_light.py` for `content/classes/cleric/subclasses/cleric_light.py`); a test of several modules of one folder (a table over every subclass) in that folder's shared file; a test across layers in the highest layer it drives. Its name drops the prefix the folder already says. Shared helpers sit at the top of `tests/`, and a test never imports another test file. `tests/codebase/test_test_layout.py` enforces the folders.

## Repo conventions

Rules about this codebase rather than clean code in general.
- **Rulebook numbers** get a name in `rules/numbers.py` (`ALL_LEVELS`, `ability_modifier()`). A number that is one feature's own rule stays in that feature. A presentation number (CSS, a column width) stays where it is used.
- **The character engine is order-independent.** A feature's `apply()` only records, through the write-only `LedgerWriter` (`engine/ledger/ledger_writer.py`); anything that depends on another stat is a formula worked out when it is read. `tests/engine/character/test_feature_apply_order.py`, `tests/sheets/test_order_invariance.py` and `tests/engine/ledger/test_part_merge_rules.py` check it.
- **The folder layout** is [ARCHITECTURE.md](../../../ARCHITECTURE.md)'s: top-level folders are layers, and `tests/codebase/test_layering.py` holds their order. Within it:
  - Content is grouped by the thing, not the kind of file: a class's folder holds its levels, its features and its subclasses, one module per subclass and per species.
  - A base type lives in `engine/`, its instances in `content/` (every feature subclasses `Feature`, as every build subclasses `CharacterBuilder`).
  - No module is named `definitions` (say what it defines: `turns`, `statuses`), and none `utils` outside `utils/`.
  - A class's modules never import its subclasses; the subclass's feature tells the class what it needs (an extension, or a value it grants).
  - A package's `__init__.py` holds only its docstring (P10); the test lists today's exceptions, and that list only shrinks.
  - An import cycle is fixed by moving a name down to the layer both sides may import, never by `TYPE_CHECKING` or an import inside a function.
- **Module and folder names follow PEP 8:** every module and package folder is lowercase, words joined by `_` (`combat/ui/use_cast/`, `building/character_builder.py`, `y2024_bard_valor_clover.py`, `run_combat_simulator.py`). An acronym is one word (`ui`, `dnd2024`, `wikidot`), and so is "subclass". Classes stay PascalCase, so an import says which one it gets (`from building.character_builder import CharacterBuilder`). Folders without Python (`Notes/`, `SourceTexts/`) are not packages and keep their own names. `tests/codebase/test_module_names.py` enforces it, and `rename_modules.py` (below) renames a module that breaks it.
- **Tools:** every new or changed signature is annotated; `./typecheck.sh <folder>` shows no new errors; format only your own files, named: `./format_changed.sh a.py b.py` (with no arguments it formats every changed file in the shared tree, other agents' too), never the whole repo with `./format.sh`.
- **Content rules** (`origin=` categories, 2014/2024 subclasses, generated files, `Dice` for amounts, homebrew monster limits) are in CLAUDE.md and the `review-house-rules` skill.
