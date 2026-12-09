# mbr-trainer-v2

A push/fold trainer and hand history analysis for the final tables of
GGPoker / PokerOK Mystery Battle Royale: upload your hand histories and
tournament summaries, see your results, mistakes and the average
opponent against HRC-like ranges (ICM, mystery bounties, FGS), and train
on spots from your own final tables. It rebuilds
[mbr-trainer](https://github.com/grenkoff/mbr-trainer) on the template
[monolith-first](https://github.com/grenkoff/monolith-first)
(`.template-version` holds the release it was made from); the sections
below come from the template.

| | |
|---|---|
| Architecture | modular monolith first ([MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html)), modules leave as services step by step ([Strangler Fig](https://martinfowler.com/bliki/StranglerFigApplication.html)), see [docs/architecture.md](docs/architecture.md) |
| Monolith | Django from [wemake-django-template](https://github.com/wemake-services/wemake-django-template), API on [django-modern-rest](https://github.com/wemake-services/django-modern-rest), UUIDv7 identifiers |
| Python style | [wemake-python-styleguide](https://github.com/wemake-services/wemake-python-styleguide), ruff, mypy strict, coverage (100% of domain logic), schemathesis |
| Extracted services | Rust: [axum](https://github.com/tokio-rs/axum), [tonic](https://github.com/hyperium/tonic), [async-nats](https://github.com/nats-io/nats.rs) |
| Rust style | Elegant Objects on 100%: clippy pedantic + [`eo-lint`](tools/eo-lint) |
| Communication | between modules: facades and an outbox of events; between services: gRPC contracts in [`proto/`](proto) ([buf](https://buf.build)) and events over [NATS](https://nats.io) |
| Frontend | Django templates, [Tailwind CSS](https://tailwindcss.com) limited to the tokens of one [design system](docs/design-system.md) with three themes (`/design/` shows them), web components in plain JavaScript and browser Web APIs; no JavaScript framework, no Node.js |
| Runtime | Docker Compose, PostgreSQL |

## Parity with mbr-trainer

Every page and feature of the old trainer, and what became of it: done, changed (how) or dropped (why).

| Old page or feature | Status | Here |
|---|---|---|
| `/` and `/#trainer`: the trainer | done | `/` |
| `/#upload`: upload of histories and summaries (.txt, .zip, files or a folder), totals, last uploads | done | `/upload/`; `/#upload` leads there |
| HRC solve queue with the CPU guard (pause at 80 °C, resume at 75 °C) | done | `/library/`, the `core-solver` worker |
| `/#stats`: filters, tiles, totals with standard errors, preflop by stage, position and stack | done | `/stats/`; `/#stats` leads there |
| Cumulative result chart (4 lines) and Rush chips against chipEV | done | `/stats/`, inline SVG |
| Chart of places 1–18 | changed | a table of places on `/stats/` |
| Point tooltips of the charts (tournament, date, place) | dropped | the legend gives each curve's last value |
| Push/fold against HRC by position and stack | changed | on `/mistakes/`, following its filters; the loss per tournament is left out |
| The 50 costliest mistakes | changed | `/mistakes/` sorted by loss, 100 a page |
| `/#mistakes`: Hero's decisions ≤ 20 bb against HRC, filters, sort, pages | done | `/mistakes/`; `/#mistakes` leads there |
| A decision: EVs of play and fold, 13×13 range with Hero's hand | done | `/mistakes/<hand>/` |
| The raw hand history of a decision and the EV view of its range | dropped | the page shows the values; the history stays in the uploads |
| `/#trainer/<hand>`: a past hand dealt again | changed | leads to `/mistakes/<hand>/`, the decision with its values and range |
| `/#opponents`: the average opponent, push/fold against HRC, heatmaps of shown hands | done | `/opponents/`; `/#opponents` leads there |
| Trainer settings: position, decision, Hero's stack 1–60 bb, model (hrc, bounty, bounty-now, icm), difficulty natural/easy/medium/hard | done | the settings form of `/` |
| Several player counts at once | changed | one count per deal |
| Difficulty "mix" | dropped | the four difficulties cover it |
| Settings kept in localStorage | changed | kept in the address of the page, so a link deals the same spots |
| Stacks from the history | done | "Стеки: из истории" |
| Spots with a player all-in from posting ("споты с автоолл-ином") | dropped | needs a decision kind of its own; may come with overcalls |
| Outcome tables of 3-way all-ins | done | the `solver` crate, tables built into the image (PR #56) |
| Push/fold solver with overcalls | done | the `solver` crate, 2 to 5 players (PR #58) |
| HRC with overcalls in the library | changed | `/library/` solves each set-up of 2 to 5 players twice, with and without overcalls (PR #60) |
| Trainer decision "overcall" | changed | a toggle in the settings; live solving is capped at 3 players (PR #62) |
| Statistics against HRC with overcalls | changed | `/mistakes/` and `/opponents/` score against stored solutions only; a re-shove over a shove and two callers are not judged (PR #64) |
| Bunching of folded cards | dropped for now | deferred |
| Table: felt, seats around it, 4-colour deck, ALL-IN, dealer button, pot | done | `/` |
| Chip stacks drawn in front of the players | dropped | the stacks and the pot carry the numbers |
| Who covers whom | done | marks on the felt, a checkbox in the settings |
| Click on an amount: bb or chips | done | `site-trainer` |
| Hotkeys F, A/C, Space/Enter with the Russian layout, right click to shove | done | `site-trainer` |
| Verdict "Верно", "Почти без разницы", "Ошибка" with the EVs and the range | done | `/` |
| Elo rating per player count, provisional "?" | done | the rating panel of `/` |
| Rating sparkline, peak, today, breakdowns, last answers, reset | done | the rating panel of `/` |
| Last answers that reopen their spot | changed | listed, not reopened |
| Spot pool filled by background processes and `trainer.fill` | dropped | the Rust solver deals a spot on request |
| Results and opponents worker | done | the `core-swings` worker for the swings, `core-digests` for `/stats/`, `/opponents/` and `/mistakes/` |
| Where Hero loses chip EV: Rush or final table, buy-in, players, position, stack, the chip leader's seat, next to the equilibrium and the opponents of the same buy-in | done | `/leaks/`, solved by the `core-charts` worker |
| Answers of the old trainer | done | `import_answers` imports them and re-rates them |
| `import_history.py`, `build_library.py` | done | `import_histories`, `solve_library` |
| `report.py`, `compare.py`, `leaks.py`, `ev_report.py` | dropped | the pages show the same |
| Solver checks (`check_gs2008.py`, `exploitability.py`, the CFR+ reference) | changed | golden tests of the Rust solver against the old one |
| `/index.html` | done | redirects to `/` |
| The JSON API under `/api/` | dropped | it served only the old page |
| Address `127.0.0.1:8765` | changed | `make up` serves http://localhost:8000 |

## Start a new project

```bash
gh repo create my-site --template grenkoff/monolith-first --public --clone
cd my-site
make doctor   # lists the tools that are missing
make setup    # installs the Rust toolchain and the core venv
make env      # creates services/core/config/.env
make up       # starts the site on http://localhost:8000
make e2e      # uploads a hand history and sees its facts leave the outbox
```

Staff sign in to the Django admin at http://localhost:8000/admin/ and,
once signed in, switch the theme of the whole site from the header. The
first one is created with
`docker compose exec core python manage.py createsuperuser`.

A private repository works too, but GitHub protects its branches only on
a paid plan. The agent does the rest of the first steps of
[`AGENTS.md`](AGENTS.md) ("Getting started") by itself: the `develop`
branch, the settings of the repository and the first commit.

Then tell your AI agent what to build, in any form: one sentence, a
detailed prompt or a file with the brief. In Claude Code:
`/new-product a website for a barbershop`, or
`/new-product docs/brief.md`. It plans, asks the questions of
[`docs/intake.md`](docs/intake.md) that the brief leaves open and builds
the site. It reads
[`AGENTS.md`](AGENTS.md) (Claude Code through [`CLAUDE.md`](CLAUDE.md)).

A project that already exists is remade from a checkout of this
template: `/remake ~/projects/my-site` or `/remake owner/my-site`. A
project made from the template is upgraded to its latest release; any
other is rebuilt with it, keeping its pages, addresses and data
([`docs/remake.md`](docs/remake.md)).

## What is inside

```
proto/               gRPC contracts of extracted services (none yet)
contracts/           Rust crate generated from proto/
services/core/       the Django monolith (pages, public HTTP API, admin, database)
services/core/native the Rust extension module of the monolith (PyO3, maturin), the solver to come
tools/eo-lint/       Elegant Objects linter for Rust
tools/commit-lint/   commit message checker
tools/clones/        finder of repeated code
scripts/             code generation, checks, end-to-end check, agent hooks
docs/                architecture, coding rules, cookbook, patterns registry
.claude/             Claude Code hooks, commands and a review subagent
compose.yml          the whole system
```

Modules of `core`:

| Module | What it keeps |
|---|---|
| `histories` | uploads of GG hand histories and summaries, tournaments, hands and the final-table set-ups that fit push/fold (`/upload/`, `manage.py import_histories`) |
| `appearance` | the theme of the site that staff choose in the header |
| `accounts` | the users of the admin |

The Rust workspace, `eo-lint`, the `contracts` crate and buf stay ready
and checked in CI for the day a module has to leave the monolith.

## Checks

`make check` runs everything that CI runs, on every pull request. The
local check before a pull request is `make quick`: commit messages,
comments and the linters of Python and Rust in about a minute, without
Docker; `make fast` runs all of `make check` but mutation testing and
the end-to-end check:

| Job | What it checks |
|-----|----------------|
| secrets | gitleaks over the whole history |
| commits | commit messages and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), one line |
| contracts | `buf lint`, `buf format`, breaking changes against `develop`, generated Python code and `docs/patterns.md` are up to date |
| rust | `cargo fmt`, clippy pedantic (warnings are errors), tests with line coverage of 80% overall and 100% in `src/domain/` (cargo-llvm-cov), `eo-lint`, cargo-machete, cargo-deny |
| rust-mutants | mutation testing with cargo-mutants: no mutant may survive |
| core | the full wemake-django-template pipeline: ruff, wemake-python-styleguide, import-linter, mypy, pytest with coverage of 80% overall and 100% in `logic/`, schemathesis + tracecov, Django deploy checks, migration linters, deptry, codespell, typos, yamllint; mutation testing with mutmut; plus [ty](https://github.com/astral-sh/ty) as a second, non-blocking type checker |
| tooling | lint, types and tests of the agent hooks; `clones` (duplicated Python and Rust code) |
| e2e | `docker compose up`, a hand history uploaded through the page, its facts delivered by `core-relay` and its set-up solved by `core-solver` |

## Test-driven development

Code is written test-first, see [docs/tdd.md](docs/tdd.md). For AI agents
it is enforced by a hook of our own that refuses implementation until a
test has failed (run the agent where the code lives); for everyone by
coverage gates and mutation testing in CI. A second hook formats every
file the agent writes with ruff or rustfmt.

## Requirements

Linux, macOS or WSL2 with Docker, Rust (`rustup`), `protoc`,
[uv](https://docs.astral.sh/uv/), Python 3, buf, gitleaks, git-cliff and
the cargo tools listed in [`AGENTS.md`](AGENTS.md#developer-environment).
`make doctor` says what is missing. No Node.js.

## Documentation

- [Architecture](docs/architecture.md)
- [Elegant Objects rules](docs/elegant-objects.md)
- [Test-driven development](docs/tdd.md)
- [Design system](docs/design-system.md): tokens, three themes, components
- [Cookbook](docs/cookbook.md): step-by-step recipes for typical tasks
- [Design patterns registry](docs/patterns.md)
- [Rules for AI agents](AGENTS.md)
- [Django service](services/core/README.md)

## License

[MIT](LICENSE)
