"""PythDRagoras は Aoi の兄弟サブプロジェクト（sakanalytics など）と Aoi の scripts/ を import しない。

使ってよいのは、標準ライブラリ、pyproject の dev の依存（polars / numpy）と pytest、このリポジトリの
モジュール（Aoi の aoi_paths.py と同じ中身の aoi_paths.py を含む）だけ。既知の例外は KNOWN_EXCEPTIONS に (ファイル, 対象) で書く。
例外が使われなくなったら、このテストが落ちるので消す。Aoi の pythdragoras/ でも同じ結果になる。
"""
import ast
from pathlib import Path

from pythlib import load_cli_args

ROOT = Path(__file__).resolve().parents[1]
fleet = load_cli_args().load_vendored("pythdragoras_fleet_check", ROOT / "vendor/fleet_check.py")
SKIP_DIRS = {".git", ".venv", ".test-deps", "build", "reports", "__pycache__"}
THIRD_PARTY = {"polars", "numpy", "pytest"}
# Aoi の pyproject の pythonpath にある兄弟と、Aoi の scripts/
SIBLING_DIRS = ("blueprobe", "queryu", "sakanalytics", "nagoyaction", "dragowing", "scripts")
# Aoi のルートの aoi_paths.py（AOI_ROOT から読む。このリポジトリには置かない）。
# テストのデータの場所だけが読む。littlebit の CLI は --cycle-dir か AOI_ROOT を受け取り、配置は探さない
AOI_PROVIDED = {"aoi_paths"}
KNOWN_EXCEPTIONS = {
    ("tests/test_fleet.py", "path:scripts/ci_checks.py"),
    # 親の fleet_check.check_scripts の既定の glob（このリポジトリ自身の scripts/。Aoi の scripts/ ではない）
    ("vendor/fleet_check.py", "path:scripts/*"),
    # 実データの列名と SakAnalytics の sakalib/team_season.py の出力を突き合わせる
    ("tests/test_propositions.py", "import:team_season"),
    # 兄弟の import 経路は AOI_ROOT の Aoi の aoi.py（environment()）に聞く
    ("conftest.py", "import:aoi"),
    # Aoi の scripts/compare_c001_replay.py を AOI_ROOT から読む
    ("tests/test_c001_replay_compare.py", "import:compare_c001_replay"),
    ("tests/test_c001_replay_compare.py", "path:scripts"),
    # ルート pyproject の [project.scripts] を検査する。Aoi の scripts/ ではない
    ("tests/test_standalone_examples.py", "path:scripts"),
    # Aoi の scripts/check_c001_exploratory_candidates.py を importlib で読む
    ("tests/test_c001_exploratory_candidates.py", "path:scripts/check_c001_exploratory_candidates.py"),
    # このリポジトリ自身の scripts/ci_checks.py（CI ワークフロー契約と verify-3way-survey の遅延 ascii_artist 利用）
    ("scripts/ci_checks.py", "import:ascii_artist"),
    # 📜 Ironmate の json_structure をそのまま置いた写し（TOON の命題ファイル）。ironlib を読むのは Ironmate 自身の CLI の経路だけ
    ("vendor/json_structure.py", "import:ironlib"),
}


def _local_modules():
    return {p.stem for d in (".", "tests") for p in (ROOT / d).glob("*.py")} | {"pythlib"}


def find_uses():
    # The parent's fleet_check.sibling_uses reads every file; this file names the patterns, so it is left out.
    return fleet.sibling_uses(ROOT, SIBLING_DIRS, allowed=THIRD_PARTY | AOI_PROVIDED | _local_modules(), skip_dirs=SKIP_DIRS,
                              exclude=(Path(__file__),))


def test_no_sibling_subproject_imports():
    found = find_uses()
    unexpected, stale = found - KNOWN_EXCEPTIONS, KNOWN_EXCEPTIONS - found
    assert not (unexpected or stale), (
        f"Aoi の兄弟サブプロジェクトか scripts/ を使っている: {sorted(unexpected)}; "
        f"使われなくなった例外を KNOWN_EXCEPTIONS から消す: {sorted(stale)}"
    )


def test_aoi_layout_shim_is_gone():
    for name in ("littlebit_approx.py", "littlebit_holdout.py"):
        tree = ast.parse((ROOT / "pythlib" / name).read_text(encoding="utf-8"), filename=name)
        imported = [alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
        imported += [node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module]
        assert "aoi_layout" not in imported
