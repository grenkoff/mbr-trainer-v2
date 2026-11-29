---
description: Remake an existing project: upgrade one made from the template, or rebuild any other with it
argument-hint: "[a path or a repository of the project, for example: ~/projects/care-home or owner/site]"
---

The project to remake, between the lines:

---
$ARGUMENTS
---

1. If it is empty, ask the human for a path or a repository of the project; then wait.
2. Read `AGENTS.md` and `docs/remake.md` of this template; a repository is cloned next to this checkout, a path is read where it is. Change nothing in the project yet.
3. Decide the case as `docs/remake.md` says: made from the template (`.template-version`, or an `AGENTS.md` that starts like this one) means an upgrade, anything else a rebuild; say which in one line.
4. Upgrade: follow "Upgrade" of `docs/remake.md` and report the versions, the sorted changes and the pull requests.
5. Rebuild: switch to plan mode with the strongest model (or ask the human to), then follow "Rebuild" of `docs/remake.md` and the usual rules of `AGENTS.md`, asking the open questions with the question tool, up to four per call, a recommended option first in each.
