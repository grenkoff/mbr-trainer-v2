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

`make check` runs everything that CI runs; `make fast` runs all of it but
the end-to-end check, with mutants of what the branch changed, and is the
local check before a pull request:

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
