"""Declarative CI helper commands for PythDRagoras workflows.

Owns repository-ID-verified ref resolution, Aoi pythdragoras/ tree overlay,
vendor-dispatch verification, follow-main testing, survey grid SVG rendering
verification, and step-summary assembly.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
SHA_CI_RE = re.compile(r"^[0-9a-fA-F]{40}$")


def _load_cli_args():
    name = "pythdragoras_ci_checks_cli_args"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "vendor/cli_args.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def _git_env() -> dict[str, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    return env


def _verify_repo_identity(repo: str, expected_id: int) -> None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pythdragoras-ci",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        meta = json.loads(resp.read().decode("utf-8"))
    if type(meta.get("id")) is not int or meta["id"] != expected_id:
        raise SystemExit(f"{repo} repository id mismatch")
    if meta.get("full_name") != repo:
        raise SystemExit(f"{repo} repository name mismatch")


def _cmd_resolve_repo(args: argparse.Namespace) -> int:
    cli_args = _load_cli_args()
    _verify_repo_identity(args.repo, args.repo_id)

    requested = (os.environ.get(args.ref_env, "") if args.ref_env else "") or args.ref
    if any(ch in requested for ch in (" ", "\t", "\n")) or requested.startswith("-"):
        raise SystemExit(f"{args.repo} ref must be a branch name, refs/..., or a 40-hex commit")
    if not requested:
        ref = "refs/heads/main"
    elif requested.startswith("refs/"):
        ref = requested
    elif SHA_CI_RE.fullmatch(requested):
        ref = ""
    else:
        ref = f"refs/heads/{requested}"

    url = f"https://github.com/{args.repo}"
    if ref:
        res = cli_args.run_command(
            cli_args.Command(["git", "ls-remote", "--", url, ref]),
            cwd=ROOT,
            env=_git_env(),
            capture=True,
            timeout=60,
        )
        if res.returncode != 0:
            if res.stderr:
                sys.stderr.write(res.stderr)
            return int(res.returncode or 1)
        lines = (res.stdout or "").splitlines()
        if len(lines) != 1:
            raise SystemExit(f"Could not resolve a single ref for {args.repo} {ref}")
        parts = lines[0].split("\t")
        if len(parts) != 2 or parts[1] != ref:
            raise SystemExit(f"Resolved ref does not match {ref}")
        sha = parts[0]
        label = ref
    else:
        sha = requested.lower()
        label = "commit"

    if not SHA_RE.fullmatch(sha):
        raise SystemExit(f"Could not resolve {url} {label}")

    if args.env_var:
        env_path = os.environ.get("GITHUB_ENV")
        if env_path:
            with open(env_path, "a", encoding="utf-8") as handle:
                handle.write(f"{args.env_var}={sha}\n")
        else:
            print(f"{args.env_var}={sha}")

    if args.output_name:
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as handle:
                handle.write(f"{args.output_name}={sha}\n")
        else:
            print(f"{args.output_name}={sha}")

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(
                f"### {args.heading}\n"
                f"Resolved `{label}` of `{args.repo}` ({args.repo_id}) to `{sha}`.\n"
            )
    return 0


def _overlay_tree(aoi_dir: Path, *, verify_head_tree: bool) -> None:
    cli_args = _load_cli_args()
    target = aoi_dir / "pythdragoras"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    if verify_head_tree:
        with tempfile.TemporaryDirectory() as tmp:
            tar_path = Path(tmp) / "head.tar"
            arc = cli_args.run_command(
                cli_args.Command(["git", "archive", "--format=tar", "--output", str(tar_path), "HEAD"]),
                cwd=ROOT,
                capture=False,
            )
            if arc.returncode != 0:
                raise SystemExit(int(arc.returncode or 1))
            with tarfile.open(tar_path, "r:") as tf:
                tf.extractall(target, filter="data")
    else:
        ls_res = cli_args.run_command(cli_args.Command(["git", "ls-files", "-z"]), cwd=ROOT, capture=True)
        if ls_res.returncode != 0:
            raise SystemExit(int(ls_res.returncode or 1))
        for rel in (ls_res.stdout or "").split("\0"):
            if not rel:
                continue
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dst)

    add_res = cli_args.run_command(
        cli_args.Command(["git", "-C", str(aoi_dir), "add", "-A", "pythdragoras"]),
        cwd=ROOT,
        capture=False,
    )
    if add_res.returncode != 0:
        raise SystemExit(int(add_res.returncode or 1))
    if verify_head_tree:
        wt = cli_args.run_command(
            cli_args.Command(["git", "-C", str(aoi_dir), "write-tree", "--prefix=pythdragoras/"]),
            cwd=ROOT,
            capture=True,
        )
        ht = cli_args.run_command(
            cli_args.Command(["git", "rev-parse", "HEAD^{tree}"]),
            cwd=ROOT,
            capture=True,
        )
        if wt.returncode != 0 or ht.returncode != 0 or (wt.stdout or "").strip() != (ht.stdout or "").strip():
            raise SystemExit("overlaid pythdragoras/ tree does not match HEAD^{tree}")


def _cmd_overlay_aoi(args: argparse.Namespace) -> int:
    _overlay_tree((ROOT / args.aoi).resolve(), verify_head_tree=True)
    return 0


def _cmd_verify_vendor_dispatch(args: argparse.Namespace) -> int:
    cli_args = _load_cli_args()
    parent_dir = (ROOT / args.parent_dir).resolve()
    head_res = cli_args.run_command(
        cli_args.Command(["git", "-C", str(parent_dir), "rev-parse", "HEAD"]),
        cwd=ROOT,
        env=_git_env(),
        capture=True,
    )
    if head_res.returncode != 0 or (head_res.stdout or "").strip() != args.expected_parent_sha:
        raise SystemExit("parent checkout does not match the resolved sha")

    node_res = cli_args.run_command(
        cli_args.Command(["node", "-p", "process.versions.node.split('.')[0]"]),
        cwd=ROOT,
        capture=True,
    )
    if node_res.returncode != 0:
        raise SystemExit("node is unavailable")
    node_major = int((node_res.stdout or "0").strip())
    if node_major < 26:
        raise SystemExit(f"node {node_major} is older than 26")

    if sys.version_info < (3, 11):
        raise SystemExit("uv lane requires Python 3.11 or newer")
    if shutil.which("uv") is None:
        raise SystemExit("uv is not on PATH")

    res = cli_args.run_command(
        cli_args.Command([
            sys.executable, str(parent_dir / "pilot/vendor_dispatch.py"),
            "--manifest", str((ROOT / args.manifest).resolve()),
        ]),
        cwd=ROOT,
        capture=False,
    )
    return int(res.returncode if res.returncode is not None else 1)


def _cmd_follow_main_check(args: argparse.Namespace) -> int:
    cli_args = _load_cli_args()
    aoi_dir = (ROOT / args.aoi).resolve()
    if aoi_dir.exists():
        shutil.rmtree(aoi_dir)
    aoi_dir.parent.mkdir(parents=True, exist_ok=True)
    clone_res = cli_args.run_command(
        cli_args.Command(["git", "clone", "-q", "--depth", "1", "https://github.com/myon-bioinformatics/Aoi", str(aoi_dir)]),
        cwd=ROOT,
        env=_git_env(),
        capture=False,
    )
    if clone_res.returncode != 0:
        return int(clone_res.returncode or 1)
    _overlay_tree(aoi_dir, verify_head_tree=False)
    test_res = cli_args.run_command(
        cli_args.Command(["uv", "run", "--locked", "pytest", "-q", "-c", "pyproject.toml", "pythdragoras/tests"]),
        cwd=aoi_dir,
        capture=False,
    )
    return int(test_res.returncode if test_res.returncode is not None else 1)


def _cmd_render_survey_grids(args: argparse.Namespace) -> int:
    from ascii_artist import grid_svg

    folder = Path(args.folder)
    paths = sorted(folder.glob("*.grid.json"))
    if not paths:
        raise SystemExit(f"missing comparison grids in {folder}")
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        matrix = data["matrix"]
        colors = {str(p["value"]): p["color"] for p in data["items"]}
        output = folder / path.name.replace(".grid.json", ".svg")
        output.write_text(grid_svg(data, pixel_width=512, pixel_height=512), encoding="utf-8")
        root = ET.parse(output).getroot()
        rects = list(root.iter("{http://www.w3.org/2000/svg}rect"))
        if len(rects) != sum(map(len, matrix)):
            raise SystemExit(f"{output}: rect count mismatch")
        for rect, (y, x, v) in zip(
            rects,
            ((y, x, v) for y, row in enumerate(matrix) for x, v in enumerate(row)),
            strict=True,
        ):
            actual = (
                rect.get("data-grid-row"),
                rect.get("data-grid-column"),
                rect.get("data-grid-value"),
                rect.get("fill"),
            )
            expected = (str(y), str(x), str(v), colors[str(v)])
            if actual != expected:
                raise SystemExit(f"{output}: rect mismatch at ({y}, {x}): {actual} != {expected}")
    return 0


def _cmd_append_summary(args: argparse.Namespace) -> int:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    chunks = [Path(p).read_text(encoding="utf-8") for p in args.files]
    content = "".join(chunks)
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(content)
    else:
        sys.stdout.write(content)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Declarative CI helpers for PythDRagoras")
    sub = parser.add_subparsers(dest="command", required=True)

    p_resolve = sub.add_parser("resolve-repo", help="Verify repo ID and resolve ref via git ls-remote")
    p_resolve.add_argument("--repo", required=True)
    p_resolve.add_argument("--repo-id", required=True, type=int)
    p_resolve.add_argument("--ref", default="refs/heads/main")
    p_resolve.add_argument("--ref-env", default="")
    p_resolve.add_argument("--heading", required=True)
    p_resolve.add_argument("--env-var", default="")
    p_resolve.add_argument("--output-name", default="")
    p_resolve.set_defaults(func=_cmd_resolve_repo)

    p_ov = sub.add_parser("overlay-aoi", help="Replace Aoi pythdragoras/ with HEAD tree and verify write-tree")
    p_ov.add_argument("--aoi", default=".test-deps/aoi")
    p_ov.set_defaults(func=_cmd_overlay_aoi)

    p_vd = sub.add_parser("verify-vendor-dispatch", help="Verify parent SHA, Node/Python/uv floors, and vendor.lock.json")
    p_vd.add_argument("--parent-dir", default=".parent-driver")
    p_vd.add_argument("--manifest", default="vendor.lock.json")
    p_vd.add_argument("--expected-parent-sha", required=True)
    p_vd.set_defaults(func=_cmd_verify_vendor_dispatch)

    p_fm = sub.add_parser("follow-main-check", help="Clone Aoi shallow, overlay pythdragoras/, and run pytest")
    p_fm.add_argument("--aoi", default=".test-deps/aoi")
    p_fm.set_defaults(func=_cmd_follow_main_check)

    p_rg = sub.add_parser("render-survey-grids", help="Render comparison grid JSONs via ascii_artist and verify SVG rects")
    p_rg.add_argument("--folder", default="build/three-way-survey")
    p_rg.set_defaults(func=_cmd_render_survey_grids)

    p_sum = sub.add_parser("append-summary", help="Append markdown report files to GITHUB_STEP_SUMMARY")
    p_sum.add_argument("files", nargs="+")
    p_sum.set_defaults(func=_cmd_append_summary)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
