# Agent / contributor context (WiiM Home Assistant integration)

**Start here:** [docs/DEVELOPMENT-RULES.md — Rules map (read this first)](docs/DEVELOPMENT-RULES.md#rules-map-read-this-first) — what this repo does, how it uses **pywiim**, how we communicate, contracts (changelog, manifest, ADRs), and ADR workflow.

**Structure:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — coordinator, entities, data flow.

**Durable decisions:** [docs/adr/README.md](docs/adr/README.md) — numbered ADRs; see [Rule 8 — invariants learned the hard way](docs/DEVELOPMENT-RULES.md#rule-8-adrs-for-invariants-learned-the-hard-way).

**Contribution checklist:** [CONTRIBUTING.md](CONTRIBUTING.md)

**Project brief and writing docs:** [PROJECT.md](PROJECT.md)

We maintain **both** repositories ([wiim](https://github.com/mjcumming/wiim), [pywiim](https://github.com/mjcumming/pywiim)). Put fixes in the **right layer**: HA entities/services/coordinator → integration; HTTP/API/`Player`/`Group`/parsing → **pywiim** (then bump the integration dependency if needed). See **[Rule 2b](docs/DEVELOPMENT-RULES.md#rule-2b-fix-in-the-right-repository-integration-vs-pywiim)**.

**Agent/workspace boundary:** This workspace may include a sibling **pywiim** checkout at `../pywiim`. You may edit that checkout when the fix belongs in the library, but keep **wiim** and **pywiim** as separate git repos with separate commits/PRs/releases. Do not vendor or copy pywiim into this repo. See **[Rule 2c](docs/DEVELOPMENT-RULES.md#rule-2c-cross-repository-pywiim-work-agents--automation)**.

**Releases:** Publish requested WiiM changes after review and checks. An independent integration change can ship with its existing published pywiim pin; a change that needs a new library version must wait until that version is published. Do not bump the version when there is no integration change since the last release. Rule 2c has the steps.

pywiim documents Home Assistant usage under **`docs/integration/`** in that repo (e.g. [HA_INTEGRATION.md](https://github.com/mjcumming/pywiim/blob/main/docs/integration/HA_INTEGRATION.md)). Use **`wiim-pywiim.code-workspace`** here for the combined workspace, or **`../pywiim/pywiim.code-workspace`** for pywiim-only work.

## Cloud development environments

- CI uses Python 3.13; `make check-python` requires 3.13 or newer. Check the interpreter and existing virtualenv in the current environment before creating one. Cloud setups have used both `/workspace/.venv` and `~/.local/wiim-venv`; neither path is universal.
- Install the test dependencies with `pip install --constraint=.github/workflows/constraints.txt -r requirements_test.txt`. The constraints include `pycares==4.4.0` and `aiodns==3.4.0`; an unconstrained upgrade can break `aiodns`. Ubuntu environments may also need `libturbojpeg` for the Home Assistant tests.
- For a release candidate, run `python scripts/prepare_release.py` after pushing the PR and before merging it; Docker must be running with BuildKit enabled. It reuses a successful local check for the same clean tree. GitHub CI remains required. Installing pre-commit hooks is optional. Preserve existing Git hook configuration.
- On the Windows machine, start Docker Desktop, then reopen this repo in `.devcontainer/devcontainer.json`. Pytest and Home Assistant run in that container. `/home/vscode` and `/workspaces/core` exist only inside the Home Assistant core container.
- For a Home Assistant smoke test, use a throwaway config directory with `custom_components/wiim` linked in and run `./scripts/develop` (it passes `--skip-pip`). An unauthenticated `http://127.0.0.1:8123/api/` response of `401` confirms the server is responding, not that the integration has loaded. If no devices are reachable, use the tests and config-flow UI for local verification.
