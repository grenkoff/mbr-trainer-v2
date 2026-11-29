# An existing project: rebuild or upgrade

The template also remakes projects that already exist (see "An existing
project" in [`AGENTS.md`](../AGENTS.md)). The human names the project by
a path or a repository; the agent finds out which of two cases it is:

- **made from the template** (it has `.template-version`, or an
  `AGENTS.md` that starts like this one): an **upgrade** brings in what
  the template gained since;
- **any other project** (another stack, another Django, static pages):
  a **rebuild** makes a new project from the template that does what
  the old one does.

Claude Code runs both with `/remake <path or repository>` from a
checkout of the template; any other agent follows this page by hand.
The old project is read, never changed, until the human says so.

## Upgrade

The template keeps a calendar version per release (`vYYYY.MM.DD`,
"Releases" in `AGENTS.md`). A project records in `.template-version` the
release it was made from or last upgraded to.

1. **The versions.** Read `.template-version` of the project. Without
   one, take the last release of the template created before the first
   commit of the project (`git tag --sort=creatordate` in the template,
   `git log --reverse` in the project) and name it in the report. The
   target is the latest release of the template.
2. **The changes.** Clone the template next to the project, never as a
   remote of it (both use the same tags). Read `CHANGELOG.md` of the
   template between the two versions and `git diff <from>..<to>` for
   each entry that matters.
3. **Sort them**, each into one group:
   - *as is*: tooling, checks, hooks, CI, the rules of `AGENTS.md` and
     `docs/`, `server/common`, the design system and the modules the
     template keeps in every project (`accounts`, `appearance`);
   - *adapted*: what the project changed too (the layout, the tokens of
     its brand, its settings): port the change of the template into the
     shape of the project;
   - *skipped*: only the example (`catalog`, `orders`, `images`, the Rust
     extension) when the project removed it, and what the project
     replaced on purpose; name every skipped entry in the report.
4. **Port** in pull requests to `develop` of the project, one per
   release or per group of related entries, by the rules of the
   project: an Issue for each change of behaviour, TDD with the tests of
   the template as the red step, `make check` green.
5. **Record**: the last pull request writes the target release to
   `.template-version`.

## Rebuild

1. **Plan mode and the strongest model**, as for a new product
   (`docs/intake.md`, "Before the questions").
2. **Read the old project** in full, nothing changed: its stack, every
   page and its address, the entities and their data, users and roles,
   forms and what they send, integrations, texts, images and files,
   languages, the look. Run it when it can run locally.
3. **The inventory is the brief.** Write it into the plan: a table of the
   old pages with their addresses, a table of the entities with their
   fields and owners, the integrations. What the old project shows is
   an answer, not a question.
4. **Ask** in one questionnaire only what the inventory leaves open:
   the questions of `docs/intake.md` and these:

   | # | Question | Where the answer goes |
   |---|----------|-----------------------|
   | R1 | What stays, what goes and what changes? | the plan |
   | R2 | Where does the new project live: a new repository from the template, or the old repository once the rebuild is ready? | the plan |
   | R3 | Which data moves, and from what (a dump of the database, an export, files)? | the import commands |
   | R4 | Must the old addresses keep working? | redirects |
   | R5 | When and how does the new site replace the old one? | the cut-over |

5. **Build** the new project the usual way (a repository from the
   template, "Getting started", Issues, TDD, pull requests), module by
   module, then:
   - **addresses**: every old address of R4 answers in the new site,
     at the same path or with a permanent redirect (301), each with a
     test;
   - **data**: one import command per module (`manage.py import_<what>`)
     reads the export of R3 into that module's tables, idempotently
     (a second run changes nothing), tested on a small invented sample,
     never on real personal data;
   - **content**: texts, images and files of the old site move into the
     templates, `static/` and the media of the modules;
   - **parity**: a list in the plan, one line per old page and feature:
     done, changed (how) or dropped (by R1).
6. **Cut over** only when the human says so, by R5; the old project
   stays as it is until then.
