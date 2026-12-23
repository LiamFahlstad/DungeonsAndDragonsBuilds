# DungeonsAndDragonsBuilds

A D&D 5e (2024 rules) character engine that renders HTML character sheets, plus a PyQt6 combat simulator and a character-creator-gui GUI. Python 3.11, `attrs`. All commands run from the repo root; [HOWTO.md](HOWTO.md) lists every script and flag, and [ARCHITECTURE.md](ARCHITECTURE.md) the top-level folders (layers), what each may import and where new content goes.

## Commands

```bash
./run_tests.sh -q -x                       # tests (args go to pytest); UPDATE_SNAPSHOTS=1 regenerates golden snapshots
./format.sh                                # Black
./typecheck.sh [folder]                    # pyright
python run_character_creator.py [--example]  # build every registered (or example) character sheet
python tools/monsters/monster_score.py -v "<monster>"   # homebrew monster balance score
```

## Project rules

- **Code follows the coding guidelines** in the `coding-guidelines` skill ([.claude/skills/coding-guidelines/SKILL.md](.claude/skills/coding-guidelines/SKILL.md)): the clean-code principles P1-P16, the signals to grep for, how to change existing code safely, the standard for tests and the repo's conventions. Readable beats short, standard beats clever, and more code is fine when it is plainer. Read it before writing or reviewing code.
- **2024 engine, 2014 content on top.** Subclasses always start at level 3, even 2014 ones that said 1 or 2; this is intended. If a subclass has a 2024 reprint (including renamed ones, e.g. School of Evocation → Evoker), the 2014 version is not added. 2024 base-class features win over overlapping 2014 subclass features.
- **A feature's `origin=` is its category**, the label a player reads ("Origin Feat", "General Feat Level 4+", "Bard Level 9"), never the sourcebook or release. Old code with sourcebook text in `origin` is not precedent.
- **Homebrew monsters** (`content/monsters/cr_*/monsters_homebrew.py`): at most 4 `MonsterAbility` entries in total, preferably at least one trait. An NPC of a playable species (orc, dwarf, ...) declares its species and gets that species' traits, like a player character; those don't count toward the 4. Balance them before calling them done: the `score` column (not median/mean) of `monster_score.py` must land in 0.4-0.6. The `balance-monster` and `monster-stat-blocks` skills have the procedure and format.
- Never hand-edit a plain generated `content/monsters/cr_*/monsters.py`; `generate_monsters.py` overwrites it.
- **`usage_tags`** on features and spells follow the `usage-tags` skill.
- **Amounts are `Dice`** (`rules/dice.py`), never text the code splits or glues. Text is only for content as written, logs, what the GM types and rules text, and becomes a `Dice` there (`Dice.parse`, or a field's converter).

## Rules for every agent, including subagents

- **Stay in scope.** Only edit the files your task names, plus your own `.claude/agent-memory/<your-name>/` and (through their scripts only) `Notes/discovered-issues.md` and `Notes/code-smells.md`. If a shared/core file needs a change, stop and say so in your report; do not edit it.
- **Log what you find but don't fix** in [Notes/discovered-issues.md](Notes/discovered-issues.md), the shared list of known bugs, with the `discovered-issues` skill's `issues.py` (never Edit/Write; the script locks the file so agents can write at once). Check `issues.py list --grep` before working on a bug, mark an entry `in-progress` when you start it and `fixed` when you fix it.
- **Log code smells** in [Notes/code-smells.md](Notes/code-smells.md), the shared list of fragile code, with the `code-smells` skill's `smells.py` (same rules: script only, `list --grep` first, `in-progress`/`fixed`). These are code that works today but breaks quietly on a change: a `getattr`/`hasattr` with a literal name, a value with two shapes (object or log dict, enum or text), an untyped or `object` parameter, a swallowed `except Exception`, a string standing in for a name, duplicated logic. A wrong result today is a bug and goes in discovered-issues instead. Don't add new smells. [Notes/active/getattr-cleanup-plan.md](Notes/active/getattr-cleanup-plan.md) triages them into its phases.
- **Never revert or "fix" changes you didn't make.** Other agents may be working in the same tree at the same time.
- **Scripted edits exclude `.claude/` and `.git/`.** `.claude/worktrees/` holds full checkouts of other agents' branches; a repo-wide `rglob` will silently edit them.
- **Scratch scripts go in the scratchpad directory**, never the repo.
- **Fix what you broke; don't widen the change.** When you find a bug in your own work, fix those lines only, not the whole scope back to the old pattern.
- **Don't wave away failures.** A failing test or snapshot is never "expected" unless you have looked at the diff and can say why. The `snapshot-diffs` skill's script shows a snapshot failure as text.

### Subagents: reporting and learning

Every agent preloads the `subagent-protocol` skill (`.claude/skills/subagent-protocol/SKILL.md`). It holds the fixed final report sections (Files changed, Commands run, Not done, Concerns, Lessons) and the rules for recording lessons in the agent's own `.claude/agent-memory/<name>/MEMORY.md`. Those rules live in a preloaded skill rather than here because a live check showed subagents receiving preloaded skills, but not this file (it was added mid-session).

## Orchestrating agents (main session)

Agents live in `.claude/agents/<domain>/` (roles: prompt, tools, model). Shared know-how lives in `.claude/skills/<skill>/` (procedures, reference files, scripts), which agents preload with `skills:` and the main session can use directly. The description in each file says when to use it. [Notes/agent-workflow.md](Notes/agent-workflow.md) explains the whole setup.

- **Commit through `git-commit`, in one run** when the user asks for a commit. It records each commit as a commit plan (the `commit-plans` skill, which freezes the file contents so other agents' edits can't ride along), applies it at once and pushes its own commits to origin main. Tell it what to commit and who made the changes: the user, or the Claude model from this session's attribution instructions. That decides its Co-Authored-By trailer. The push target is always origin main (the user, 2026-11-10: "I want edits here and to push towards main"); don't ask. No feature or agent branches, no worktrees. Don't ask it to run tests: verify before you call it. Say "plan only" only when the user wants to review messages before anything is committed. Relay its short report: hashes, titles, messages, blocked plans, push result. `python .claude/skills/commit-plans/commit_plan.py list` shows what's waiting.
- **Find the right one in the index.** `.claude/skills/agent-index/SKILL.md` (the `agent-index` skill) lists every agent and skill, generated from their frontmatter. A hook rebuilds it after edits, and a test fails if it's stale.
- **Pick the specialist first** (`subclass-implementer`, `monster-designer`, `test-bughunter`, ...), and fall back to `character-engine-dev` / `combat-simulator` for general work. Do small or single-file edits yourself instead of spawning an agent.
- **Model choice.** Each agent's frontmatter model follows one rule:
  - **opus** (Opus 5.5) for design, engineering and judgment: engine and GUI work, new subclasses and monsters, test writing and bug hunting, scrapers;
  - **sonnet** for rubric-driven batch work that a tool or exact check verifies (balancing monsters, converting abilities, improved spell descriptions, commit plans);
  - **haiku** for near-mechanical bulk tagging and read-only lookups that only locate code (`code-lookup`).

  Keep the default. Pass `model: "sonnet"` to run an opus agent on a small, easy-to-verify task (one feature, one combatant, a lookup). Never downgrade tests or bug hunting, subjective classification at scale, or migrations over shared code: haiku runs here have failed at exactly those.
- **Brief like a stranger.** A subagent sees CLAUDE.md, its own prompt and its preloaded skills, not this conversation. Don't count on it seeing auto-memory. New or renamed agents appear live, but edits to an existing agent's prompt may only apply after Claude Code restarts. Say exactly which files are in scope, which are off-limits, what "done" means, and how to verify it.
- **Parallel work.** Split by disjoint file sets. Name the off-limits shared files explicitly. **No worktrees:** never pass `isolation: "worktree"`; every agent edits this main checkout (the user, 2026-11-10). When scopes might overlap, run the agents one after another instead. For a change that repeats one pattern across many classes, consider one generic method on the base class instead of N hand-written overrides.
- **Verify before reporting done.** After agents finish, run the `verify-agent-work` skill (`python .claude/skills/verify-agent-work/verify.py --claimed <files> --off-limits <shared files>`), and add `--tests` after the last agent in a batch. A detailed self-report is no more trustworthy than a vague one. For a substantial change, also have the read-only `code-reviewer` agent check it against the rules before you call it done.
- **Curate what agents learn.** After verifying a run, review its memory changes (`git diff -- .claude/agent-memory/`). Delete lessons that are wrong. That matters most for haiku runs, whose reports have been confidently false here. When a lesson has proven itself, or an agent proposed a prompt or skill change, make the change in the prompt or skill and delete the lesson from memory, so memory stays a short list of recent, unpromoted lessons. When *you* catch an agent's mistake during verification, write the lesson into that agent's `MEMORY.md` yourself; agents rarely notice their own fabricated successes.
- A `SubagentStop` hook (`.claude/hooks/check_subagent_edits.py`) already refuses to let a subagent finish while a file it edited fails to compile, or when it edited another agent's worktree.
