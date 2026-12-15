# Limitations

- The WorkArena CLI example contains one descriptive K-on/K-off pair. Both sides reached
  native reward 1 with four legal actions and five observations; the pair is not
  a causal experiment. `causal_isolation=unverified` and `causal_effect=unknown`.
- The WorkArena example has zero verified golden cases.
- The historical pair ran on a shared WorkArena instance. The instance state was
  not reset for a controlled replay, so the pair supports description only.
- Model identifiers in the configs are runtime aliases. The provider may change
  the underlying weights; results are not guaranteed to reproduce bit-for-bit.
- The offline console illustrates [one Study 1 example](evidence/study1/revisions/autocomplete-69014.json)
  with condensed steps, simulated events and relative timestamps. Use the
  [episode measurements](evidence/study1/episodes.csv) for the paper statistics.
- Raw traces, SQLite indexes, screenshots, and instance records are withheld.
  The public artifact can verify the derived result, not reconstruct the run.
- The console is a local research tool, not a multi-user service. It has no
  authentication; do not expose it to an untrusted network.
