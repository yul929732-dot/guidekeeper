# GuideKeeper

Evidence-Grounded Knowledge Governance for Web Agents

Repository: `guidekeeper`

https://github.com/yul929732-dot/guidekeeper

GuideKeeper is a local console for tracing how a web agent's operational knowledge is diagnosed,
revised, and reactivated. It records the requests, observations, actions, and
knowledge exposure behind each run; keeps knowledge versions immutable; and
requires comparison, validation, and a human decision before a candidate becomes
active.

This repository is the artifact for the accompanying demo paper.

## What it does

- Replay a run and inspect requests, observations, actions, budget, and knowledge exposure.
- Compare a knowledge-on/off pair without reporting a descriptive difference as a causal gain.
- Draft a candidate revision and record why it has not passed validation.
- Review the candidate, its evidence, and the human decision, then see which version the next run will use.

## Study 1 evidence

[Reproduce Table 2](docs/evidence/study1/README.md) from 1,236 MiniWoB++ episodes
with Python 3.12 and the standard library.

```sh
python docs/evidence/study1/reproduce.py
```

The [Figure 2 example](docs/evidence/study1/revisions/autocomplete-69014.json)
connects the UI to seed 69014, from the diagnostic comparison through the
approved revision and rollback.

## Quick start (offline sample data)

Python 3.12, `uv`, and Node 24 are required. Versions are pinned in `uv.lock` and
`web/package-lock.json`.

```sh
uv sync --locked --extra server --no-editable

cd web
npm ci
npm run dev
```

Open `http://127.0.0.1:5173/`. This path needs no API, model key, or WorkArena
instance: when `/health` is unreachable, the console reads the bundled sample
data and shows `sample data` in the header. Do not start `wkg serve` at the same
time, or the console will switch to API-backed data.

The command-line entry point is `wkg` (Python package
`web_agent_knowledge_governance`).

## Use the API with real or imported data

In a second terminal:

```sh
uv run --no-sync wkg serve
```

With the frontend still on `http://127.0.0.1:5173/`, Vite proxies `/api` to
`8000`; refresh to read API data. The API reads
`~/.local/share/web-agent-knowledge-governance` by default. With no runs, the
console shows an empty state.

To serve the built console from `8000` instead, build it first:

```sh
cd web
npm run build
```

Then start (or restart) `wkg serve`; it mounts `web/dist` at startup.

To try the CLI with the separate WorkArena Asset sort example, run

```sh
uv run --no-sync wkg import-pair docs/evidence/asset-sort-pair-result.json \
  --provenance docs/evidence/asset-sort-pair-provenance.json
```

Its result is `WATCH` / `unknown`. This is a descriptive result and contains no
raw trace.

## What is in the box

- `src/web_agent_governance/`: contracts, evidence store, governance, runtime adapters, API, and CLI.
- `web/`: React console; English by default, with a Chinese toggle in the header.
- `tests/`: offline unit and API tests; integration and browser tests are explicit opt-ins.
- [Evidence guide](docs/evidence/README.md) for Study 1, the autocomplete UI sample and the WorkArena CLI example.
- `docs/`: architecture, reproduction, API, data boundaries, and limitations.

## Data boundaries

- The repository does not contain raw episodes, SQLite databases, browser screenshots, ServiceNow records, or account credentials.
- `execution_commit` in the WorkArena provenance points to our private development repository and does not resolve here; use the artifact hashes and the paper instead.
- Running real WorkArena tasks requires your own instance and model key in `.env`. No credentials are included.

## Known limitations

- The console illustrates one diagnostic pair. Study 1 reports policy outcomes across seven tasks under controlled interface changes.
- The WorkArena CLI example has zero verified golden cases and serves only to demonstrate import.
- Model identifiers are runtime aliases, not frozen weights.
- The offline UI condenses the recorded autocomplete example and uses illustrative events and timestamps.

## Development and checks

```sh
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy
uv run --no-sync pytest -q tests/unit tests/api

cd web
npm run typecheck
npm run lint
npm run format
npm run build
```

Real-run and browser tests are explicit opt-ins: `WKG_TEST_RUNTIME=1`,
`WKG_BROWSER_TESTS=1`. They need a local browser or a WorkArena instance.

## Citation and license

- Citation metadata is in `CITATION.cff`.
- Code (`src/`, `web/`, `tests/`, `configs/`, `scripts/`) is Apache-2.0; see `LICENSE`.
- Documentation (`docs/`, README text) and the derived `docs/evidence/*.json` are CC BY 4.0; see `LICENSE-docs`. Keep the authors, title, and repository link when reusing them.
- See [NOTICE](NOTICE) for third-party projects and the MiniWoB++ patches.
