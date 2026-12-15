# Study 1 · MiniWoB++ under controlled interface drift

This directory covers Study 1 only. It contains derived episode measurements for
Section 3.1 and Table 2, the seven task patches, and the autocomplete example
shown in Figure 2. Raw model requests, browser observations, screenshots and
databases stay outside this repository.

## Reproduce Table 2

From the repository root, run the following command with Python 3.12.
It uses only the standard library and works offline without a GPU, model key,
browser or running GuideKeeper server.

```sh
python docs/evidence/study1/reproduce.py
```

The script checks [file hashes](checksums.sha256), episode keys, matched triplets,
the autocomplete example and rollback snapshots. It prints the computed results,
compares them with [summary.json](summary.json) and exits with an error on mismatch.
[MANIFEST.json](MANIFEST.json) maps the paper to files and row selectors.

| Pool C strategy | Successful workflows | Mean seconds | Mean LLM calls | Mean prompt tokens |
| --- | ---: | ---: | ---: | ---: |
| `no_governance` | 41/105 (39.05%) | 27.53 | 3.10 | 3449.4 |
| `retirement_only` | 62/105 (59.05%) | 32.04 | 3.93 | 4060.7 |
| `full_governance` | 92/105 (87.62%) | 30.03 | 3.30 | 3696.5 |

Filter [episodes.csv](episodes.csv) to `stage=pool_c_post_approval` and group by
`strategy`. Count `workflow_success=True` over all 105 rows in each group.
Average `elapsed_seconds`, `requests` and `prompt_tokens` separately.
The Full Governance run for `miniwob.choose-list`, seed `116017`, ended in an
error. Its prompt token count is blank. The mean uses 384,437 tokens across
104 observed values. The other three metrics include all 105 rows.

Keep runs in their assigned strategy when the original instruction stays active.
Both governed strategies kept K0 for `read-table-2`. Retirement Only also kept
K0 for `buy-ticket`. Five tasks activated retirement and six activated K1.

## Study design

The seven tasks contribute 1,236 episodes. Each task uses separate seeds for
baseline, diagnosis and validation, evaluation, and rollback.

| Pool | Rows | How to read the results |
| --- | ---: | --- |
| A | 70 | Original interface with K0. 62 of 70 workflows succeeded. |
| B | 840 | 30 seeds per task × four conditions. K0 on and off yielded 75/210 and 114/210 successes. The other two conditions tested retirement and revision candidates. |
| C | 315 | 15 seeds per task × three strategies. Each triplet shares a task, seed and initial state hash. |
| R | 11 | One check per activated change. All 11 restored the active v1 snapshot for their task. The integrity field on all 315 historical Pool C rows is valid. |

The paper reports DeepSeek-V4.1-Flash-1017. The recorded runtime alias was
`deepseek-flash`. Settings were temperature 0, 12 steps, 12 model calls,
512 output tokens per call and a 120-second wall-time budget. Duration uses
the observed elapsed time, including runs that exceeded the budget.

## Episode fields

Each row has a unique `run_id`. The combination of task, stage, strategy and
seed also identifies a row.

| Field | Meaning |
| --- | --- |
| `task_name` | MiniWoB++ task key shared with the task definitions. |
| `stage` | Pool and condition, listed in the manifest. |
| `strategy` | Assigned execution strategy or trial condition. |
| `seed` | Task initialization seed. |
| `widget_variant` | Original (`old`) or patched (`updated`) interface. |
| `initial_state_sha256` | Digest of the task-relevant initial state used for matching. |
| `snapshot_version` | Frozen knowledge version for this run, including candidate trials. |
| `snapshot_lifecycle` | Lifecycle of that snapshot, active or retired. |
| `snapshot_sha256` | Digest of the frozen knowledge snapshot. |
| `exposure` | Whether prepared requests contained the full instruction or omitted it. |
| `episode_status` | Terminal status. Task failures, budget exhaustion and errors count as unsuccessful. |
| `workflow_success` | Task-specific Boolean completion outcome used throughout Table 2. |
| `official_reward` | Native environment reward when available. It may give credit for partial work. |
| `elapsed_seconds` | Measured duration in seconds. |
| `requests` | Model requests issued, including a request that returned no response. |
| `prompt_tokens` | Total input tokens for the episode when recorded. |
| `integrity` | Recorded outcome of the evidence integrity check. |
| `run_id` | Opaque identifier that links the example below to an episode. |

## Figure 2 · Autocomplete

The [derived record for seed 69014](revisions/autocomplete-69014.json) links the
[console sample](../../../web/src/next/demo.ts) to three Pool B runs. Look up
`run_on.run_id`, `run_off.run_id` and `run_candidate.run_id` in the CSV.

| Comparison | Control | Treatment | Recorded comparison result |
| --- | --- | --- | --- |
| Diagnosis | K0 off, submitted `South Africa` | K0 on, submitted `So` | `failed`, `not_supported` |
| Version validation | K0 on, submitted `So` | K1 candidate, submitted `South Africa` | `passed`, `supported` |

The verdicts cover 17 eligible diagnostic pairs and 21 eligible validation
pairs respectively. Seed 69014 illustrates one pair in each comparison.
The approved click instruction became active as v2. Rollback restored v1.
In offline sample mode, append `?asof=v2` to the console URL to see the
post-activation state before rollback. The UI condenses the steps and uses
illustrative events and timestamps.

The canonical K0 text comes from registered v1. K1 is the validated candidate's
`target_content`, identical to registered v2. To check the UI against the
derived record, use Node 24 from the repository root.

```sh
node --test web/src/next/demo.test.ts
```

## Task definitions and patches

[Tasks](tasks.json) pins `upstream.repository` and `upstream.commit` to
[MiniWoB++ at 7fd85d7](https://github.com/Farama-Foundation/miniwob-plusplus/tree/7fd85d71a4b60325c6585396ec4f48377d049838).
Each entry in `tasks` gives the task key (`task_name`), relative patch path
(`patch`), expected SHA-256 of the patched HTML (`updated_html_sha256`),
original instruction (`k0`), proposed revision (`k1_candidate`) and completion
rule (`workflow_success`).

To inspect a change, apply its patch from the root of a clean checkout of
the pinned MiniWoB++ commit. For example, with `GUIDEKEEPER` set to the
absolute path of this repository, run the following commands on an LF checkout.

```sh
git apply "$GUIDEKEEPER/docs/evidence/study1/patches/choose-list.patch"
sha256sum miniwob/html/miniwob/choose-list.html
```

Compare the digest with `updated_html_sha256`. The offline script checks
the patch files themselves and requires no upstream checkout.
