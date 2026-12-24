"""🌐 Fleet contracts through the parent's shared checks (vendor/fleet_check.py): vendor lock, parent pins, CI setup,
Node entries through the vendored py_launch.cjs, launcher contract.

共通の検査（lock のバイトと出どころ・親の参照・action のピン・ジョブの中身・Node と Python の一致・ランチャーの契約）は
親の fleet_check に任せ、ここにはこのリポジトリの期待値（ピン・ツール・ケース・文言）だけを残す。

Node entry: `node vendor/py_launch.cjs --env-var <TOOL>_PYTHON -- pythlib/<tool>.py ARGS` (no per-tool wrapper).
"""
from __future__ import annotations
import subprocess
import sys
from types import SimpleNamespace

import json
from pathlib import Path

import pytest


from pythlib import load_cli_args


ROOT = Path(__file__).resolve().parents[1]
# Aoi は子を全部 1 回の pytest で回す。トップの `vendor` パッケージは子どうしでぶつかるので、ファイルから固有の名前で読む
fleet = load_cli_args().load_vendored("pythdragoras_fleet_check", Path(__file__).resolve().parents[1] / "vendor/fleet_check.py")

PARENT_WORKFLOW_PIN = "main"  # 🔁 own sources follow main (2026-11-28)
LIVE_PARENT_REF = "${{ steps.parent.outputs.sha }}"
ACCEPTED = {
    "vendor/cli_args.py",
    "vendor/py_launch.cjs",
    "vendor/fleet_check.py",
    "vendor/gh_identity.py",
    "vendor/gh_identity-LICENSE",
    "pythlib/_saka_metrics.py",
    "pythlib/_sakanalytics_LICENSE.txt",
}  # 🔁 locked destinations; they follow main
# Node 入口: ツール名 -> 本体（トップにはメインだけ。ツールは pythlib/ にいる）。環境変数は <TOOL>_PYTHON
SCRIPTS = {
    "littlebit_survey": "pythlib/littlebit_survey.py",
    "score_sensitivity": "pythlib/score_sensitivity.py",
    "season_sensitivity": "pythlib/season_sensitivity.py",
}
CASES = [{"id": "help", "args": ["--help"], "rc": 0}, {"id": "bogus", "args": ["--bogus"], "rc": 2}]
NODE = fleet.node(ci_jobs=None)
needs_node = pytest.mark.skipif(NODE is None, reason="Node 26+ not available (set NODE)")
every_tool = pytest.mark.parametrize("tool", list(SCRIPTS))


def _env_var(tool: str) -> str:
    return f"{tool.upper()}_PYTHON"


# ==== vendor lock: placed bytes, accepted commits and where each row comes from (independent of the parent pin)

def test_vendor_lock_matches_checked_in_bytes_and_accepted_commits():
    sources = {
        "vendor/cli_args.py": ("myon-bioinformatics/cli_args", "cli_args.py"),
        "vendor/py_launch.cjs": (fleet.PARENT, "tools/py_launch.cjs"),
        "vendor/fleet_check.py": (fleet.PARENT, "tools/fleet_check.py"),
        "AGENTS.md": (fleet.PARENT, "templates/agents/PythDRagoras.md"),
        "vendor/gh_identity.py": ("myon-bioinformatics/gh_identity", "gh_identity.py"),
        "vendor/gh_identity-LICENSE": ("myon-bioinformatics/gh_identity", "LICENSE"),
        "vendor/json_structure.py": ("myon-bioinformatics/Ironmate", "ironlib/json_structure.py"),  # 📜 TOON propositions
        "vendor/Ironmate-LICENSE": ("myon-bioinformatics/Ironmate", "LICENSE"),
        **{f"vendor/toon_format/{name}": ("toon-format/toon-python", "LICENSE" if name == "LICENSE" else f"src/toon_format/{name}")
           for name in ("__init__.py", "_api.py", "_decoder.py", "_encoder.py", "_errors.py", "_text.py", "LICENSE")},
        "pythlib/_saka_metrics.py": ("myon-bioinformatics/SakAnalytics", "sakalib/metrics.py"),
        "pythlib/_sakanalytics_LICENSE.txt": ("myon-bioinformatics/SakAnalytics", "LICENSE"),
    }
    rows = fleet.check_lock(ROOT, sources=sources)
    assert set(rows) == set(sources)


# ==== parent pins and action pins: local rollout contract

def test_parent_workflow_references_use_reviewed_rollout_commit():
    # Mutable and shortened references are returned too, rather than ignored.
    refs = fleet.parent_refs(ROOT)
    assert refs.count(LIVE_PARENT_REF) == 1, refs
    assert {ref for ref in refs if ref != LIVE_PARENT_REF} == {PARENT_WORKFLOW_PIN}, refs


def test_every_action_is_pinned_to_its_reviewed_commit():
    rows = fleet.check_actions(ROOT, pins={
        "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1",
        "actions/setup-node": "8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0",
        "actions/upload-artifact": "cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2",
        "astral-sh/setup-uv": "36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2",
    })
    assert {sha for action, sha, _ in rows if action.startswith(fleet.PARENT + "/")} == {PARENT_WORKFLOW_PIN}, rows


# ==== CI setup: interpreter prepared before the first python/uv command, Node 26 guard, verify-only vendor dispatch

def test_vendor_dispatch_verifies_lock_on_resolved_parent_main():
    job = fleet.workflow_job(ROOT, "vendor-dispatch", node_floor=26,
                             setup="astral-sh/setup-uv@", inputs=('python-version: "3.15"', "activate-environment: true"))
    assert "actions/setup-node@" in job
    assert 'node-version: "26.15.1"' in job
    assert 'python -S vendor/gh_identity.py repo-identity myon-bioinformatics/myon-bioinformatics --expected-id 638801160 --expected-branch main --head-only --github-output "$GITHUB_OUTPUT"' in job
    assert 'python .parent-driver/pilot/vendor_dispatch.py --manifest vendor.lock.json --verify-ci-lock "${{ steps.parent.outputs.sha }}"' in job
    assert "--record" not in job
    assert "verify-vendor-dispatch" not in job


def test_ci_requires_node_for_node_entry_parity():
    # The test job must set up Python, then Node, before running its pytest suite (NODE is required in every CI job).
    job = fleet.workflow_job(ROOT, "test", node_floor=26, setup="astral-sh/setup-uv@",
                             inputs=('python-version: "${{ matrix.python == \'3.x\' && \'3\' || matrix.python }}"', "activate-environment: true"))
    assert "actions/setup-node@" in job
    assert "node-version: '26.15.1'" in job
    assert "Require supported Node in parity CI" not in job
    assert "enforce-rfp: true" in fleet.workflow_job(ROOT, "actionlint")


# ==== Node entry: per-tool parity and interpreter selection; shared launcher contract once

@every_tool
def test_no_per_tool_wrapper_and_readme_documents_the_direct_command(tool):
    assert not (ROOT / f"{tool}.cjs").exists()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"node vendor/py_launch.cjs --env-var {_env_var(tool)} -- {SCRIPTS[tool]}" in readme
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg["engines"]["node"] == ">=26"


@needs_node
@pytest.mark.parametrize("args,expected_rc", [(c["args"], c["rc"]) for c in CASES],
                         ids=[c["id"] for c in CASES])
@every_tool
def test_node_matches_python(tool, args, expected_rc):
    via_node, via_python = fleet.node_parity(ROOT, SCRIPTS[tool], _env_var(tool), *args)
    assert via_python[0] == expected_rc
    assert via_node == via_python


@needs_node
def test_vendored_launcher_keeps_its_contract():
    """One full contract for the same vendored launcher bytes."""
    fleet.launcher_contract(ROOT)


@needs_node
@every_tool
@pytest.mark.parametrize("error_format", ["text", "json"])
def test_explicit_tool_interpreter_does_not_fall_back(tool, error_format, monkeypatch, tmp_path):
    monkeypatch.setenv("PYTHON", sys.executable)
    monkeypatch.setenv(_env_var(tool), str(tmp_path / "no-such-python"))
    monkeypatch.setenv("PY_LAUNCH_ERROR_FORMAT", error_format)
    result = subprocess.run(
        [NODE, str(ROOT / "vendor/py_launch.cjs"), "--env-var", _env_var(tool), "--", str(ROOT / SCRIPTS[tool]), "--help"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60,
    )
    assert (result.returncode, result.stdout) == (2, ""), result
    if error_format == "json":
        error = json.loads(result.stderr)
        assert (error["ok"], error["code"], error["exit_code"]) == (False, "ENOINTERPRETER", 2)
        assert result.stderr.count("\n") == 1 and "Python 3.12+" in error["hint"]


# 🧰 Scripts: 📝 each one describes itself and ⌨️ one that reads sys.argv declares its arguments (argparse /
# cli_args). Read with ast, never run; the portfolio's script catalog reads the same facts.

class TestScriptsDescribeThemselves:
    def test_every_script_has_a_description_and_declared_arguments(self):
        fleet.check_scripts(fleet.repo_root(__file__))

    def test_pull_request_ci_stays_quick(self):
        # ⏱ push limited to branches, superseded PR runs cancelled, every job timed (fleet_check.check_ci)
        fleet.check_ci(fleet.repo_root(__file__))

    def test_root_scripts_import_only_the_standard_library(self):
        root = fleet.repo_root(__file__)
        for path in sorted(root.glob("*.py")):
            if path.name != "conftest.py":
                fleet.check_imports(root, path.name)

    def test_no_top_level_vendor_package_imports(self):
        assert fleet.check_no_vendor_package_imports(ROOT) == []


class TestSharedFailureHandoff:
    def test_parity_has_only_the_automatic_ci_entry(self):
        parity = fleet.workflow_job(ROOT, "python-result-parity", "ci.yml")
        assert "github.event_name != 'schedule' || (github.event.schedule == '30 7 * * *' && needs.follow-main.result == 'success')" in parity
        assert 'candidate-versions: "3.12"' in parity
        assert "compare-python-results@main" in parity

    def test_floor_regressions_run_under_pytest_and_reach_the_collector(self):
        parity = fleet.workflow_job(ROOT, "python-result-parity", "ci.yml")
        assert "unittest" not in (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for expected in ("--python 3.12 --with pytest==9.1.1 --", "python -B -m pytest -q --noconftest",
                         "tests/test_locale_propositions.py tests/test_fact_comparisons.py",
                         "--junitxml=reports/junit.xml", "name: junit-py3.12", "if-no-files-found: error"):
            assert expected in parity
        collector = fleet.workflow_job(ROOT, "failure-identity", "ci.yml")
        assert ("expected-reports: ${{ github.event.schedule == '30 0-6,8-23 * * *' && '[]'"
                      " || '[\"junit-py3.x/junit.xml\",\"junit-py3.12/junit.xml\"]' }}") in collector

    def test_suite_runs_under_the_sentinel_and_its_propositions_gate_the_job(self):
        # 🐺 Err-o-RoadRunner watches the one suite run; 🎭 NagoyAction gates the declared propositions on its observation,
        # judged by this checkout's own pythlib/conditions.py.
        job = fleet.workflow_job(ROOT, "test", "ci.yml")
        deps, facts = ".test-deps/sentinel", "build/sentinel/sentinel-facts.json"
        providers = {"Err-o-RoadRunner": "/erroroadrunner.py\n            /errlib/\n            /pyproject.toml\n",
                     "NagoyAction": "/nagoyaction.py\n            /nagoyalib/__init__.py\n            /nagoyalib/role_tests.py\n"
                                    "            /nagoyalib/parallel.py\n            /vendor/cli_args.py\n",
                     "ONTO": "/onto.py\n", "SakAnalytics": "/sakalib/metrics.py\n"}
        # each provider is fetched from main into a folder named after its repository (not Aoi's sibling subprojects)
        fetched = {repository: f"{deps}/{repository.lower().replace('-', '')}" for repository in providers}
        suite = ("uv run --locked --python \"${{ matrix.python == '3.x' && '3' || matrix.python }}\" pytest -q"
                 " -c pyproject.toml pythdragoras/tests --junitxml=\"$GITHUB_WORKSPACE/reports/junit.xml\"\n")
        wrapped = (
            "      - name: Test with JUnit\n"
            "        working-directory: .test-deps/aoi\n"
            "        run: >-\n"
            f"          python -S \"$GITHUB_WORKSPACE/{fetched['Err-o-RoadRunner']}/erroroadrunner.py\" run --timeout 300 --summary\n"
            "          --junit \"$GITHUB_WORKSPACE/reports/junit.xml\"\n"
            "          --report-json \"$GITHUB_WORKSPACE/build/sentinel/sentinel.json\"\n"
            f"          --facts-json \"$GITHUB_WORKSPACE/{facts}\"\n"
            "          --require \"finishes=timed_out == false\" --require \"not_hung=hung == false\"\n"
            "          --expect \"keeps_talking=longest_silence_seconds < 120\" --\n"
            f"          {suite}"
        )  # default --exit-mode child: the step's exit code is pytest's
        observed = f"        if: ${{{{ !cancelled() && hashFiles('{facts}') != '' }}}}\n"
        gate = (
            "      - name: Gate the suite observation on its declared propositions\n" + observed +
            "        run: >-\n"
            f"          python -S {fetched['NagoyAction']}/nagoyaction.py role-report {facts}\n"
            f"          --observation run={facts}\n"
            "          --scope \"${{ github.run_id }}/attempt-${{ github.run_attempt }}/py${{ matrix.python }}\"\n"
            f"          --onto-source {fetched['ONTO']}/onto.py\n"
            "          --pyth-source pythlib/conditions.py\n"
            f"          --saka-source {fetched['SakAnalytics']}/sakalib/metrics.py\n"
            "          --report build/sentinel/role-report.json\n"
        )
        keep = (
            "      - name: Preserve sentinel observation\n" + observed +
            "        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2\n"
            "        with:\n"
            "          name: sentinel-py${{ matrix.python }}\n"  # not junit-*: the collector's expected reports stay exact
            "          path: build/sentinel/\n"
            "          if-no-files-found: error\n"
        )
        assert job.count(wrapped) == 1 and job.count(gate) == 1 and job.count(keep) == 1
        assert job.index(wrapped) < job.index(gate) < job.index(keep) < job.index("      - name: Preserve JUnit report\n")
        assert job.count("pythdragoras/tests") == 1  # the suite runs once, inside the sentinel
        for forbidden in ("--exit-mode", "--coyote", "continue-on-error", "|| true"):
            assert forbidden not in job
        assert "name: junit-py${{ matrix.python }}\n          path: reports/junit.xml\n          if-no-files-found: error" in job
        for repository, files in providers.items():
            assert (f"          repository: myon-bioinformatics/{repository}\n          ref: main\n"
                    f"          path: {fetched[repository]}\n          sparse-checkout: |\n            {files}"
                    "          sparse-checkout-cone-mode: false\n          persist-credentials: false\n") in job
        assert "repository: myon-bioinformatics/PythDRagoras" not in job  # the judge is the checkout under test

    def test_all_ci_prerequisites_reach_parent_collector(self):
        job = fleet.workflow_job(ROOT, "failure-identity", "ci.yml")
        assert "needs: [changes, test, vendor-dispatch, actionlint, python-result-parity, follow-main]" in job
        assert "if: ${{ !cancelled() && ((needs.changes.outputs.product_changed == 'true' || github.event_name == 'schedule') && github.event.schedule != '30 0-6,8-23 * * *' || contains(needs.*.result, 'failure')) }}" in job
        assert "producer-failed: ${{ contains(needs.*.result, 'failure') }}" in job
        assert "reusable-junit-identity.yml@main" in job
        assert "contents: read" in job
        assert "actions: read" in job
        assert ": write" not in job

    def test_candidate_junit_uses_separate_scope_and_handoff(self):
        follow = fleet.workflow_job(ROOT, "follow-main", "ci.yml")
        assert "junit-report: true" in follow
        assert 'follow-main-check --junitxml="$RUNNER_TEMP/follow-main-junit.xml"' in follow
        ordinary = fleet.workflow_job(ROOT, "failure-identity", "ci.yml")
        assert 'artifact-pattern: "junit-py*"' in ordinary
        assert "follow-main-junit" not in ordinary  # the producer is a need; its report scope stays separate
        candidate = fleet.workflow_job(ROOT, "follow-main-failure-identity", "ci.yml")
        for expected in ("needs: [follow-main]", "if: ${{ !cancelled() && contains(needs.*.result, 'failure') }}",
                         "producer-failed: ${{ contains(needs.*.result, 'failure') }}",
                         "commit-sha: ${{ needs.follow-main.outputs.tested-commit-sha }}",
                         "junit-follow-main-{0}/follow-main-junit.xml",
                         "follow-main-failure-identity-{0}", "github.run_attempt",
                         "reusable-junit-identity.yml@main", "contents: read", "actions: read"):
            assert expected in candidate
        assert "github.sha" not in candidate
        assert ": write" not in candidate

def test_vendor_provider_is_shared_by_ci_and_tests():
    provider = load_cli_args()
    assert provider.load_vendored("pythdragoras_fleet_check", ROOT / "vendor/fleet_check.py") is fleet
    helper = provider.load_vendored("pythdragoras_ci_helper_test", ROOT / "scripts/ci_checks.py")
    assert helper.load_cli_args() is provider
    assert helper._identity() is provider.load_vendored("pythdragoras_ci_gh_identity", ROOT / "vendor/gh_identity.py")
    assert helper._identity() is helper._identity()
    assert "_git_env" not in vars(helper)
    assert "run_path" not in vars(helper)


def test_ci_overlay_uses_canonical_gh_identity(monkeypatch, tmp_path):
    from argparse import Namespace
    helper = load_cli_args().load_vendored("pythdragoras_ci_overlay_test", Path(__file__).resolve().parents[1] / "scripts/ci_checks.py")
    calls = []
    def overlay(source, destination, prefix, *, write):
        calls.append((source, destination, prefix, write))
    def load(name, path, bootstrap=load_cli_args().load_vendored):
        if name == "pythdragoras_cli_args":
            return bootstrap(name, path)
        assert name == "pythdragoras_ci_gh_identity"
        assert Path(path) == ROOT / "vendor/gh_identity.py"
        return SimpleNamespace(overlay_checkout=overlay)
    monkeypatch.setattr(load_cli_args(), "load_vendored", load)
    assert helper._cmd_overlay_aoi(Namespace(aoi=str(tmp_path))) == 0
    assert calls == [(ROOT, tmp_path.resolve(), "pythdragoras", True)]


def test_declared_canonical_grid_kernel_scan_uses_the_resolved_parent():
    """Do not add a second standalone scanner or a new workflow to this child."""
    job = fleet.workflow_job(ROOT, "vendor-dispatch", "ci.yml")
    assert "implementation_scan.py" in job
    assert "/docs/implementation-ownership.*" in job  # the parent's record, JSON or its TOON original
    assert "/vendor/json_structure.py" in job and "/vendor/toon_format/" in job and "/tools/repo_cli.py" in job
    assert "--contract" not in job
    assert "--checkout myon-bioinformatics/PythDRagoras=." in job
    assert "python -S .parent-driver/" in job


def test_follow_main_clone_uses_shared_environment_and_fails_closed(monkeypatch, tmp_path):
    from argparse import Namespace

    provider = load_cli_args()
    helper = provider.load_vendored("pythdragoras_ci_helper_test", ROOT / "scripts/ci_checks.py")
    monkeypatch.setenv("GIT_TERMINAL_PROMPT", "1")
    monkeypatch.setenv("GCM_INTERACTIVE", "always")
    monkeypatch.setenv("FLEET_TEST_ENV", "retained")
    built = []
    real_build_env = provider.build_env

    def build(extra):
        built.append(extra)
        return real_build_env(extra)

    def run(command, **kwargs):
        assert command.argv[:2] == ("git", "clone")
        assert kwargs["env"]["GIT_TERMINAL_PROMPT"] == "0"
        assert kwargs["env"]["GCM_INTERACTIVE"] == "never"
        assert kwargs["env"]["FLEET_TEST_ENV"] == "retained"
        return SimpleNamespace(returncode=17)

    monkeypatch.setattr(provider, "build_env", build)
    monkeypatch.setattr(provider, "run_command", run)
    def overlay(*args, **kwargs):
        pytest.fail("failed clone must not reach overlay")

    monkeypatch.setattr(helper, "_identity", lambda: SimpleNamespace(overlay_checkout=overlay))
    assert helper._cmd_follow_main_check(Namespace(aoi=str(tmp_path / "aoi"), junitxml=tmp_path / "junit.xml")) == 17
    assert built == [{"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}]
    assert not (tmp_path / "junit.xml").exists()


def test_follow_main_check_hands_an_absolute_candidate_junit_to_pytest(monkeypatch, tmp_path):
    from argparse import Namespace

    provider = load_cli_args()
    helper = provider.load_vendored("pythdragoras_ci_helper_test", ROOT / "scripts/ci_checks.py")
    commands = []

    def run(command, **kwargs):
        commands.append((command.argv, kwargs["cwd"]))
        return SimpleNamespace(returncode=0 if command.argv[0] == "git" else 5)

    monkeypatch.setattr(provider, "run_command", run)
    monkeypatch.setattr(helper, "_identity", lambda: SimpleNamespace(overlay_checkout=lambda *a, **k: None))
    monkeypatch.chdir(tmp_path)
    aoi = tmp_path / "aoi"
    assert helper._cmd_follow_main_check(Namespace(aoi=str(aoi), junitxml=Path("reports/junit.xml"))) == 5
    argv, cwd = commands[-1]
    assert argv[:3] == ("uv", "run", "--locked") and cwd == aoi.resolve()
    assert argv[-1] == "--junitxml=" + str(tmp_path / "reports/junit.xml")
    with pytest.raises(SystemExit):
        helper.main(["follow-main-check"])  # the report path is required; there is no report-less check


def test_scheduled_suite_checks_the_published_commit_and_tree():
    for name in ["test","vendor-dispatch","python-result-parity"]:
        job = fleet.workflow_job(ROOT, name, "ci.yml")
        assert "follow-main]" in job and "needs.follow-main.result == 'success'" in job
        assert "ref: ${{ github.event_name != 'schedule' && github.sha || needs.follow-main.outputs.result-commit-sha }}" in job
        assert "steps.checkout.outputs.commit != needs.follow-main.outputs.result-commit-sha" in job
        assert "needs.follow-main.outputs.result-tree-sha == ''" in job
        assert 'git diff --exit-code "$EXPECTED_TREE"' in job
    assert "commit-sha: ${{ github.event_name == 'schedule' && needs.follow-main.outputs.result-commit-sha || (github.event_name != 'schedule' && (github.event.pull_request.head.sha || github.sha)) || '' }}" in fleet.workflow_job(ROOT, "failure-identity", "ci.yml")

    lint = fleet.workflow_job(ROOT, "actionlint", "ci.yml")
    assert "needs: [changes, follow-main]" in lint
    assert "needs.changes.result == 'success'" in lint
    assert "github.event_name != 'schedule' && needs.changes.outputs.workflow_changed == 'true'" in lint
    assert "github.event.schedule == '30 7 * * *' && needs.follow-main.result == 'success'" in lint
    assert "require-synchronized-checkout: ${{ github.event_name == 'schedule' }}" in lint
    for kind in ("commit", "tree"):
        assert f"checkout-{kind}-sha: ${{{{ github.event_name == 'schedule' && needs.follow-main.outputs.result-{kind}-sha || '' }}}}" in lint


def test_historical_set_token_measurement_receipt_is_frozen():
    """Preserve #160's complete historic evidence, independent of current timings."""
    import hashlib

    assert not (ROOT / "docs/set-token-boundary.md").exists()
    assert not (ROOT / "docs/set-token-measurement.json").exists()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    marker = "~~~toon performance-evidence\n"
    assert readme.count(marker) == 1
    _, _, rest = readme.partition(marker)
    evidence, closing, _ = rest.partition("\n~~~\n")
    assert closing
    assert hashlib.sha256(evidence.encode("utf-8")).hexdigest() == (
        "b68e6e77d5a0a8d2ef4dcc09d2a27b68a97cb430f16472b1c6dd8ea77d653e39"
    )


def test_historical_nano_audit_receipt_is_frozen():
    """Preserve the six historical test runs and their ordered phase evidence."""
    import hashlib

    assert not (ROOT / "docs/evidence/nano-audit-tests.json").exists()
    doc = (ROOT / "docs/nano-audit-tests.md").read_text(encoding="utf-8")
    marker = "## Historical measurement receipt\n"
    assert doc.count(marker) == 1
    assert "[Historical measurement receipt](#historical-measurement-receipt)" in doc
    _, _, rest = doc.partition(marker)
    _, opening, rest = rest.partition("\n~~~toon\n")
    evidence, closing, _ = rest.partition("\n~~~\n")
    assert opening and closing
    assert hashlib.sha256(evidence.encode("utf-8")).hexdigest() == (
        "c716b1059e030fb808be69a3b806977fe5f4eb643ab0a5a9f0024e0f61b33acc"
    )
