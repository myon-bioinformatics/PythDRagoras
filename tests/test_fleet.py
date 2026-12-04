"""🌐 Fleet contracts through the parent's shared checks (vendor/fleet_check.py): vendor lock, parent pins, CI setup,
Node entries through the vendored py_launch.cjs, launcher contract.

共通の検査（lock のバイトと出どころ・親の参照・action のピン・ジョブの中身・Node と Python の一致・ランチャーの契約）は
親の fleet_check に任せ、ここにはこのリポジトリの期待値（ピン・ツール・ケース・文言）だけを残す。

Node entry: `node vendor/py_launch.cjs --env-var <TOOL>_PYTHON -- pythlib/<tool>.py ARGS` (no per-tool wrapper).
"""
from __future__ import annotations
import sys
import unittest

import importlib.util, json
from pathlib import Path

import pytest


def load_vendored(name, relpath):
    """Load a vendored file by path under a repo-unique name (cli_args README: Loading a vendored copy)."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / relpath)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


ROOT = Path(__file__).resolve().parents[1]
# Aoi は子を全部 1 回の pytest で回す。トップの `vendor` パッケージは子どうしでぶつかるので、ファイルから固有の名前で読む
fleet = load_vendored("pythdragoras_fleet_check", "vendor/fleet_check.py")

PARENT_WORKFLOW_PIN = "main"  # 🔁 own sources follow main (2026-11-28)
LIVE_PARENT_REF = "${{ steps.parent.outputs.sha }}"
ACCEPTED = {
    "vendor/cli_args.py",
    "vendor/py_launch.cjs",
    "vendor/fleet_check.py",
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
        "vendor/py_launch.cjs": ("myon-bioinformatics/Aoi", "vendor/py_launch.cjs"),
        "vendor/fleet_check.py": (fleet.PARENT, "fleet_check.py"),
    }
    rows = fleet.check_lock(ROOT, sources=sources)
    assert set(rows) == set(sources)
    assert not (ROOT / "vendor/uv_tool_build.py").exists()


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
        "astral-sh/setup-uv": "2a39bcff78b189a5800d31cfcf0205c7a3e8381e # v10.4.1",
    })
    assert {sha for action, sha, _ in rows if action.startswith(fleet.PARENT + "/")} == {PARENT_WORKFLOW_PIN}, rows


# ==== CI setup: interpreter prepared before the first python/uv command, Node 26 guard, verify-only vendor dispatch

def test_vendor_dispatch_verifies_lock_on_resolved_parent_main():
    job = fleet.workflow_job(ROOT, "vendor-dispatch", node_floor=26,
                             setup="astral-sh/setup-uv@", inputs=('python-version: "3.15"', "activate-environment: true"))
    assert "actions/setup-node@" in job
    assert 'node-version: "26"' in job
    assert "scripts/ci_checks.py resolve-repo --repo myon-bioinformatics/myon-bioinformatics --repo-id 638801160 --ref refs/heads/main --heading Parent --output-name sha" in job
    assert "scripts/ci_checks.py verify-vendor-dispatch --parent-dir .parent-driver --manifest vendor.lock.json" in job


def test_ci_requires_node_for_node_entry_parity():
    # The test job must set up Python, then Node, before running its pytest suite (NODE is required in every CI job).
    job = fleet.workflow_job(ROOT, "test", node_floor=26, setup="astral-sh/setup-uv@",
                             inputs=('python-version: "${{ matrix.python == \'3.x\' && \'3\' || matrix.python }}"', "activate-environment: true"))
    assert "actions/setup-node@" in job
    assert "node-version: '26'" in job
    assert "Require supported Node in parity CI" not in job
    assert "enforce-rfp: true" in fleet.workflow_job(ROOT, "actionlint")


# ==== Node entry: parity with each tool's .py, and the launcher contract under each tool's <TOOL>_PYTHON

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
@every_tool
def test_vendored_launcher_keeps_its_contract(tool):
    """Missing interpreter, passthrough under -S, hostile sitecustomize x resolvePython/run/main, both signal orders."""
    fleet.launcher_contract(ROOT, _env_var(tool))


# 🧰 Scripts: 📝 each one describes itself and ⌨️ one that reads sys.argv declares its arguments (argparse /
# cli_args). Read with ast, never run; the portfolio's script catalog reads the same facts.

class ScriptsDescribeThemselves(unittest.TestCase):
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


class SharedFailureHandoffTests(unittest.TestCase):
    def test_parity_has_only_the_automatic_ci_entry(self):
        self.assertFalse((ROOT / ".github/workflows/python-result-parity.yml").exists())
        parity = fleet.workflow_job(ROOT, "python-result-parity", "ci.yml")
        self.assertIn("github.event_name == 'pull_request' || github.event_name == 'push'", parity)
        self.assertIn('candidate-versions: "3.12"', parity)
        self.assertIn("compare-python-results@main", parity)

    def test_all_ci_prerequisites_reach_parent_collector(self):
        job = fleet.workflow_job(ROOT, "failure-identity", "ci.yml")
        self.assertIn("needs: [changes, test, vendor-dispatch, actionlint, python-result-parity]", job)
        self.assertIn("if: ${{ !cancelled() && (needs.changes.outputs.product_changed == 'true' || github.event_name == 'schedule' || contains(needs.*.result, 'failure')) }}", job)
        self.assertIn("producer-failed: ${{ contains(needs.*.result, 'failure') }}", job)
        self.assertIn("reusable-junit-identity.yml@main", job)
        self.assertIn("contents: read", job)
        self.assertIn("actions: read", job)
        self.assertNotIn(": write", job)

def test_ci_ref_resolution_rejects_ambiguous_wrong_and_failed_results(monkeypatch, tmp_path):
    from argparse import Namespace
    from types import SimpleNamespace
    helper = load_vendored("pythdragoras_ci_helper_test", "scripts/ci_checks.py")
    cli = helper._load_cli_args()
    monkeypatch.setattr(helper, "_verify_repo_identity", lambda *_: None)
    output = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    ref, sha = "refs/heads/main", "a" * 40
    args = Namespace(repo="myon-bioinformatics/Aoi", repo_id=1402862784, ref=ref,
                     heading="Aoi", ref_env="", env_var="", output_name="sha")
    for remote in (f"{sha}\trefs/heads/other\n", f"{sha}\t{ref}\n{sha}\t{ref}\n", ""):
        monkeypatch.setattr(cli, "run_command", lambda *a, **k: SimpleNamespace(returncode=0, stdout=remote, stderr=""))
        with pytest.raises(SystemExit):
            helper._cmd_resolve_repo(args)
        assert not output.exists()
    monkeypatch.setattr(cli, "run_command", lambda *a, **k: SimpleNamespace(returncode=None, stdout="", stderr=""))
    assert helper._cmd_resolve_repo(args) != 0
    assert not output.exists()
    monkeypatch.setattr(cli, "run_command", lambda *a, **k: SimpleNamespace(returncode=0, stdout=f"{sha}\t{ref}\n", stderr=""))
    assert helper._cmd_resolve_repo(args) == 0
    assert output.read_text(encoding="utf-8") == f"sha={sha}\n"
