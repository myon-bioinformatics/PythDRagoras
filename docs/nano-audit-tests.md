# Optional audit and sensitivity test environment

> 📜 **Historical record.** The root `pyproject.toml` is now the uv-tool project for `pythdragoras.py` (no dependency groups, no `uv.lock`), so the `audit-test` group below no longer exists in this repository. Tests run from Aoi's checkout (see the README). The measurement below is kept as it was on 2026-11-04.

`audit-test` is an opt-in, pytest-only dependency group for four complete existing
files: registration audit, score sensitivity, season sensitivity, and littlebit
survey. It is useful while editing those stdlib modules without installing the
numeric stack. It is **not** a replacement for the full suite, NumPy/Polars
oracles, Node tests, or CI. No tests, skips, plugins, conftest, workflows, or
runtime dependencies are changed.

## Use

From this repository, with an existing Aoi checkout (the normal conftest still
requires its cycles and source):

```sh
UV_PROJECT_ENVIRONMENT=build/audit-test/.venv uv sync --locked --only-group audit-test
AOI_ROOT=/absolute/path/to/Aoi UV_PROJECT_ENVIRONMENT=build/audit-test/.venv \
  uv run --locked --no-sync pytest -q \
  tests/test_registration_audit.py tests/test_score_sensitivity.py \
  tests/test_season_sensitivity.py tests/test_littlebit_survey.py
```

Keep `--no-sync` on subsequent `uv run` commands: an ordinary `uv run` may restore
the default project dependencies. Use the documented ordinary full-suite command
before submitting a change. The new group reuses the locked pytest; all ten
third-party lock records, versions, markers, sources, and hashes are unchanged.

## Local comparison (2026-11-04 UTC)

PythDRagoras source `9fb998c6db1be112cacda5d5963b9b751fd3c4e4`,
Aoi `157c67ce8b6f49008ad1063f1727f433d7ce4ab3`, Linux x86_64,
CPython 3.15.1, uv 0.13.5. The source above is the baseline before the two
metadata changes; the exact measured lock SHA is in the historical receipt below.

Six new environments and six separate initially empty uv caches, ordered
full/nano, nano/full, full/nano. All selected tests run in the same checkout;
plugin autoload remains enabled. Dependency preparation includes downloads and
installation, but Python acquisition and source cloning are outside the clock.

| Metric | Default full | audit-test |
| --- | ---: | ---: |
| Installed distributions | 8 | 5 |
| Environment regular-file bytes | 254,653,805 | 6,616,997 |
| Cache regular-file bytes | 254,627,152 | 6,589,076 |
| Install seconds, three samples | 7.511 / 8.262 / 4.603 | 6.703 / 3.008 / 3.842 |
| Install median seconds | 7.511 | 3.842 |
| Test process median seconds | 3.261 | 3.208 |

Environment logical regular-file length decreased by about 97.4%. These are not
physical disk or image sizes: hardlinks can share cache and environment bytes,
so their totals must not be added. Shared Python, stdlib, Aoi sources and OS
libraries remain installed and are excluded. No container isolation or CPU/RAM
limits were introduced.

Install time was lower in this local sample, but this is not a guaranteed
speedup or a CI-time claim. CDN/OS caches, network and host load were uncontrolled;
the first full install overlapped the end of a separate BlueProbe comparison.
All measured samples, including slower nano preparation, are retained. Test
process medians are close and do not establish meaningful execution speedup.

## Verification

- All six environments: 73 passed, no skip, 438 test calls total. Unique node
  IDs, all 219 setup/call/teardown outcomes per environment, rootdir/config and
  registered third-party plugin inventory match exactly.
- Real score-sensitivity CLI JSON and Markdown outputs are byte-identical in
  all six environments. Hashes are recorded. This is a deliberately bounded
  two-output fixture, not a claim that all research outputs were compared.
- `uv pip check --offline` succeeds in each environment. `uv lock --check
  --offline` succeeds. Initial offline lock preparation lacked NumPy metadata
  and failed; normal online lock resolution succeeded without changing any
  third-party records.
- Python 3.12.15 small environment also passes all 73 tests. The documented
  `uv run --locked --no-sync` command was additionally run offline on 3.15.1:
  73 passed, and the five-package inventory remained unchanged.
- Default full environment on Python 3.15.1: 478 passed / 71 skipped, exactly
  matching a clean baseline worktree. Of those skips, 69 need Node 26+ (local
  default Node is 24.22.1), one needs an original artifact ZIP, and one is an
  opt-in BLAS-dependent reconstruction. `HOLDOUT_SOURCE_PROVENANCE=report`
  matches the existing pull-request CI policy; strict provenance was not tested.
- NumPy/Polars are absent from the small environment. Collecting the existing
  `test_propositions.py` there fails with exit 2 and missing `polars`, rather
  than silently skipping a scientific oracle.
- The registration file has pre-existing early returns when a cycle sets.toml
  is absent. The actual pinned Aoi checkout used here has
  `cycles/c001-chunichi/sets.toml`; no new return or skip was introduced.

Main advanced during this work to `659f5c78187f228ba87320ebaf9e98ba72a7590b`
(the set-tokenizer change #37). The branch was fast-forwarded without conflicts.
Its two added tests and changed tokenizer do not overlap the four selected files
or dependency metadata. Revalidation on that source: 73 selected tests passed;
full suite and clean baseline both 480 passed / 71 skipped. Historical six-sample numbers remain pinned
to the earlier source and were not rewritten as newer measurements.

Raw samples, inventories, per-phase outcomes, node IDs and output hashes:
[Historical measurement receipt](#historical-measurement-receipt).
Reproducer: [`evidence/measure_audit_profile.py`](evidence/measure_audit_profile.py).
It refuses an existing output directory, retains logs and an incomplete summary
on failure, and uses explicitly supplied Python/Aoi paths. Subsequent hardening
sets `UV_PYTHON_DOWNLOADS=never`; the measured runs already used an existing
absolute Python executable, with no interpreter acquisition.

Other OSes, Python 3.11/3.13/3.14, whole-CI timing, physical disk savings and
repeated runtime throughput are not established by this experiment. CI and the
ordinary full dependency environment remain unchanged.

## Historical measurement receipt

This is the original 2026-11-04 result, retained unchanged, not a new run. The [original JSON at the historical commit](https://github.com/myon-bioinformatics/PythDRagoras/blob/f3910bf8e2ca5383ea5785a4214562d0b0c0a5c9/docs/evidence/nano-audit-tests.json) remains available for byte-level provenance. Reproduction still writes a fresh summary.json to the explicitly supplied output directory.

~~~toon
source: 9fb998c6db1be112cacda5d5963b9b751fd3c4e4
aoi_source: 157c67ce8b6f49008ad1063f1727f433d7ce4ab3
python: Python 3.15.1
uv: uv 0.13.5 (x86_64-unknown-linux-gnu)
lock_sha256: 4b5cc96fca0f67c7865687b0a45097e5336024049eee215b139e907efe335cd1
samples[6]:
  - mode: full
    install_seconds: 7.511423736999859
    test_seconds: 3.2605780379999487
    inventory[8]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: numpy,2.5.4
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: polars,2.0.0
      - [2]: polars-runtime-32,2.0.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 254653805
    cache_regular_file_bytes: 254627152
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
  - mode: nano
    install_seconds: 6.702773525000339
    test_seconds: 3.147046118000162
    inventory[5]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 6616997
    cache_regular_file_bytes: 6589076
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
  - mode: nano
    install_seconds: 3.0079286830000456
    test_seconds: 3.217358415000035
    inventory[5]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 6616997
    cache_regular_file_bytes: 6589076
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
  - mode: full
    install_seconds: 8.26212938100025
    test_seconds: 3.3424136000003273
    inventory[8]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: numpy,2.5.4
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: polars,2.0.0
      - [2]: polars-runtime-32,2.0.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 254653805
    cache_regular_file_bytes: 254627152
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
  - mode: full
    install_seconds: 4.60342706099982
    test_seconds: 3.1670564770001874
    inventory[8]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: numpy,2.5.4
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: polars,2.0.0
      - [2]: polars-runtime-32,2.0.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 254653805
    cache_regular_file_bytes: 254627152
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
  - mode: nano
    install_seconds: 3.842281635999825
    test_seconds: 3.207786947999921
    inventory[5]:
      - [2]: Pygments,2.21.0
      - [2]: iniconfig,2.3.1
      - [2]: packaging,"26.3"
      - [2]: pluggy,1.7.0
      - [2]: pytest,9.1.1
    venv_regular_file_bytes: 6616997
    cache_regular_file_bytes: 6589076
    collected: 73
    phases[219]:
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",setup,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",call,passed
      - [3]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",setup,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",call,passed
      - [3]: "tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",setup,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",call,passed
      - [3]: "tests/test_registration_audit.py::test_conflicting_assertions_are_rejected",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",setup,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",call,passed
      - [3]: "tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",setup,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",call,passed
      - [3]: "tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",setup,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",call,passed
      - [3]: "tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",setup,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",call,passed
      - [3]: "tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",setup,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",call,passed
      - [3]: "tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",setup,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",call,passed
      - [3]: "tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76",teardown,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",setup,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",call,passed
      - [3]: "tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games0]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games1]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games2]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games3]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_invalid_input[games4]",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size",teardown,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",setup,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",call,passed
      - [3]: "tests/test_score_sensitivity.py::test_cli",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_cli_without_site_packages",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference",teardown,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",setup,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",call,passed
      - [3]: "tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_rotate_and_ternary",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_core_results_are_integers",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_deterministic",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_way3_uses_link_history_only",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters",teardown,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",setup,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",call,passed
      - [3]: "tests/test_littlebit_survey.py::test_report_cli",teardown,passed
    nodeids[73]: "tests/test_registration_audit.py::test_posthoc_false_or_missing_is_unknown","tests/test_registration_audit.py::test_explicit_posthoc_is_posthoc","tests/test_registration_audit.py::test_preregistration_needs_pre_evaluation_evidence","tests/test_registration_audit.py::test_conflicting_assertions_are_rejected","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[None]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[ \\t\\n]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[True]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[False]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[1]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[0]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence7]","tests/test_registration_audit.py::test_preregistration_rejects_blank_or_non_text_evidence[evidence8]","tests/test_registration_audit.py::test_preregistration_keeps_explicit_text_evidence","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[ \\t\\n]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[True]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence2]","tests/test_registration_audit.py::test_invalid_preregistration_evidence_never_overrides_posthoc[evidence3]","tests/test_registration_audit.py::test_c001_current_metadata_does_not_guess_preregistration","tests/test_registration_audit.py::test_narrative_is_only_an_audit_lead","tests/test_registration_audit.py::test_all_machine_readable_registration_records_are_self_consistent","tests/test_registration_audit.py::test_classification_does_not_depend_on_successful_results","tests/test_registration_audit.py::test_real_c001_audit_sample_from_r72_r73_r76","tests/test_registration_audit.py::test_real_history_claim_does_not_override_machine_metadata","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RF]","tests/test_score_sensitivity.py::test_every_increment_matches_full_recomputation[RA]","tests/test_score_sensitivity.py::test_win_draw_loss_zero_floor","tests/test_score_sensitivity.py::test_orientation_exclusions_and_holdout","tests/test_score_sensitivity.py::test_invalid_input[games0]","tests/test_score_sensitivity.py::test_invalid_input[games1]","tests/test_score_sensitivity.py::test_invalid_input[games2]","tests/test_score_sensitivity.py::test_invalid_input[games3]","tests/test_score_sensitivity.py::test_invalid_input[games4]","tests/test_score_sensitivity.py::test_empty_exclusion_and_sample_size","tests/test_score_sensitivity.py::test_cli","tests/test_season_sensitivity.py::test_incremental_threshold_counts_match_full_scan_with_ties_and_negative_values","tests/test_season_sensitivity.py::test_finite_differences_extrema_and_integral_have_known_values","tests/test_season_sensitivity.py::test_input_is_preserved_and_peer_rates_do_not_mix_seasons","tests/test_season_sensitivity.py::test_holdout_does_not_change_selection_or_surface_or_year_folds","tests/test_season_sensitivity.py::test_year_block_excludes_every_team_of_that_year","tests/test_season_sensitivity.py::test_missing_years_and_metric_are_reported_without_bridging_gaps","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[duplicate]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[nonboolean]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[tie]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[no_reason]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_grid]","tests/test_season_sensitivity.py::test_rejects_invalid_definitions_and_inputs[bad_baseline]","tests/test_season_sensitivity.py::test_constant_outcome_is_undefined_not_zero_evidence","tests/test_season_sensitivity.py::test_cli_without_site_packages","tests/test_season_sensitivity.py::test_incomplete_league_is_not_silently_used_as_peer_reference","tests/test_season_sensitivity.py::test_2026_reference_rates_match_unrounded_counts_and_league_peer_means","tests/test_littlebit_survey.py::test_fwht_twice_returns_original_times_eight","tests/test_littlebit_survey.py::test_2d_fwht_twice_returns_original_times_64","tests/test_littlebit_survey.py::test_rotate_and_ternary","tests/test_littlebit_survey.py::test_core_has_no_multiplication_division_or_float","tests/test_littlebit_survey.py::test_core_results_are_integers","tests/test_littlebit_survey.py::test_deterministic","tests/test_littlebit_survey.py::test_way3_uses_link_history_only","tests/test_littlebit_survey.py::test_scenario_thresholds[Dense Object]","tests/test_littlebit_survey.py::test_scenario_thresholds[Thin Skeleton]","tests/test_littlebit_survey.py::test_scenario_thresholds[Hollow Ring]","tests/test_littlebit_survey.py::test_scenario_thresholds[High Noise Dark]","tests/test_littlebit_survey.py::test_scenario_thresholds[Low Contrast]","tests/test_littlebit_survey.py::test_scenario_thresholds[Multi Blob]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Dense Object]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Thin Skeleton]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Hollow Ring]","tests/test_littlebit_survey.py::test_shift_reduces_iou[High Noise Dark]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Low Contrast]","tests/test_littlebit_survey.py::test_shift_reduces_iou[Multi Blob]","tests/test_littlebit_survey.py::test_hollow_ring_keeps_hole_empty","tests/test_littlebit_survey.py::test_isolated_noise_rejection_matters","tests/test_littlebit_survey.py::test_report_cli"
    plugins: []
    output_sha256:
      score.json: fc19d455585aa84dc2c239f3deb94080b317ae969d1c9a6eadf6ed7c466b9d0f
      score.md: 49b8bf1bba5e1a7b0abcf07e0ed3453020361268f8589e81d2f0deb98bb60565
complete: true
~~~
