"""Declarative CI verification and setup helpers for PythDRagoras."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AOI_REPO = "myon-bioinformatics/Aoi"
AOI_REPO_ID = 1402862784
PARENT_REPO = "myon-bioinformatics/myon-bioinformatics"


def _run(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    merged = {**os.environ, **(env or {})}
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=merged,
        text=True,
        capture_output=capture,
        check=True,
    )


def _append_file(env_name: str, text: str) -> None:
    target = os.environ.get(env_name)
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(text)


def _github_repo_metadata(repo: str, user_agent: str) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": user_agent,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def _resolve_git_sha(repo: str, requested: str) -> tuple[str, str]:
    if any(ch in requested for ch in (" ", "\t", "\n")) or requested.startswith("-"):
        raise SystemExit(f"ref for {repo} must be a branch name, refs/..., or a 40-hex commit")
    if not requested:
        full_ref = "refs/heads/main"
    elif requested.startswith("refs/"):
        full_ref = requested
    elif re.fullmatch(r"[0-9a-fA-F]{40}", requested):
        return requested.lower(), "commit"
    else:
        full_ref = f"refs/heads/{requested}"
    out = _run(
        ["git", "ls-remote", "--", f"https://github.com/{repo}", full_ref],
        env={"GIT_TERMINAL_PROMPT": "0"},
        capture=True,
    ).stdout
    sha = ""
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[1] == full_ref:
            sha = parts[0]
            break
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise SystemExit(f"could not resolve https://github.com/{repo} {full_ref}")
    return sha, full_ref


def cmd_resolve_aoi(*, ref: str, repo_id: int) -> int:
    meta = _github_repo_metadata(AOI_REPO, "pythdragoras-ci")
    if type(meta.get("id")) is not int or meta["id"] != repo_id:
        raise SystemExit("Aoi repository id mismatch")
    if meta.get("full_name") != AOI_REPO:
        raise SystemExit("Aoi repository name mismatch")
    sha, label = _resolve_git_sha(AOI_REPO, ref)
    _append_file("GITHUB_ENV", f"AOI_SHA={sha}\n")
    _append_file(
        "GITHUB_STEP_SUMMARY",
        f"### Aoi\nResolved `{label}` of `{AOI_REPO}` ({repo_id}) to `{sha}`.\n",
    )
    return 0


def cmd_stage_aoi_tree(*, aoi_dir: Path) -> int:
    target = aoi_dir / "pythdragoras"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(["git", "-C", str(ROOT), "archive", "HEAD"], capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(target)], input=archive.stdout, check=True)
    _run(["git", "-C", str(aoi_dir), "add", "-A", "pythdragoras"])
    aoi_tree = _run(["git", "-C", str(aoi_dir), "write-tree", "--prefix=pythdragoras/"], capture=True).stdout.strip()
    head_tree = _run(["git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"], capture=True).stdout.strip()
    if aoi_tree != head_tree:
        raise SystemExit(f"staged Aoi tree {aoi_tree} != HEAD tree {head_tree}")
    return 0


def cmd_resolve_parent(*, ref: str, repo_id: int) -> int:
    meta = _github_repo_metadata(PARENT_REPO, "pythdragoras-ci")
    if type(meta.get("id")) is not int or meta["id"] != repo_id:
        raise SystemExit("parent repository id mismatch")
    if meta.get("full_name") != PARENT_REPO:
        raise SystemExit("parent repository name mismatch")
    sha, label = _resolve_git_sha(PARENT_REPO, ref)
    _append_file("GITHUB_OUTPUT", f"sha={sha}\n")
    _append_file(
        "GITHUB_STEP_SUMMARY",
        f"### Parent\nResolved `{label}` of `{PARENT_REPO}` ({repo_id}) to `{sha}`.\n",
    )
    return 0


def cmd_verify_parent_runtime(*, parent_dir: Path, expected_sha: str) -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", expected_sha):
        raise SystemExit(f"invalid PARENT_SHA: {expected_sha}")
    got = _run(["git", "-C", str(parent_dir), "rev-parse", "HEAD"], capture=True).stdout.strip()
    if got != expected_sha:
        raise SystemExit("parent checkout does not match the resolved sha")
    node_ver = _run(["node", "-p", "process.versions.node.split('.')[0]"], capture=True).stdout.strip()
    if not node_ver.isdigit() or int(node_ver) < 26:
        raise SystemExit(f"node {node_ver} is older than 26")
    if sys.version_info < (3, 11):
        raise SystemExit("uv lane requires Python 3.11 or newer")
    _run(["uv", "--version"])
    return 0


def cmd_follow_main_check() -> int:
    aoi_dir = ROOT / ".test-deps" / "aoi"
    if not aoi_dir.exists():
        aoi_dir.parent.mkdir(parents=True, exist_ok=True)
        _run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{AOI_REPO}", str(aoi_dir)])
    target = aoi_dir / "pythdragoras"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    files_raw = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
    for rel_bytes in files_raw.split(b"\x00"):
        if not rel_bytes:
            continue
        rel = rel_bytes.decode("utf-8")
        src = ROOT / rel
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    _run(["git", "-C", str(aoi_dir), "add", "-A", "pythdragoras"])
    _run(["uv", "run", "--locked", "pytest", "-q", "-c", "pyproject.toml", "pythdragoras/tests"], cwd=aoi_dir)
    return 0


def cmd_render_survey_grids() -> int:
    from ascii_artist import grid_svg

    folder = ROOT / "build" / "three-way-survey"
    paths = sorted(folder.glob("*.grid.json"))
    if not paths:
        raise AssertionError("missing comparison grids")
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        matrix = data["matrix"]
        colors = {str(p["value"]): p["color"] for p in data["items"]}
        output = folder / path.name.replace(".grid.json", ".svg")
        output.write_text(grid_svg(data, pixel_width=512, pixel_height=512), encoding="utf-8")
        root = ET.parse(output).getroot()
        rects = list(root.iter("{http://www.w3.org/2000/svg}rect"))
        if len(rects) != sum(map(len, matrix)):
            raise AssertionError(f"rect count mismatch in {output}")
        for rect, (y, x, v) in zip(
            rects,
            ((y, x, v) for y, row in enumerate(matrix) for x, v in enumerate(row)),
            strict=True,
        ):
            expected = (str(y), str(x), str(v), colors[str(v)])
            actual = (
                rect.get("data-grid-row"),
                rect.get("data-grid-column"),
                rect.get("data-grid-value"),
                rect.get("fill"),
            )
            if actual != expected:
                raise AssertionError(f"rect mismatch at ({y}, {x}): {actual} != {expected}")
    return 0


def cmd_append_survey_summary() -> int:
    chunks = [
        (ROOT / "build" / "three-way-survey" / "report.md").read_text(encoding="utf-8"),
        (ROOT / "build" / "five-way-survey" / "report.md").read_text(encoding="utf-8"),
    ]
    _append_file("GITHUB_STEP_SUMMARY", "\n".join(chunks))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_aoi = subparsers.add_parser("resolve-aoi", help="Resolve verified Aoi commit SHA.")
    p_aoi.add_argument("--ref", default=os.environ.get("AOI_REF", ""))
    p_aoi.add_argument("--repo-id", type=int, default=AOI_REPO_ID)

    p_stage = subparsers.add_parser("stage-aoi-tree", help="Stage committed repo tree into Aoi checkout.")
    p_stage.add_argument("--aoi", type=Path, required=True)

    p_parent = subparsers.add_parser("resolve-parent", help="Resolve verified parent commit SHA.")
    p_parent.add_argument("--ref", default="refs/heads/main")
    p_parent.add_argument(
        "--repo-id",
        type=int,
        default=int(os.environ.get("PARENT_REPOSITORY_ID", "638801160")),
    )

    p_rt = subparsers.add_parser("verify-parent-runtime", help="Verify runtime tools and parent checkout SHA.")
    p_rt.add_argument("--dir", type=Path, required=True)
    p_rt.add_argument("--sha", default=os.environ.get("PARENT_SHA", ""))

    subparsers.add_parser("follow-main-check", help="Stage into Aoi checkout and run pytest for follow-main.")
    subparsers.add_parser("render-survey-grids", help="Render and verify 3-way survey comparison SVG grids.")
    subparsers.add_parser("append-survey-summary", help="Append survey markdown reports to GITHUB_STEP_SUMMARY.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "resolve-aoi":
        return cmd_resolve_aoi(ref=args.ref, repo_id=args.repo_id)
    if args.command == "stage-aoi-tree":
        return cmd_stage_aoi_tree(aoi_dir=args.aoi)
    if args.command == "resolve-parent":
        return cmd_resolve_parent(ref=args.ref, repo_id=args.repo_id)
    if args.command == "verify-parent-runtime":
        return cmd_verify_parent_runtime(parent_dir=args.dir, expected_sha=args.sha)
    if args.command == "follow-main-check":
        return cmd_follow_main_check()
    if args.command == "render-survey-grids":
        return cmd_render_survey_grids()
    if args.command == "append-survey-summary":
        return cmd_append_survey_summary()
    return 1


if __name__ == "__main__":
    sys.exit(main())
