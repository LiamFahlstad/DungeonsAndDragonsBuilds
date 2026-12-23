---
name: code-smells
description: The shared log of code smells - code that gives the right result today but breaks quietly when something changes (getattr/hasattr probes with a literal name, a value with two shapes, untyped or object parameters, swallowed exceptions, strings standing in for names, duplicated logic), or is unclean or clever rather than simple - found but not fixed (Notes/code-smells.md), and the script every agent uses to add, update, close and search entries in it, safe for several agents writing at once. Use whenever you notice a smell outside your task's scope, before cleaning one up (check it isn't logged or being fixed), after a cleanup that may close an entry, when a review lists smells nobody is fixing now, and whenever someone asks "what's fragile?", "what needs cleaning up?" or "is X a known smell?". Bugs (wrong results today) go to the discovered-issues log instead.
---

# Code smells

[Notes/code-smells.md](../../../Notes/code-smells.md) is the one list of known code smells that every agent and the main session shares. It is the sibling of [Notes/discovered-issues.md](../../../Notes/discovered-issues.md): that one holds bugs (a wrong result today), this one holds code that works today but breaks quietly on a change, or is harder to read and change than it needs to be. The `code-smell-hunter` agent sweeps a scope for them and logs what it finds here. Entries are grouped into Open (`open`, `in-progress`), Fixed and Won't fix, and each has a stable id (`CS-007`), a kind and a history line for every change.

## Always write through the script

```bash
python .claude/skills/code-smells/smells.py list --status open                    # what's known
python .claude/skills/code-smells/smells.py list --kind getattr-probe --grep "aura"  # is it already logged?
python .claude/skills/code-smells/smells.py show CS-004
python .claude/skills/code-smells/smells.py add --kind two-shapes \
    --title "Condition is an enum or its text in the badge log" \
    --area combat-simulator --where "combat/ui/conditions_mixin.py:210" --by code-reviewer \
    --details "The smell, why it's fragile (what change breaks it, and how quietly), the fix." \
    --effort medium --criticality high
python .claude/skills/code-smells/smells.py list --status open --criticality high   # also --effort
python .claude/skills/code-smells/smells.py update CS-004 --status in-progress --by combat-simulator
python .claude/skills/code-smells/smells.py update CS-004 --status fixed --commit 03bcecb0 --by combat-simulator
python .claude/skills/code-smells/smells.py update CS-004 --note "Also in rest.py" --by code-reviewer
```

- Rate every new entry, as in the discovered-issues log. **Effort** (`small`: a few lines in one place or one helper replacing a few copies; `medium`: several files, a new type or a new test; `large`: a new model or format, a whole package, or persisted data that must keep loading). **Criticality**, how likely and how badly the code breaks quietly (`high`: a change that happens often in normal work, or has already happened, gives wrong numbers, loses user data or breaks saved logs and fights, with no error; `medium`: a plausible change breaks it, either silently in a less common case or loudly but far from the cause; `low`: unlikely change, a loud failure near the cause, readability only, or tooling and generators). Change a rating with `update --effort/--criticality`.
- Never change the document with Edit or Write. The script holds a lock while it re-reads, changes one entry and swaps the file in, so writes from several agents at once never overwrite each other. A direct edit can.
- The script always writes to the document in the **main checkout**, even from a `.claude/worktrees/` worktree.
- Writing to it is always in scope, like the discovered-issues log: only through the script.
- The script shares its engine with `discovered-issues/issues.py`; a change to how entries are stored goes there.

## What counts

| Kind | What it looks like | Why it's fragile |
|---|---|---|
| `getattr-probe` | `getattr(x, "name", default)` / `hasattr(x, "name")` with a literal name | a rename makes it return its default instead of failing |
| `two-shapes` | a value that is an object or its log dict, an enum or its text, an `int` or an object, past the boundary where it enters | every reader must handle both; one that forgets is wrong only for the rarer shape |
| `untyped-param` | a parameter typed `object`, or left bare, where its type is known | pyright can't catch a wrong argument or a renamed attribute |
| `swallowed-exception` | a broad `except Exception` that turns a real error into a blank result | a real bug shows up as missing output, far from its cause |
| `string-for-name` | a string standing in for a class, enum member or attribute the code could reference | a rename or typo is never reported |
| `duplication` | the same rule or table written out in several places that must change together | one copy gets updated, the others drift |
| `unclean-code` | a function doing several jobs at different levels of detail, nesting several levels deep, names that don't say what a thing is (`data`, `tmp`, `x2`), dead or commented-out code, a comment that restates the code or has gone stale, a long parameter list or flag argument that switches behavior | the next reader misreads it, and the next change lands in the wrong place |
| `clever-not-simple` | a dense one-liner or nested comprehension, a trick that relies on a language corner (`and`/`or` as if-else, mutable default as cache, `__getattr__` magic), an abstraction or generality with one user, indirection (registry, factory, metaclass, decorator) where a direct call would do | the reader has to decode it before they can change it; plain code would say the same thing |
| `other` | anything else that works today but breaks quietly on a change | say why in the details |

A wrong result **today** is a bug, not a smell: log it with the `discovered-issues` skill. Formatting is not a smell (Black settles it), and neither is a matter of taste where the existing code is consistent.

For `unclean-code` and `clever-not-simple`, the bar is concrete harm, not preference: say what a reader would get wrong or what change would be hard, and sketch the simpler version in the details. Length alone isn't a smell when the function does one thing (a long table of features, a stat block); a short function can still be clever.

## When to add an entry

- You find a smell **your task doesn't cover**. Log it and name the id under **Concerns** in your report instead of cleaning it up out of scope.
- A review (`code-reviewer`, `review-house-rules`) reports smells nobody is fixing now.
- A smell found in the discovered-issues log: CS-001 to CS-003 moved here from there on 2026-12-05 (DI-072, DI-133, DI-135), leaving a `moved` stub under each old id. To move another, ask the main session; the scripts have no move command.
- `list --grep` first. If it's already there, add a `--note` with the new place instead of a duplicate. One entry may list several `--where` places when it's the same smell with the same fix.
- Don't add a new smell of your own: use the declared attribute, annotate the parameter, convert the value where it enters.

A good entry: a one-line title saying what's fragile (no "Design smell:" prefix needed, the log says it); `--kind` from the table; `--area` is the agent that would fix it (`combat-simulator`, `character-engine-dev`, ...); `--where` is `path:line` (repeat it for several places); `--details` says what change would break it and how quietly, and the fix.

A suggested fix must pass the repo's own guard tests. Never suggest `if TYPE_CHECKING:`: `tests/codebase/test_layering.py` forbids it. For a type a module can't import, suggest a Protocol of what the code reads, or moving the class to the module that owns it. When you fix an entry whose suggestion breaks a guard test, take the other route and say so in the `--note`.

## When to change one

- **Starting a cleanup:** `--status in-progress`, so a parallel agent doesn't do it too. If it is already `in-progress`, leave it to whoever has it and say so in your report.
- **Fixed:** `--status fixed` with `--commit <hash>` when there is one. Without a commit the entry says "uncommitted"; whoever commits the fix updates it with the hash.
- **Won't fix:** when the code turns out to be fine (a reflection site that has to stay, say) or the user decided so; put the reason in `--note`.
- Never mark fixed an entry your change didn't fix, and never reopen, delete or reword another agent's entry. Add a `--note` instead.

## Plans that triage smells

[Notes/active/getattr-cleanup-plan.md](../../../Notes/active/getattr-cleanup-plan.md) ("Design smells found later") moves open entries into its phases: it marks each `in-progress` with a note naming the phase, and `fixed` once the phase removes it. Another cleanup plan can do the same with the entries of its kind.

## Committing it

Commit `Notes/code-smells.md` whole, together with the cleanup it records, or on its own as "Update code smells". Entries from other agents may ride along; that's fine for this file.
