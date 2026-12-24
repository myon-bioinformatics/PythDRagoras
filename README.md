# PythDRagoras

🌐 [GitHub Pages](https://myon-bioinformatics.github.io/PythDRagoras/) · 🏠 [Portfolio](https://myon-bioinformatics.github.io/)

<p align="center">
  <img src="https://myon-bioinformatics.github.io/PythDRagoras/icon.png" alt="PythDRagoras icon" width="160" />
</p>

[Icon](https://myon-bioinformatics.github.io/PythDRagoras/icon.png) · [Favicon](https://myon-bioinformatics.github.io/PythDRagoras/favicon.png)

> Propositions, precedents, objections.
>
> Tests explanations as propositions with counterexamples, rule search and sensitivity analysis for NPB baseball outcomes. Split out from Aoi's pythdragoras/ (git subtree).

![PythDRagoras](https://github.com/myon-bioinformatics/Aoi/raw/main/docs/images/pythdragoras.webp)

*Concept image (a figure for sharing the idea; not the actual data or HTML structure)*

## Role in Aoi

**Propositions, proofs and coordinate decomposition.**

The standalone stdlib `pythlib.conditions` module exposes `compare_condition(facts, {"col": "elapsed", "op": ">=", "value": 3600})`. It returns `True`, `False`, or `None` (missing/null observation), rejects invalid or incompatible data, and is checked against the six native comparisons in the existing Polars proposition adapter. Boolean and numeric values are not coerced. Finite-set conditions use the same declaration: `{"col": "observed", "op": "intersects", "value": [10, 20]}` checks for a common member; `contains_all` checks that every required member is present. Lists, tuples, sets and frozensets are accepted, with scalar or ordered composite IDs (including JSON arrays), no Boolean/numeric coercion, and order/duplicate-independent membership. Missing/null observations remain unknown; an empty collection is a known observation, and an empty target is vacuously contained. `disjoint` checks that no member is shared; `set_equals` checks exact set membership. For a *required nonempty* finite universe U and an observed set O, `covers_nonempty` evaluates `U != empty and (U - O) == empty`; an empty U is **False** (not an exception or a vacuous success), a missing O with nonempty U is **None**, and an observed O missing any required ID is **False**. This does not reject unexpected IDs in O; add an independently named `set_equals` condition when exact membership is required. It changes neither the standard mathematical vacuity of `contains_all` nor invalid-declaration errors. `compare_conditions(facts, {"coverage": {"col": "observed", "op": "contains_all", "value": [10, 20]}, "forbidden_absent": {"col": "observed", "op": "disjoint", "value": [99]}})` returns independent named results from one existing facts object, preserving unknown (`None`). Empty declarations, blank IDs and invalid rules raise; there is no implicit aggregate verdict or evidence acquisition. Evidence validity and nonempty required domains remain caller contracts. Logical formula evaluation and acquisition remain with their respective owners; no new runtime dependency.

For ordered histories or routes, use `{"col": "visited", "op": "sequence_equals", "value": ["🏠", "🏫", "🏠"]}`. Unlike `set_equals`, this compares the sequence itself, preserving order and repeated visits, without generating indexed composite IDs at the consumer. Lists and tuples (including nested JSON arrays) share the same typed member semantics; unordered collections, invalid members and nonfinite numbers are rejected. Missing/null observations are `None`, while two explicitly empty sequences compare equal. For required journeys, declare the nonempty expected path independently and retain the evidence-validity/success checks; this operator does not acquire observations or certify a run.

`pythlib.conditions.set_cover_min(universe, candidate_sets, limit=None)` selects finite named sets covering a declared universe. It uses exact minimum-cardinality search for up to 18 candidates by default, with deterministic lexical ties; larger instances report `method: greedy`, not an optimality guarantee. An impossible full cover reports uncovered IDs and the best attainable coverage; empty sets and unique membership are explicit. This is set optimization, not a truth verdict. Transferred from OnTautoLogy; no analysis dependency.

The installed package or source checkout also exposes these same APIs through
the existing CLI (one JSON request on stdin, one JSON response on stdout):

```sh
printf '%s\n' '{"facts":{"observed":["a","b"]},"conditions":{"coverage":{"col":"observed","op":"covers_nonempty","value":["a","b"]}}}' | pythdragoras conditions
printf '%s\n' '{"universe":["a","b"],"candidate_sets":{"both":["a","b"],"one":["a"]}}' | pythdragoras set-cover
```

These commands import `pythlib.conditions` lazily. The existing standalone
numerical commands still work with only `pythdragoras.py`. JSON input is bounded
to 1 MiB and duplicate keys, nonfinite values, invalid declarations and extra
request fields are refused. Conditions preserve true/false/null without an
aggregate gate. Set-cover uses the existing fixed exact/greedy cutoff and
reports uncovered IDs. A proposed cover is not proof of equivalent test
coverage or authorization to skip CI; the orchestrator must establish evidence
scope, prerequisites and required obligations.


`pythlib.finite_partition.partition_signatures(signatures, width=...)` partitions supplied Boolean signatures into ordered row-index regions. It preserves repeated observations and empty regions, supports widths 0–8 without dependencies, and has an independent truth-table oracle plus a Lean membership/uniqueness model. See [finite partition verification](docs/formal-verification.md#finite-boolean-signature-partitions).

| Challenges | Approach | Outcomes & value |
|---|---|---|
| Explanations are often ambiguous | 1. State propositions and draw diagrams | Understanding through figures and text |
| Diagrams and concepts are hard to grasp | 2. Search for conditions | Try conditions by changing them |
| The verification procedure is unclear | 3. Run sensitivity analysis | Prompts for further thinking |

Topics: mathematics, visualization, education support

## Overview

PythDRagoras is a tool that writes explanations as "if A then B" propositions and always verifies them with counterexamples and objections laid out side by side. Its aim is less to produce answers than to find where explanations fall short.

- **Propositions and "objection" (異議あり)**: judged in four forms: the original proposition, contrapositive, converse, and inverse. Judgement criteria are declared before seeing results, and if there is even one counterexample, counterexamples are listed even when the verdict is "supported" ("Propositions and "objection"" below).
- **Condition search**: exhaustively searches combinations of candidate conditions and ranks them by how well they predict the target state (`pythlib/rule_search.py`).
- **Sensitivity analysis**: examines changes when metrics, weights, and boundaries, or per-game runs scored and allowed, are varied (`pythlib/season_sensitivity.py`, `pythlib/score_sensitivity.py`).
- Exclusions require a reason, and what was excluded and why is kept in the results. External assertions are registered as claims, not observations.

The philosophy is in Aoi's [docs/PythDRagoras.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/PythDRagoras.md), and the proposition spec in [docs/propositions.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/propositions.md).
This repository was split out from the [Aoi](https://github.com/myon-bioinformatics/Aoi) subproject [`pythdragoras/`](https://github.com/myon-bioinformatics/Aoi/tree/main/pythdragoras) (see "Relationship with Aoi" below).

## Installation and usage

### Generic single file (`pythdragoras.py`)

`pythdragoras.py` is the domain-independent edition: standard library only, and the file runs on its own (copy it anywhere, or `curl` it). It holds no season, NPB or cycle logic.

| | |
|---|---|
| 🧮 `metrics` / `classification_metrics` | TP / FP / FN / TN diagnostics (the same definition as `pythlib/propositions.py`; a test keeps them identical) |
| 🎲 `binom_tail`, `run_tail`, `markov_run_tail` | How unusual a count or a run is |
| ✂️ `apply_exclusions(rows, exclude, key="season")` | Exclusions need a reason; returns what was removed and why (plain rows or a polars frame) |
| 🧱 `littlebit` / `reconstruct` | LittleBit: low rank × sign binarization × scales by alternating least squares |
| 📐 `regularized_lstsq`, `project_on_linear_vertex_basis` | Regularized least squares on the existing `lstsq`, and projection of vertices onto a caller-supplied linear basis |
| 📐 `linear_basis_vertices`, `vertex_normals` | Vertices from basis coefficients, and area-weighted unit normals. No model weights or renderer |
| 📐 `convert_basis_coefficients`, `barycentric_landmarks` | Move coefficients between two caller-supplied linear bases, and evaluate landmarks as weighted vertex averages |
| 📐 `pinhole_project`, `pinhole_intrinsics_from_image` | Project world points with a caller-supplied pinhole camera, and estimate focal length from image size |
| 📏 `overlap_bounds`, 🔝 `mcc_upper`, 🔢 `to_bits` / `or_counts` | Approximate row overlaps with a Cauchy–Schwarz error width, an MCC upper bound for count intervals, popcount counting |

```bash
python pythdragoras.py 16 0 56 72                     # metrics (TP FP FN TN); also bayes / expected / pythagorean
echo '[[1,0,1],[0,1,1],[1,1,0]]' | python pythdragoras.py littlebit --rank 2
uv tool install . && pythdragoras 16 0 56 72
# Or: uv tool install git+https://github.com/myon-bioinformatics/PythDRagoras.git
```

The separate `pythlib/gradient_optimization.py` module is also usable on its own, with only the standard library. For numerical minimization, supply a callable that returns a scalar objective value and its analytic gradient. The optimizer accepts an initial coordinate vector and returns a status, final coordinates, and the accepted-step trace. A plateau or a stalled line search is not convergence.

```python
from pythlib.gradient_optimization import minimize_gradient

result = minimize_gradient(lambda x: ((x[0] - 2)**2, (2 * (x[0] - 2),)), [0], step_size=0.5)
assert result['converged'] and result['coordinates'] == [2.0]
```

The result retains the existing `aoi-gradient-minimization/1` wire format.



### Unit bases and matrix approximations

`matrix_approximation(matrix, rank=..., max_abs_error=...)` uses the existing
single-file `svd()` and returns a bounded (1..64 per axis) typed factor record
with shape, U, singular values and Vt plus the **observed** maximum absolute
reconstruction error and an explicit acceptance flag. `restore_matrix_factors`
reuses the existing matrix multiplication; it validates shape, finite values
and both bases. Zero matrices retain their dimensions with no factors.

~~~python
from pythlib.matrix_factors import matrix_approximation, restore_matrix_factors
source = [[1, 2], [2, 4]]
trial = matrix_approximation(source, rank=1, max_abs_error=1e-10)
preview = restore_matrix_factors(trial["factors"]) if trial["accepted"] else source
~~~

`identity_matrix(n)` and `unit_vector(n, i)` generate exact standard bases.
`matrix_approximation_view(source, trial)` checks the stored factor record and
recomputes its measured error against the supplied source before exposing both
arrays and the acceptance flag. It is renderer-neutral, and never silently
replaces the source. These APIs remain bounded to 64 dimensions.

The adapter lives in `pythlib/matrix_factors.py`; the historically frozen single-file solver and its Aoi evidence hashes remain unchanged. The original remains authoritative. SVD truncation is not lossless compression,
and a measured error is not a general certified bound. Discrete grid categories
or exact scientific/CI evidence must not be changed by this optional projection.
Do not assume factors occupy fewer bytes for small or high-rank matrices:
compare actual serialized costs. LittleBit's separate sign/scale approximation
remains available through `littlebit` / `reconstruct`. ascii_artist owns grid
structure and drawing; TalkCompress and CCCC own reversible numeric packets and
verified byte storage. No sibling import or rendering here.

The LittleBit here is pure Python (one-sided Jacobi SVD) for matrices up to a few hundred rows and columns. `pythlib/littlebit_prune.py` is the numpy version used inside the analysis; tests check that both give the same approximation. Errors exit 2 (`pythdragoras -1 0 0 0`: counts must be nonnegative integers).

The season analysis and the rest of the repository need Python 3.12+ (✅ 3.12 confirmed by SHA comparison / 🧪 built and tested on the newest 3.x / ⭐ recommended: the newest 3.x) and [uv](https://docs.astral.sh/uv/); 📦 there are no runtime dependencies (`pythdragoras.py` is standard library only); 🧮 polars and numpy for `pythlib/` are not in `pyproject.toml` (it packages `pythdragoras` and `pythlib` with no dependency groups and no runtime dependencies); pass them with `uv run --with` as below, or use Aoi's `runtime` group (ortools is not used).

```bash
git clone https://github.com/myon-bioinformatics/PythDRagoras.git
cd PythDRagoras
uv run --with polars --with numpy python pythlib/season.py --help
```

Analysis inputs (cycle data `cycles/`, etc.) live in Aoi. Paths are resolved and passed in by the caller (Aoi's `aoi_paths.py`). The littlebit CLIs take `--cycle-dir`, or `--root` / `AOI_ROOT` and `AOI_RESEARCH_CYCLE`, and do not search for the layout. Actual command examples are in "Detailed spec and research usage" later on.

## Layout

Layout: the standalone single-file module `pythdragoras.py` sits at the top beside `conftest.py`. All sub-feature modules (`gradient_optimization.py`, general-purpose modules, and NPB / season-specific analysis) live in the `pythlib/` package, and helpers live in `scripts/`. Modules import siblings via `pythlib` (`from pythlib import ...`), and scripts under `pythlib/` add the repository root to `sys.path` when run directly; inside Aoi, `"pythdragoras"` is on pytest's `pythonpath`.

| File | Contents |
|---|---|
| `pythdragoras.py` | Generic single file, standard library only (see above) |
| `pythlib/gradient_optimization.py` | Standalone gradient minimization library, standard library only |
| `pythlib/season.py` | CLI that verifies residuals, rank bias, and propositions from the season table (`cumulative_test`, `rank_test`, `summary_markdown`; re-exports the generic `apply_exclusions` and tails) |
| `pythlib/propositions.py` | Propositions, counterexamples, objections (spec in [docs/propositions.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/propositions.md)) |
| `pythlib/sets.py` | Names the conditions of registered propositions as sets, and judges ∩, ∪, ¬ expressions as propositions |
| `pythlib/rule_search.py` | Exhaustively searches combinations of conditions ("or" of "and" groups) Input is projected JSONL rows; no Polars runtime. The explicit bitset backend needs only stdlib. |
| `pythlib/season_sensitivity.py` | Sensitivity search varying annual-stat metrics, weights, and boundaries (standard library only) |
| `pythlib/score_sensitivity.py` | Sensitivity analysis varying per-game runs on one axis only (incremental updates) |
| `pythlib/littlebit_approx.py`, `pythlib/littlebit_prune.py`, `pythlib/littlebit_holdout.py` | Search that turns latent patterns of a candidate 0/1 matrix into candidate conditions, and its verification (experimental) |
| `pythlib/littlebit_survey.py` | Image region and centroid estimation using the canonical integer kernels (experimental) |
| `pythlib/littlebit_jev_3way_survey.py`, `pythlib/littlebit_jev_5way_survey.py`, `pythlib/survey_holdout.py`, `pythlib/adaptive_fingerprint.py`, `pythlib/bit_representation.py`, `pythlib/boundary_twins.py`, `pythlib/boundary_synthesis.py`, `pythlib/observable_choice.py`, `pythlib/robust_observation.py`, `pythlib/instance_scene.py`, `pythlib/stream_phase_report.py` | Research engines moved from Ironmate (experimental): [3-Way](docs/three-way-survey.md) · [5-Way](docs/five-way-survey.md) · [adaptive fingerprint](docs/adaptive-fingerprint.md) · [bounded-error sensing](docs/robust-observation.md) · [instance scene](docs/layer21-instance-scene.md) · [stream adapters](docs/stream-phase-adapters.md) |
| `pythlib/bitwise_surrogate.py` | Bitmask evaluator for candidate rules (`evaluate_fast`). Packs the conditions once and rechecks `rule_search` results and proposition antecedents with the same truth values (nulls stay undetermined). From a false-positive row it proposes a forbidden (NOT) condition as the next proposition to test; it never changes a verdict. `rule_relation` / `audit_rules` (`--audit`) say whether two rules are exclusive, contained in each other, or only overlap, and what the rows show. The dropped repair and the measurements are in [docs/bitwise-surrogate-repair.md](docs/bitwise-surrogate-repair.md) |
| `pythlib/registration_audit.py` | Audits provenance labels (pre-registered or posthoc) |
| `pythlib/next_seeds.py` | Lays out judgements of the original proposition and its converse and shows seeds for next propositions (not a judgement) |

Main functions in `pythlib/season.py` and others:

| Function | Contents |
|---|---|
| `apply_exclusions` (`pythdragoras.py`) | Applies seasons excluded from analysis. Exclusions without a reason are rejected, and what was excluded and why is kept in the results |
| `cumulative_test` | Turns the cumulative deviation from expected winning percentage into a z value (both fixed and variable exponent) |
| `rank_test` | How unusual a bias toward low ranks is. Shows comparisons with the null hypothesis (each season independent and uniform) and with all teams' actual records side by side |
| `summary_markdown` | Verification record. Does not write causes. Lists the status of competing hypotheses |
| `pythlib/propositions.py` | Propositions, counterexamples, objections (spec in [docs/propositions.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/propositions.md)) |
| `pythlib/littlebit_approx.py` | Turns latent patterns of a candidate 0/1 matrix into candidate conditions (search; judgement is `pythlib/rule_search.py`) |

## Tests

[Historical performance evidence: Cache the set-expression token boundary](#cache-the-set-expression-token-boundary).

[Formal rule checks](docs/formal-verification.md) prove satisfiability and the
soundness of implication/exclusivity for the bitmask rule fragment. Independent
set-based tests connect those statements to the actual Python implementation.

Cycle data (`cycles/`), `scripts/`, and SakAnalytics stay in Aoi. They are not copied; CI resolves Aoi's main at run time and checks it out. Locally, use main.

```bash
git clone https://github.com/myon-bioinformatics/Aoi.git .test-deps/aoi
git -C .test-deps/aoi checkout main
rm -rf .test-deps/aoi/pythdragoras && mkdir .test-deps/aoi/pythdragoras
git archive HEAD | tar -x -C .test-deps/aoi/pythdragoras
git -C .test-deps/aoi add -A pythdragoras
(cd .test-deps/aoi && uv run --locked pytest -q -c pyproject.toml pythdragoras/tests)
```

The root `pyproject.toml` packages `pythdragoras.py` and `pythlib/` directly for `uv tool install .`; no builder copy is needed. Tests run in Aoi's environment (pytest, polars, numpy from Aoi's `uv.lock`) with this tree in place of Aoi's `pythdragoras/`. CI (`.github/workflows/ci.yml`) does the same on Python 3.12–3.15. An empty `AOI_REF` resolves `refs/heads/main`. The resolved SHA is left in the job summary.

🐺🎭 In CI that suite runs once, inside Err-o-RoadRunner's sentinel (`erroroadrunner.py run --timeout 300`): a hang is stopped before the 10-minute job limit with its last words kept, and the exit code stays pytest's. The declared propositions (`finishes`, `not_hung` required; `keeps_talking` reported) are gated by NagoyAction's `role-report`, judged by this checkout's own `pythlib/conditions.py`; facts and the role report are kept as the `sentinel-py3.x` artifact. The providers follow main under `.test-deps/sentinel/`.

The optional `audit-test` environment ([record](docs/nano-audit-tests.md)) ended when the root `pyproject.toml` became the tool project; the record stays as the 2026-11-04 measurement.

- Tests receive Aoi only through `AOI_ROOT` (the one env var CI sets). `conftest.py` appends the import paths Aoi's `aoi.py` gives (`aoi.environment()`, Aoi's pytest `pythonpath`) after this repository, so SakAnalytics imports by name; PythDRagoras names no sibling directory and `PYTHONPATH` is not set. Tests ask Aoi's `aoi_paths.py` for data locations. No `aoi_paths.py` is kept in this repository.
- If `AOI_ROOT` doesn't point to Aoi, pytest stops at the start and gives the reason.
- 🗂️ Test files: mostly one per module (`tests/test_<module>.py`; `test_standalone_examples.py` = the single file `pythdragoras.py`, `test_pythdragoras.py` = `pythlib/season.py`), plus 🌐 `tests/test_fleet.py` for cross-repository contracts (vendor lock, parent pins, CI setup, Node entries, launcher contract), which calls the parent's shared checks `vendor/fleet_check.py` (pinned in `vendor.lock.json`).
- There are no runtime dependencies; polars and numpy (for `pythlib/`) come from Aoi's `uv.lock` when tests run (ortools is not used).
- In addition, tests use Aoi at `AOI_ROOT`.
  - SakAnalytics: `tests/test_propositions.py:195` (`sakanalytics`, put on the path by `conftest.py`).
  - Aoi's `scripts/`: `tests/test_c001_replay_compare.py:7` (`compare_c001_replay`) and `tests/test_c001_exploratory_candidates.py:14` (`check_c001_exploratory_candidates.py`).
  - `tests/test_no_sibling_imports.py` confirms that no other Aoi sibling subprojects or `scripts/` are used (the three above are known exceptions).

## Relationship with Aoi

This repository was split out from the [Aoi](https://github.com/myon-bioinformatics/Aoi) subproject [`pythdragoras/`](https://github.com/myon-bioinformatics/Aoi/tree/main/pythdragoras).
The parent is Aoi (Aoi's parent is [myon-bioinformatics](https://github.com/myon-bioinformatics/myon-bioinformatics)). It is registered in Aoi's [`child-heads.json`](https://github.com/myon-bioinformatics/Aoi/blob/main/child-heads.json), and its tree equals Aoi's `pythdragoras/` at registration time (including `.github/`, `pyproject.toml`, `conftest.py`, `.gitignore`, and this README). It syncs with `git subtree` ("Syncing with Aoi" below; the full procedure is in Aoi's [docs/child-repositories.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/child-repositories.md)).
This README is the same file as Aoi's `pythdragoras/README.md`. Links to documents and data inside Aoi are written as GitHub URLs so they open from either place.

### Cycle paths

`aoi_paths.py` lives in only one place, Aoi's top level (not in this repository). `pythlib/littlebit_approx.py` and `pythlib/littlebit_holdout.py` do not guess the layout. The cycle folder is passed with `--cycle-dir`. When omitted, use `--root` or the `AOI_ROOT` environment variable plus the `AOI_RESEARCH_CYCLE` environment variable (`<root>/cycles/<name>`).

Aoi owns the historical LittleBit source and review snapshots in `cycles/c001-chunichi/outputs/exploratory/littlebit-holdout/holdout.provenance.json`. This repository validates the saved input and artifact digests, uses its canonical live modules, replays every frozen model and scores the original folds, and exercises freshly fitted synthetic regressions. Exact reconstruction of the historical output remains opt-in because its original BLAS/CPU configuration was not recorded. Source-only changes do not rebaseline the research or require a new hash declaration.

### Syncing with Aoi

This repository is a subtree of Aoi's `pythdragoras/`. No files are excluded, and the tree of Aoi's `pythdragoras/` equals this repository's tree. Inside Aoi, `pythdragoras/.github/` does not run (GitHub reads only the repository root's `.github/`), and `pythdragoras/conftest.py` checks `AOI_ROOT` the same way under Aoi's pytest.

- The history was split out from `pythdragoras/` in Aoi `85243d6d1285e3bf4667e1447308543c7d648ab7` (main, the merge commit of #51) with `git filter-branch --subdirectory-filter pythdragoras` (head `12522c890e64313005e2bb3cad07d90365d4cf60`, tree `873bd0d947a99da043e314cb11762189540c6b98`). This is because `git subtree split --prefix=pythdragoras` in git 2.47.3 stopped at 506 of Aoi's 585 commits and returned an old head from 10/4 ([gh_identity#74](https://github.com/myon-bioinformatics/gh_identity/issues/74)).
- This history is not connected to Aoi's history, so a join is added to Aoi once (Aoi PR #52). A squash commit with this repository's main commit in `git-subtree-split:` (tree equal to this repository) becomes the second parent of a merge that doesn't change Aoi's tree. After the join, `git subtree` starts from it, so it doesn't walk the range where #74 stops.
- The join must remain as the second parent. Aoi PRs containing a join are merged with a merge commit, not squashed (squashing drops the second parent and `git subtree pull` and `split` stop).
- The `git-subtree-split:` commit must be on this repository's main. When squash-merging a PR here changes main's sha, a join with the same tree is re-added in Aoi.

Child → Aoi (on a branch made from Aoi's main):

```bash
git subtree pull --prefix=pythdragoras https://github.com/myon-bioinformatics/PythDRagoras.git main --squash
test "$(git rev-parse HEAD:pythdragoras)" = "$(git rev-parse FETCH_HEAD^{tree})"   # when Aoi has no unsynced changes
```

Aoi → child (on Aoi's main):

```bash
git fetch https://github.com/myon-bioinformatics/PythDRagoras.git main   # bring the split's starting commit local
git subtree split --prefix=pythdragoras -b sync/pythdragoras
test "$(git rev-parse sync/pythdragoras^{tree})" = "$(git rev-parse HEAD:pythdragoras)"
git push https://github.com/myon-bioinformatics/PythDRagoras.git sync/pythdragoras:refs/heads/<new-branch>
```

- Open a PR to this repository from the pushed branch. After merging, do the "child → Aoi" pull in Aoi to reattach Aoi's starting point to this repository's main (squash merges don't keep the split commits on main).
- Until gh_identity#74 is fixed, gh_identity's `subtree-sync --write` is not used against Aoi. Use only the plan without `--write`, and check tree equality with the `test` above.
- Aoi's `scripts/check_child_heads.py --fail-on-diff` compares the tree of the sha registered in Aoi's `child-heads.json` with Aoi's `pythdragoras/`.

## Related subprojects

Each subproject of the parent [Aoi](https://github.com/myon-bioinformatics/Aoi) is its own repository. They are listed with their location in Aoi (subtree). The list and registration details are in Aoi's [docs/child-repositories.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/child-repositories.md).

| Repository | Location in Aoi | Role |
|---|---|---|
| [BlueProbe](https://github.com/myon-bioinformatics/BlueProbe) | [`blueprobe/`](https://github.com/myon-bioinformatics/Aoi/tree/main/blueprobe) | Observation and extraction (reads saved HTML/CSS/DOM and records what is there) |
| [QueRyu](https://github.com/myon-bioinformatics/QueRyu) | [`queryu/`](https://github.com/myon-bioinformatics/Aoi/tree/main/queryu) | Fetching and building observation datasets (caches with provenance) |
| [SakAnalytics](https://github.com/myon-bioinformatics/SakAnalytics) | [`sakanalytics/`](https://github.com/myon-bioinformatics/Aoi/tree/main/sakanalytics) | Metrics and statistics from observation data (team × season metrics, outlook for remaining games) |
| **PythDRagoras** (this repository) | [`pythdragoras/`](https://github.com/myon-bioinformatics/Aoi/tree/main/pythdragoras) | Verifying explanations (propositions, counterexamples, objections) |
| [NagoyAction](https://github.com/myon-bioinformatics/NagoyAction) | [`nagoyaction/`](https://github.com/myon-bioinformatics/Aoi/tree/main/nagoyaction) | Pipeline execution and automation (the same definition locally and on GitHub Actions) |
| [DRAgoWing](https://github.com/myon-bioinformatics/DRAgoWing) | [`dragowing/`](https://github.com/myon-bioinformatics/Aoi/tree/main/dragowing) | Figures and reports (Plotly.js HTML, the four-forms table) |

## License

MIT License ([LICENSE](LICENSE)). Same contents as Aoi's `LICENSE`.

---

# Detailed spec and research usage (NPB)

The following covers usage in Aoi's research cycle (Chunichi and NPB data) and the detailed spec of each feature. Paths in the command examples (`pythdragoras/…`, `cycles/…`) are locations from Aoi's root.

## Propositions and "objection" (異議あり)

Explanations are written as "if A then B" propositions and judged in four forms: the original, contrapositive, converse, and inverse.
Judgement criteria are declared in words before seeing results (always (必ず) / almost (ほとんど) 0.90 / mostly (概ね) 0.75 / often (多くの場合) 0.50).

```text
Judgement (the first that applies, from the top)
  n < min_n                                    → suspended (判断保留)
  always and no counterexample / some          → supported (支持) / rejected (棄却)
  interval lower bound ≥ criterion             → supported
  interval straddles the criterion             → suspended
  interval upper bound < criterion, related    → revise (修正; the claim is too strong)
  interval upper bound < criterion, unrelated  → rejected
```

If there is even one counterexample, the counterexamples are listed as an **objection** (異議あり) even when the verdict is "supported". The counterexamples inside a supported explanation are exactly where the explanation falls short.
Counterexamples in excluded seasons are always shown as "counterexamples under exclusion", even though they are left out of the statistics.

External assertions (articles, reports, other AIs) are registered as claims, not observations, and checked for reproducibility in the pipeline.

## Turning latent patterns into candidate conditions

`pythlib/littlebit_approx.py` turns human-written candidate condition masks into a unit × condition 0/1 matrix and decomposes it with the LittleBit formula (`littlebit_prune.littlebit`). Each latent axis becomes one condition, "does this unit follow the pattern", and is passed to `search`. Counting of holds and counterexamples remains `search`'s bit operations. The target column is not passed to the factors. Added conditions carry `source=littlebit-approx`, rank, seed, the original conditions and weights, and `posthoc=true`. The registration category follows `registration_audit.classify`, and this construction is posthoc.

The procedure and the rules for dropped axes and residual clues are in [docs/littlebit-approx.md](docs/littlebit-approx.md). The c001 rankings are under `cycles/c001-chunichi/outputs/exploratory/littlebit-approx/`. Confirmation records are in `confirmation.md`.

The null hypothesis treats each season as independent, so it ignores team strength carried over from the previous year and overestimates how unusual things are.
For that reason a comparison with all teams over the same period (an empirical baseline) is always shown alongside.

```bash
uv run python pythdragoras/pythlib/season.py --season cycles/c001-chunichi/outputs/season.jsonl \
  --config cycles/c001-chunichi/analysis.toml --hypotheses cycles/c001-chunichi/hypotheses.toml \
  --propositions cycles/c001-chunichi/propositions.toml --claims cycles/c001-chunichi/claims.toml \
  --outdir cycles/c001-chunichi/outputs
```

📜 `--propositions` also takes a TOON file (`*.toon`, read by Ironmate's `parse_toon` from `vendor/json_structure.py`): the same `proposition` table with the same fields and checks, hashed as its exact bytes. TOON has no comments, so registration notes are fields (a top-level `registration` object, `note` per proposition). Existing TOML files are read as before. The format and a sample are in Aoi's [docs/propositions.md](https://github.com/myon-bioinformatics/Aoi/blob/main/docs/propositions.md#writing-propositions-in-toon).

## Incremental search starting from seasons (pythlib/season_sensitivity.py)

First vary the annual-stat metrics, weights, and boundaries, and examine changes and stability.
Once promising candidates or years where the explanation breaks are visible, move on to the per-game level in the next section.
This CLI runs on the standard library alone and does not need SciPy.

```bash
python -S pythdragoras/pythlib/season_sensitivity.py \
  --season cycles/c001-chunichi/outputs/season.jsonl \
  --additional-season cycles/c001-chunichi/references/season-2026-central-summary.jsonl \
  --config cycles/c001-chunichi/season_sensitivity.toml \
  --out cycles/c001-chunichi/outputs/season_sensitivity.json \
  --markdown cycles/c001-chunichi/outputs/season_sensitivity.md
```

Written files are printed as `file://` links (📄). If an explicit output targets stdout (for example `/dev/stdout`), links for other files go to stderr so the report stream remains clean.
Without `--out` and `--markdown`, the Markdown report goes to standard output and nothing is written.

It sets `x + weight × y >= threshold` and computes sensitivity curves with one side fixed.
It outputs conditional probabilities, MCC, the difference from the baseline, finite-difference slopes, changes, extrema on the grid, the interval of the maximum, and trapezoidal area.
When moving the threshold, only team × years that cross the boundary update the confusion-matrix counts.
This is not treated as estimating derivatives or extrema of a smooth function. Formulas and candidate conditions are saved in TOML.

Because the same team appears across years, significance tests for independent samples are not done.
It keeps a check that reselects after leaving out all teams of one year, and a match with 2026 kept out of selection.
Missing columns, verification years, and team × years where metrics are missing are also listed, and Chunichi's year-by-year trend does not connect across missing years.
Shortfalls from the expected 6 teams, duplicate team × years, and undefined handling of tied ranks are errors.
Candidates are exploratory associations; causes, CS qualification probability, and support for propositions are not judged automatically.

The first results, definitions, and reading are in [the season-level search record](https://github.com/myon-bioinformatics/Aoi/blob/main/cycles/c001-chunichi/research/R27-season-sensitivity.md),
and the per-year table in [the measured results](https://github.com/myon-bioinformatics/Aoi/blob/main/cycles/c001-chunichi/outputs/season_sensitivity.md).
2026 is a retrospective match that includes known results, not fully blind.
After 2026 is merged into the regular season table, the auxiliary input is removed.

## Next stage: changing per-game runs (pythlib/score_sensitivity.py)

Borrowing NNUE's idea of "update only what changed", it subtracts a game's contribution and adds the new one.
No neural net or trained weights are used. The target is the same raw game records as SakAnalytics.
RF, RA, W, L, and T are updated incrementally and only derived values are re-evaluated, so the update cost of each change does not depend on the number of games.
The whole search is proportional to target games × steps × 2 axes.

```bash
uv run python pythdragoras/pythlib/score_sensitivity.py \
  --games data/observations/npb_calendar/games.jsonl \
  --config cycles/c001-chunichi/analysis.toml \
  --max-step 3 --out cycles/c001-chunichi/outputs/score_sensitivity.json
```

`--team` selects any configured team. The default is `[focus].team`.

| Output | Meaning |
|---|---|
| `baseline` | Runs scored/allowed, wins/losses, winning percentage, and expected winning percentage and expected wins with exponent 1.83, before changes |
| `curve` | Results of adding 0–3 runs scored to each game, or removing 0–3 runs allowed. Always only one axis changed |
| `delta` | Difference from the same season's baseline |
| `timeline` | Progress applying one game at a time in date/key order, the difference of that change, and the difference from baseline |
| `changed_runs` | Total runs actually changed. Runs allowed stop at 0 |
| `candidates` | Proposition candidates, in descending order of increase in games over .500 per changed run, from 1-run improvements to each game in search years |

The default candidate condition is "3 or more search years, and games over .500 increase in every search year".
It is set with `--min-seasons` and kept in the results along with the selection condition. The selection condition is not changed after seeing the 2- and 3-run results.
`[[exclude]]` is applied with reasons, and `[confirm].seasons` produce curves but are not used for candidate selection or ranking.
Candidates are not registered in `propositions.toml` automatically. Verification in independent years and human refinement of the proposition are needed.

For example, a 0–1 loss becomes a tie with RF +1 and a win with +2.
The relation between added runs and wins has steps, so both the smooth change in expected winning percentage and the actual change in wins/losses are kept.
If every game is a tie, winning percentage is undefined (null); if both teams' total runs are 0, expected winning percentage is null too.

This is a **sensitivity analysis that changes final scores**, not the causal effect of tactics or player ability that would actually improve scoring.
The opponent's runs in the same game are paired, but the standings of all teams are not recomputed.
Innings, extra innings, walk-offs, and subsequent managerial decisions are not reproduced, and A-class probability is not estimated.
`timeline` is the order changes are applied, not a forecast of future performance or actual mid-season records.
The input range is exactly the raw records the user prepared. Season completeness is not guaranteed automatically, so when including an unfinished year, explicitly exclude it or set it as a verification year.

Verification: for 80 random games, **each edit point** of both RF/RA axes and 4 steps is checked against an independent full recomputation.
Ties, 0 runs allowed, team orientation, duplicate/invalid raw records, exclusions, selection leakage from verification years, and the CLI are also tested.

## LittleBit 3-way survey (experimental, `pythlib/littlebit_survey.py`)

An experiment measuring how well image regions and centroids can be estimated without multiplication or floating point. All three survey engines share the stdlib-only integer kernels in `pythdragoras.py`: `walsh_hadamard8` (exact H8 or explicit `half=True` for floor(H8/2)), `rotate_8bit`, and `ternary_mask_l1`. The old private transforms are removed. Half scaling is not an orthonormal rotation; the original survey uses exact H8 and the Jev variants use the same half-scaled coefficients as before.

**Grid-index ownership:** the same three survey engines now use `pythlib/bit_representation.py::row_offsets` for multiplication-free row origins and total cell count. The former local row-offset implementations are removed. The historical source SHA remains in Aoi's pinned Git history; the current numerical core is validated by replay and regression tests. This refactor changes neither synthetic fixtures nor saved experiment outcomes.

- **Way1**: applies an 8-point FWHT (additions and subtractions only) to rows and columns of 8x8 patches (overlapping, shifted by 4 pixels). It measures the L1 energy of the AC components and turns the difference from the patch mean (DC >> 6) into ternary spins (+1 / 0 / -1, threshold 24). Patches with energy under 512, or with 0 valid spins, are skipped.
- **Way2**: perturbs valid-spin pixels with 8-bit rotation and brightness inversion, and makes pixels whose patch energy change ΔE (sum of 2) is 64 or more into candidates. Links are made when a same-sign candidate is a right/down neighbor at step 1/2/4. Candidates with fewer than 2 links are dropped as isolated noise.
- **Way3**: reconstructs regions from Way2's link history alone (without looking at the image). It scans rows and columns, entering the inside at + nodes and leaving at - nodes. Pixels inside on both row and column scans form the region, and the centroid is returned as an integer (numerator, denominator).
- **Core promise**: Way1–3 core functions (`CORE_FUNCTIONS`) use no `*`, `/`, `**`, or floating point. Indices are built by adding row offsets. Tests check the AST of both the survey core and the shared integer kernels. Ratios become decimals only for display (`--report`). Random seeds are fixed.

```bash
python pythlib/littlebit_survey.py --report
```

### Pass lines and their basis

Measured on 6 kinds of 64x64 synthetic images. Tests use fixed seeds (11–16), and pass lines were set with margin from the minimums measured over seeds 1–30.

| Scenario | Contents | Min IoU over seeds 1–30 | Max centroid error (px) | Pass line (IoU / skip rate / centroid error) |
|---|---|---:|---:|---|
| Dense Object | Filled ellipse | 0.986 | 0.18 | ≥ 0.95 / ≥ 0.70 / ≤ 0.5 |
| Thin Skeleton | 3 lines, 2 px wide | 0.935 | 0.43 | ≥ 0.90 / ≥ 0.65 / ≤ 1.0 |
| Hollow Ring | Hollow ring (hole left empty) | 0.996 | 0.03 | ≥ 0.95 / ≥ 0.35 / ≤ 0.5 |
| High Noise Dark | Dark background, ±8 jitter, 3% white-dot noise | 0.961 | 0.60 | ≥ 0.90 / — / ≤ 1.0 |
| Low Contrast | Ellipse with contrast 60 | 0.996 | 0.04 | ≥ 0.95 / ≥ 0.70 / ≤ 0.5 |
| Multi Blob | 2 separate ellipses | 0.986 | 0.36 | ≥ 0.95 / ≥ 0.65 / ≤ 1.0 |

- The skip rate is higher the more uniform a patch's interior. Rings have long edges, so it is low (0.44), and noisy images can hardly skip because of the white dots (0.06–0.18). So High Noise Dark has no skip-rate pass line.
- On High Noise Dark, removing the isolated-noise drop (2+ links) lowers IoU from 0.987 to 0.840. Tests also confirm that IoU is at least 0.05 higher with the drop.
- Shifting the reconstructed region by (3, 2) lowers IoU in every scenario (lines drop to around 0.07, filled shapes to about 0.6–0.74).
- All 6 scenarios are measurements on fixed synthetic images; performance on real images is not guaranteed.

## Node entry (Node 26+)

- `node vendor/py_launch.cjs --env-var LITTLEBIT_SURVEY_PYTHON -- pythlib/littlebit_survey.py <args>`
- `node vendor/py_launch.cjs --env-var SEASON_SENSITIVITY_PYTHON -- pythlib/season_sensitivity.py <args>`
- `node vendor/py_launch.cjs --env-var SCORE_SENSITIVITY_PYTHON -- pythlib/score_sensitivity.py <args>`

There are no per-tool `.cjs` wrappers: each command calls the vendored shared launcher `vendor/py_launch.cjs` (pinned in `vendor.lock.json`) directly, and `--env-var` names the interpreter override. A Node older than 26 exits 2.
Arguments, stdin/stdout/stderr and the exit code are passed through unchanged; Python runs with `-S`, including interpreter discovery.
The launcher is copied from the merged [Aoi #149](https://github.com/myon-bioinformatics/Aoi/pull/149)
commit `9e0147a17695ce63fa73daf75d8195a4f49095bb`, not directly from Aoi's parent.
SIGINT and SIGTERM continue to be forwarded while the Python child is alive, even after an earlier signal was handled or ignored.
Launcher failures (no Python 3.12+, spawn error, signal) exit 2. Set `PY_LAUNCH_ERROR_FORMAT=json` for a single structured error on stderr; signal failures report the signal that actually terminated the child.

Regression tests cover every thin entry with acknowledged repeated signals, text/JSON errors, and a hostile `sitecustomize` hook. They also test `noSite` and `isolated` discovery independently without changing the entries' `noSite: true` configuration or the Node 26+ floor.

### 単一ファイル版の利用例

Python 3.12 以上で、`pythdragoras.py` だけをコピーして実行できます。

```sh
python pythdragoras.py metrics --tp 80 --fp 10 --fn 20 --tn 90
python pythdragoras.py bayes --prior 0.01 --sensitivity 0.9 --specificity 0.95
python pythdragoras.py expected 10 0.25 20 0.75
python pythdragoras.py pythagorean --for 80 --against 60
```

JSONの `accuracy` は 0.85、`precision` は約 0.889、`recall` は 0.8、`f1` は約 0.842 です。ベイズの `posterior` は約 0.154、期待勝率は 0.64 です。定義できない値は `null` と理由で返します。ピタゴラス期待値の指数は `--exponent` で指定でき、省略時は 2 です。

`uv tool install .`（または `uv tool install git+https://github.com/myon-bioinformatics/PythDRagoras.git`）で登録すると、`pythdragoras --help` から同じ機能を利用できます。Python 3.12 以降で動き、実行時に外部ライブラリは不要です。

## 命題の評価記録を構造図にする

`pythlib.diagram_records.proposition_diagram_data(result)` は既存の
`pythlib.propositions.evaluate()` の結果をカード図のデータへ変換する。
元の命題・対偶・逆・裏・任意の hold-out、明示的な評価省略、
反例数、判定不能数と総合判定をそのまま利用する。判定をやり直さず、
支持された統計命題に反例が残る場合も両方を表示する。

```python
from pythlib.diagram_records import proposition_diagram_data
from ascii_artist import make_figure, figure_markdown

# result = evaluate(...) で得た既存の評価結果
source = figure_markdown(make_figure("diagram", **proposition_diagram_data(result)))
```

ascii_artist は呼出側がレビュー済み固定SHAで用意する。描画依存は
PythDRagoras に追加しない。命題の文・IDを公開できるかは呼出側が確認し、
図の文字数・レイアウト制約は既存の ascii_artist validator に委譲する。
反例の個別値や実データは出さない。

ビット状態の遷移も同じ図データ契約を使う。
`python -S -m pythlib.stream_phase_report --csv rows.csv --id-col id --columns x --ladder-spec classes.json`
は JSON Lines を出力する。発見した経路の結果には `diagram` が含まれ、
`make_figure("diagram", **record["diagram"])` へ直接渡せる。
旧Mermaid・ASCIIの独自描画は廃止。BFS・状態値・遷移の検証は維持し、
描画と文字のエスケープは ascii_artist の既存処理が担当する。

### Coordinate frames: identity by default, optional SVD approximation

`approximate_coordinates(points, step=..., basis="identity", rank=None, origin=None)`
returns a bounded 2D/3D local grid representation. Default basis is the
identity matrix, default rank is the full coordinate dimension and default
origin is zero. An explicit `basis="svd"` reuses the existing Jacobi SVD
for centered orthonormal axes; an explicitly smaller rank discards axes.
Grid coefficients are integer indices, rounded to nearest with ties to even.
Step, origin and measured max/RMS/per-point distances use the caller's unit.

```python
from pythlib.coordinate_frames import approximate_coordinates, restore_coordinate_frame

frame = approximate_coordinates([[1.24, -2.26, 0.04]], step=0.1)
preview = restore_coordinate_frame(frame["origin"], frame["basis"],
                                   frame["coefficients"], step=frame["step"])
```

This is a lossy **preview** or candidate representation, not a lossless codec,
physical solver, or evidence of a correct fold. SSIS retains original
coordinates, atom IDs and units. TalkCompress encodes numeric rows, CCCC
stores/verifies bytes, and DRAgoWing/ascii_artist render the supplied points
and error reports. No automatic tolerance, rank reduction, or claimed
compression gain. Full rank preserves dimensions but still quantizes.

`local_frame_3d(a,b,c)` constructs a right-handed local basis from three
noncollinear points. `place_internal_point(a,b,c,distance=...,angle_deg=...,
torsion_deg=...)` applies explicit internal coordinates to that frame. This
is generic 3D geometry: SSIS supplies peptide or other molecular parameters.
`littlebit_coordinate_preview(points,rank=...,stages=...,max_error=...)`
uses the existing LittleBit/reconstruct functions on centered/scaled points
and measures actual world-coordinate error without creating all pairwise
inner products. It is an explicitly lossy candidate, not a physical
calculation or demonstrated compact transport. No frozen LittleBit source
or evidence is changed.

`transfer_local_points(points, source_anchors=(a,b,c), target_anchors=(a,b,c))`
reuses the right-handed frames to rigidly transfer a local point template.
The origin maps to the target origin, interpoint distances and handedness
are preserved, and no fitting, scaling or deformation is inferred when
other anchor distances differ. Molecular topology and residual acceptance
belong to SSIS. No frozen research source is altered.


### LittleBit three-way comparison data

The survey writes `*.grid.json` (row-major values 0=neither, 1=truth only,
2=prediction only, 3=both) with the original comparison palette. These
values preserve both masks without reading back rendered pixels.
The scientific benchmark has no renderer import. Run the numerical producer
first, then use the existing ascii_artist grid renderer independently from
a reviewed explicit checkout:

```sh
python -S pythlib/littlebit_jev_3way_survey.py
PYTHONPATH=../ascii_artist python -S -c 'import json, pathlib; from ascii_artist import grid_svg; [p.with_suffix("").with_suffix(".svg").write_text(grid_svg(json.loads(p.read_text()), pixel_width=512, pixel_height=512), encoding="utf-8") for p in pathlib.Path("build/three-way-survey").glob("*.grid.json")]'
```

The existing survey verification workflow selects the provider revision and
keeps the SVG outputs together with the comparison JSON and raw benchmark
records. No separate drawing implementation or new workflow is needed.

## Cache the set-expression token boundary

`sets.tokens` computes the length after stripping trailing whitespace once per
call instead of once per token. Token values, whitespace handling and invalid
suffix diagnostics remain unchanged. No dependency, public API or CI changes.

Validation (in an Aoi checkout whose `pythdragoras/` is this tree; see the README): `uv run pytest -xq -c pyproject.toml pythdragoras/tests/test_sets.py pythdragoras/tests/test_set_token_boundary.py`
passed 16 tests on Linux/CPython 3.14.9. Added cases cover Unicode/trailing
whitespace, empty strings, 20,001 tokens and invalid suffix diagnostics.
The token-boundary cases now live in `tests/test_sets.py` (`TestTokenBoundary`); the file above was merged into it.
To run the current regression, use `uv run pytest -xq -c pyproject.toml pythdragoras/tests/test_sets.py` from Aoi.

`python -S -m scripts.benchmark_set_tokens` compares tokenizer functions extracted
with AST from the pinned baseline and current source, using identical regex and
exception namespaces. It deliberately excludes Polars import, parsing, evaluation,
and report generation. Nine alternating samples; CPython 3.12.14/Linux.

| Synthetic repeated terms | Baseline median | Current median |
| --- | ---: | ---: |
| 10 | 4,797 ns | 4,126 ns |
| 10,000 | 20,969,582 ns | 4,117,720 ns |

The long-input reduction is about 80%. The [original JSON receipt](https://github.com/myon-bioinformatics/PythDRagoras/blob/2ff7d81ff79b4b5a4c799cf1a17e43b044f1955e/docs/set-token-measurement.json) is preserved in the TOON block below; the existing fleet tests freeze the full receipt by SHA-256. Equality is checked explicitly, including under
optimized Python. These are isolated synthetic timings; no build-time, package
size or end-to-end speedup is claimed. Historical baseline availability is
required only for the manual benchmark, not the regression tests.

~~~toon performance-evidence
baseline: 9fb998c6db1be112cacda5d5963b9b751fd3c4e4
python: 3.12.14
platform: Linux-6.18.57-x86_64-with-glibc2.39
repetitions: 9
results[2]:
  - terms: 10
    before_ns[9]: 5799,5068,4858,4657,4838,4797,4757,4657,4627
    after_ns[9]: 5679,4427,4056,4127,4136,4106,3956,4126,3835
    median_before_ns: 4797
    median_after_ns: 4126
  - terms: 10000
    before_ns[9]: 19494721,19236382,20033432,21736586,19266277,24218848,20969582,21545493,24239494
    after_ns[9]: 3976156,3964759,4117720,3846701,4575568,4244490,3645739,5929087,5827253
    median_before_ns: 20969582
    median_after_ns: 4117720
~~~
