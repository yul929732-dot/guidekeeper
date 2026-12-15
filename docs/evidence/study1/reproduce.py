"""Recompute Study 1 from the published CSV with the Python standard library."""

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
ARMS = ("no_governance", "retirement_only", "full_governance")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(name):
    return json.loads((ROOT / name).read_bytes())


def check_files(tasks, case_path):
    expected = {"episodes.csv", "tasks.json", case_path, *(t["patch"] for t in tasks)}
    lines = (ROOT / "checksums.sha256").read_text(encoding="utf-8").splitlines()
    digests = {name: digest for digest, name in (line.split("  ", 1) for line in lines)}
    require(digests.keys() == expected, "Checksum list does not match the evidence files")
    for name, digest in digests.items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == digest, f"SHA-256 mismatch in {name}")


def check_case(case, tasks, by_id):
    task = tasks[case["task_name"]]
    require(case["k0"] == task["k0"] and case["k1"] == task["k1_candidate"], "Instruction mismatch")
    for key, stage in (
        ("run_on", "diag_kon"),
        ("run_off", "diag_koff"),
        ("run_candidate", "cand_revise"),
    ):
        run = case[key]
        row = by_id[run["run_id"]]
        for field in ("task_name", "seed", "initial_state_sha256"):
            require(row[field] == str(case[field]), f"{key} differs on {field}")
        require(row["stage"] == "pool_b_" + stage, f"Unexpected stage for {key}")
        for field in ("exposure", "workflow_success", "requests", "prompt_tokens"):
            require(row[field] == str(run[field]), f"{key} differs on {field}")
        require(
            float(row["official_reward"]) == run["official_reward"], f"Reward mismatch for {key}"
        )
    for key, control, treatment in (
        ("diagnostic", "run_off", "run_on"),
        ("version_validation", "run_on", "run_candidate"),
    ):
        comparison = case[key]
        require(comparison["control_run_id"] == case[control]["run_id"], f"Wrong control for {key}")
        require(
            comparison["treatment_run_id"] == case[treatment]["run_id"],
            f"Wrong treatment for {key}",
        )


def counts(rows):
    return {"success": sum(r["workflow_success"] == "True" for r in rows), "total": len(rows)}


def table_row(rows):
    result = counts(rows)
    tokens = [int(r["prompt_tokens"]) for r in rows if r["prompt_tokens"]]
    return {
        **result,
        "success_percent": round(100 * result["success"] / result["total"], 2),
        "mean_duration_s": round(mean(float(r["elapsed_seconds"]) for r in rows), 2),
        "mean_llm_calls": round(mean(int(r["requests"]) for r in rows), 2),
        "mean_prompt_tokens": round(mean(tokens), 1),
        "prompt_token_observations": len(tokens),
    }


def reproduce():
    manifest = read_json("MANIFEST.json")
    task_list = read_json("tasks.json")["tasks"]
    tasks = {t["task_name"]: t for t in task_list}
    case_path = manifest["figure_2"]["record"]
    check_files(task_list, case_path)
    with (ROOT / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    by_id = {r["run_id"]: r for r in rows}
    keys = {(r["task_name"], r["stage"], r["strategy"], r["seed"]) for r in rows}
    require(len(by_id) == len(rows) == len(keys), "Duplicate run ID or episode key")
    require(len(tasks) == 7 and {r["task_name"] for r in rows} == tasks.keys(), "Task mismatch")
    check_case(read_json(case_path), tasks, by_id)

    stages = defaultdict(list)
    for r in rows:
        require(
            r["integrity"] == "valid" and r["workflow_success"] in ("True", "False"), r["run_id"]
        )
        stages[r["stage"]].append(r)
    pools = manifest["section_3_1"]["stages_by_pool"]
    require(stages.keys() == {s for group in pools.values() for s in group}, "Unexpected stages")
    pool_c = stages[manifest["table_2"]["stage"]]
    triplets = defaultdict(list)
    for r in pool_c:
        triplets[r["task_name"], r["seed"]].append(r)
    require(Counter(t for t, _ in triplets) == {t: 15 for t in tasks}, "Expected 15 seeds per task")
    for key, runs in triplets.items():
        require(Counter(r["strategy"] for r in runs) == Counter(ARMS), f"Unmatched arms at {key}")
        require(
            len({r["initial_state_sha256"] for r in runs}) == 1, f"Initial states differ at {key}"
        )

    baseline = {
        r["task_name"]: r["snapshot_sha256"] for r in pool_c if r["strategy"] == "no_governance"
    }
    restored = sum(
        r["snapshot_version"] == "1"
        and r["snapshot_lifecycle"] == "active"
        and r["snapshot_sha256"] == baseline[r["task_name"]]
        for r in stages["pool_r_post_rollback"]
    )
    return {
        "episodes": len(rows),
        "pools": {p: sum(len(stages[s]) for s in group) for p, group in pools.items()},
        "pool_a": counts(stages["pool_a_pre_drift"]),
        "pool_b": {s: counts(stages[s]) for s in pools["B"]},
        "pool_c": {arm: table_row([r for r in pool_c if r["strategy"] == arm]) for arm in ARMS},
        "missing_prompt_tokens": [
            {"task": r["task_name"], "seed": int(r["seed"]), "strategy": r["strategy"]}
            for r in rows
            if not r["prompt_tokens"]
        ],
        "pool_r_restored": restored,
    }


if __name__ == "__main__":
    actual = reproduce()
    print(json.dumps(actual, indent=2))
    require(actual == read_json("summary.json"), "Computed values differ from summary.json")
    print("Study 1 checks passed.")
