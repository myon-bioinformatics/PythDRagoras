"""Tests for pythlib.locale_propositions."""

import unittest

from pythlib.locale_propositions import (
    evaluate_locale_propositions,
    generate_locale_propositions,
)


class LocalePropositionsTests(unittest.TestCase):
    def test_deduplicates_and_orders_static_before_browser(self) -> None:
        targets = [
            {"id": "world-en", "kind": "browser", "action": "select_lang:en"},
            {"id": "home-en", "kind": "static", "route": "/en/"},
            {"id": "home-en-dup", "kind": "static", "route": "/en/"},
        ]
        props = generate_locale_propositions(targets)
        self.assertEqual([p["kind"] for p in props], ["static", "browser"])
        self.assertEqual([p["target_id"] for p in props], ["home-en", "world-en"])

    def test_short_circuits_on_static_failure_before_launching_browser(self) -> None:
        calls: list[str] = []

        def run_static(prop):
            calls.append(prop["target_id"])
            return [{"kind": "text", "text": "未翻訳"}]

        def run_browser(prop):
            calls.append(prop["target_id"])
            return []

        report = evaluate_locale_propositions(
            [
                {"id": "world-en", "kind": "browser", "action": "select_lang:en"},
                {"id": "home-en", "kind": "static", "route": "/en/"},
            ],
            run_static=run_static,
            run_browser=run_browser,
        )
        self.assertEqual(report["verdict"], "Rejected")
        self.assertEqual(report["steps_run"], 1)
        self.assertEqual(report["steps_total"], 2)
        self.assertEqual(calls, ["home-en"])
        self.assertIs(report["propositions"][0]["verdict"], False)
        self.assertIsNone(report["propositions"][1]["verdict"])

    def test_missing_runner_produces_inconclusive_three_valued_verdict(self) -> None:
        report = evaluate_locale_propositions(
            [
                {"id": "home-en", "kind": "static", "route": "/en/"},
                {"id": "world-en", "kind": "browser", "action": "select_lang:en"},
            ],
            run_static=lambda _p: [],
            run_browser=None,
        )
        self.assertEqual(report["verdict"], "Inconclusive")
        self.assertEqual(report["steps_run"], 1)
        self.assertIs(report["propositions"][0]["verdict"], True)
        self.assertIsNone(report["propositions"][1]["verdict"])

    def test_all_clean_is_supported(self) -> None:
        report = evaluate_locale_propositions(
            [
                {"id": "home-en", "kind": "static", "route": "/en/"},
                {"id": "world-en", "kind": "browser", "action": "select_lang:en"},
            ],
            run_static=lambda _p: [],
            run_browser=lambda _p: [],
        )
        self.assertEqual(report["verdict"], "Supported")
        self.assertEqual(report["steps_run"], 2)

    def test_cached_receipt_skips_execution_while_preserving_verdict(self) -> None:
        cache: dict[str, list] = {}
        calls: list[str] = []

        def run_browser(prop):
            calls.append(prop["target_id"])
            return []

        targets = [{"id": "world-en", "kind": "browser", "action": "select_lang:en", "digest": "a" * 64}]
        first = evaluate_locale_propositions(
            targets,
            run_browser=run_browser,
            lookup_cached=lambda p: cache.get(p["digest"]),
            store_cached=lambda p, f: cache.__setitem__(p["digest"], f),
        )
        second = evaluate_locale_propositions(
            targets,
            run_browser=run_browser,
            lookup_cached=lambda p: cache.get(p["digest"]),
        )
        self.assertEqual(first["steps_run"], 1)
        self.assertEqual(second["steps_run"], 0)
        self.assertEqual(second["verdict"], "Supported")
        self.assertTrue(second["propositions"][0]["cached"])
        self.assertEqual(calls, ["world-en"])

    def test_binary_cache_interface_shortcut(self) -> None:
        cache: dict[str, bytes] = {}
        calls: list[str] = []
        targets = [{"id": "home-en", "kind": "static", "route": "/en/", "digest": "b" * 64}]

        first = evaluate_locale_propositions(
            targets,
            run_static=lambda p: (calls.append(p["target_id"]), [])[1],
            cache=cache,
        )
        second = evaluate_locale_propositions(
            targets,
            run_static=lambda p: (calls.append(p["target_id"]), [])[1],
            cache=cache,
        )
        self.assertEqual(first["steps_run"], 1)
        self.assertEqual(second["steps_run"], 0)
        self.assertEqual(calls, ["home-en"])
        with self.assertRaises(ValueError):
            evaluate_locale_propositions(targets, cache=cache, lookup_cached=lambda _p: None)


if __name__ == "__main__":
    unittest.main()
