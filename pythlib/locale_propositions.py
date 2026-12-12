"""Proposition generator and minimum-step evaluator for English-mode leak checks.

Composes with BlueProbe (static HTML/DOM) and BrowserTestKit (live Playwright DOM)
without importing either: callers pass the check callbacks, and PythDRagoras owns
proposition generation, deduplication, cheapest-first ordering, short-circuiting on
the first universal counterexample, and three-valued verdicts (True / False / None).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from typing import Any


def generate_locale_propositions(
    targets: Sequence[Mapping[str, Any]],
    *,
    target_lang: str = "en",
) -> list[dict[str, Any]]:
    """Generate deduplicated universal propositions ordered cheapest-first (static -> browser)."""
    if not isinstance(targets, (list, tuple)) or not targets:
        raise ValueError("targets must be a non-empty sequence")
    if not isinstance(target_lang, str) or not target_lang.strip():
        raise ValueError("target_lang must be a non-empty string")

    seen_keys: set[tuple[str, str, str]] = set()
    static_props: list[dict[str, Any]] = []
    browser_props: list[dict[str, Any]] = []

    for idx, raw in enumerate(targets):
        if not isinstance(raw, Mapping):
            raise ValueError(f"target[{idx}] must be a mapping")
        tid = str(raw.get("id") or "").strip()
        kind = str(raw.get("kind") or "").strip()
        locator = str(raw.get("locator") or raw.get("route") or raw.get("action") or "").strip()
        if not tid or kind not in ("static", "browser") or not locator:
            raise ValueError(
                f"target[{idx}] requires non-empty id, kind in ('static', 'browser'), and locator/route/action"
            )
        dedup_key = (kind, locator, target_lang.strip().lower())
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        prop = {
            "id": f"locale:{target_lang}:{tid}",
            "target_id": tid,
            "kind": kind,
            "locator": locator,
            "target_lang": target_lang,
            "digest": raw.get("digest"),
            "strength": "always",
            "statement": f"{tid} ({kind}:{locator}) has 0 non-{target_lang} leaks",
        }
        if kind == "static":
            static_props.append(prop)
        else:
            browser_props.append(prop)

    # Static (BlueProbe) checks always precede live browser (BTK) checks.
    return static_props + browser_props


def evaluate_locale_propositions(
    targets: Sequence[Mapping[str, Any]],
    *,
    run_static: Callable[[dict[str, Any]], Sequence[Any]] | None = None,
    run_browser: Callable[[dict[str, Any]], Sequence[Any]] | None = None,
    cache: Any = None,
    lookup_cached: Callable[[dict[str, Any]], Sequence[Any] | None] | None = None,
    store_cached: Callable[[dict[str, Any]], Sequence[Any]] | None = None,
    target_lang: str = "en",
    stop_on_failure: bool = True,
) -> dict[str, Any]:
    """Evaluate generated locale propositions in minimum steps with three-valued verdicts."""
    if cache is not None and (lookup_cached is not None or store_cached is not None):
        raise ValueError("pass either cache or lookup_cached/store_cached, not both")

    if cache is not None:
        def _cache_lookup(prop: dict[str, Any]) -> Sequence[Any] | None:
            key = prop.get("digest")
            if isinstance(key, str) and key in cache:
                return json.loads(bytes(cache[key]).decode("utf-8"))
            return None

        def _cache_store(prop: dict[str, Any], found: Sequence[Any]) -> None:
            key = prop.get("digest")
            if isinstance(key, str):
                cache[key] = json.dumps(list(found), ensure_ascii=False).encode("utf-8")

        lookup_cached = _cache_lookup
        store_cached = _cache_store

    propositions = generate_locale_propositions(targets, target_lang=target_lang)
    results: list[dict[str, Any]] = []
    halted = False
    steps_run = 0

    for prop in propositions:
        if halted:
            results.append({**prop, "verdict": None, "findings": None, "skipped": True, "cached": False})
            continue

        cached_findings = lookup_cached(prop) if lookup_cached is not None else None
        if cached_findings is not None:
            findings = list(cached_findings)
            passed = len(findings) == 0
            results.append({**prop, "verdict": passed, "findings": findings, "skipped": False, "cached": True})
            if not passed and stop_on_failure:
                halted = True
            continue

        runner = run_static if prop["kind"] == "static" else run_browser
        if runner is None:
            results.append({**prop, "verdict": None, "findings": None, "skipped": True, "cached": False})
            continue

        findings = list(runner(prop))
        steps_run += 1
        if store_cached is not None:
            store_cached(prop, findings)
        passed = len(findings) == 0
        results.append({**prop, "verdict": passed, "findings": findings, "skipped": False, "cached": False})
        if not passed and stop_on_failure:
            halted = True

    verdicts = [r["verdict"] for r in results]
    if any(v is False for v in verdicts):
        overall = "Rejected"
    elif any(v is None for v in verdicts):
        overall = "Inconclusive"
    else:
        overall = "Supported"

    return {
        "verdict": overall,
        "target_lang": target_lang,
        "steps_run": steps_run,
        "steps_total": len(propositions),
        "propositions": results,
    }
