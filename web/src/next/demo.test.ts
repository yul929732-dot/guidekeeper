import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  demoActive,
  demoActiveV2,
  demoCandidates,
  demoDecisions,
  demoPair,
  demoSnapshot,
  demoVersions,
} from "./demo.ts";

const evidence = JSON.parse(
  readFileSync(
    new URL(
      "../../../docs/evidence/study1/revisions/autocomplete-69014.json",
      import.meta.url,
    ),
    "utf8",
  ),
);

test("autocomplete instructions match the recorded versions and candidate", () => {
  const [candidate] = demoCandidates;
  assert.equal(demoSnapshot.content, evidence.k0);
  assert.equal(demoVersions[0].knowledge.content, evidence.k0);
  assert.equal(demoVersions[1].knowledge.content, evidence.k1);
  for (const { knowledge } of demoVersions) {
    assert.equal(
      createHash("sha256").update(knowledge.content).digest("hex"),
      knowledge.content_sha256,
    );
  }
  assert.equal(candidate.proposal.draft.target_content, evidence.k1);
  assert.equal(
    candidate.candidate_id,
    evidence.version_validation.candidate_id,
  );
  assert.equal(
    candidate.validation_id,
    evidence.version_validation.validation_id,
  );
  assert.equal(
    demoActiveV2.decision.request.candidate_id,
    candidate.candidate_id,
  );
  assert.equal(demoActiveV2.knowledge.content, evidence.k1);
  assert.equal(demoActive.pointer.version, evidence.final_active_version);
  assert.deepEqual(
    [...demoDecisions]
      .sort((a, b) => a.resulting_revision - b.resulting_revision)
      .map(({ decision_id, selected_version }) => [
        decision_id,
        selected_version,
      ]),
    evidence.decisions.map((d: typeof demoActive.decision) => [
      d.decision_id,
      d.selected_version,
    ]),
  );
});

test("the demo pair shows the diagnostic comparison", () => {
  assert.equal(demoPair.result.control.run_id, evidence.run_off.run_id);
  assert.equal(demoPair.result.treatment?.run_id, evidence.run_on.run_id);
  assert.equal(demoPair.comparison_status, evidence.diagnostic.status);
  assert.equal(
    demoPair.result.causal_effect,
    evidence.diagnostic.causal_effect,
  );
});
