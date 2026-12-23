# Notes

Plans, audits and the shared logs. Plans are filed by where they stand:

- **[active/](active/)**: started, with steps still open.
- **[backlog/](backlog/)**: written, but no step started yet.
- **[done/](done/)**: every step finished, skipped or handed on to another plan. Kept for the history: their decisions and revisions explain why the code is the way it is.

When a plan changes state, `git mv` it to the matching folder and update the links to it (`git grep "Notes/<folder>/<name>"`).

These stay here at the top, because they are not plans:

- [discovered-issues.md](discovered-issues.md) and [code-smells.md](code-smells.md): the shared logs. Edit them only through their skills' scripts.
- [agent-workflow.md](agent-workflow.md): how the agents and skills are set up.
- [engine-explained.md](engine-explained.md) and [feature-application-model.md](feature-application-model.md): explanations of how the engine works.
