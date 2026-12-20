"""Range screening: hard exclusions are conditional, reference ranges are not laws."""
import math
import pytest
from pythdragoras import DataError, range_screen


def rule(key, *, kind="hard", unit="degC", **kwargs):
    return {"id": key, "kind": kind, "unit": unit, "source": "illustrative premise", **kwargs}


def test_context_and_empirical_reference_are_different():
    rules = [
        rule("absolute-zero", lower=-273.15),
        rule("pure-water-equilibrium", lower=0, upper=100,
             requires={"material": "pure water", "pressure": "1 atm", "state": "equilibrium liquid"}),
        rule("room-reference", kind="typical", lower=15, upper=30),
    ]
    result = range_screen([-300, 20, 50, 100, 150], rules, unit="degC",
                          facts={"material": "pure water", "pressure": "1 atm",
                                 "state": "equilibrium liquid"})
    assert [c["status"] for c in result["candidates"]] == [
        "rejected", "not_excluded", "outside_reference", "outside_reference", "rejected"]
    assert result["hard_interval"] == {
        "lower": 0, "upper": 100, "lower_closed": True, "upper_closed": True}
    assert result["candidates"][2]["violated_hard"] == []
    assert result["candidates"][2]["outside_typical"] == ["room-reference"]


def test_unknown_context_and_mismatched_unit_never_exclude():
    rules = [rule("phase", upper=100, requires={"pressure": "1 atm"}),
             rule("kelvin", unit="K", lower=0)]
    for facts, reason in [({}, "missing_assumptions"),
                          ({"pressure": "high"}, "assumption_mismatch")]:
        result = range_screen([150], rules, unit="degC", facts=facts)
        assert result["candidates"][0]["status"] == "undetermined"
        assert result["hard_interval"] is None
        assert result["skipped"] == [{"id": "phase", "reason": reason},
                                     {"id": "kelvin", "reason": "unit_mismatch"}]


def test_open_endpoints_and_intersection():
    result = range_screen([0, 1, 9, 10], [
        rule("a", lower=0, lower_closed=False),
        rule("b", lower=-2, upper=10, upper_closed=False),
        rule("c", lower=0, upper=10),
    ], unit="degC")
    assert result["hard_interval"] == {
        "lower": 0, "upper": 10, "lower_closed": False, "upper_closed": False}
    assert [c["status"] for c in result["candidates"]] == [
        "rejected", "not_excluded", "not_excluded", "rejected"]


@pytest.mark.parametrize("upper", [4, 5])
def test_inconsistent_hard_premises_are_not_a_verdict(upper):
    result = range_screen([4, 5, 6], [
        rule("a", lower=5, lower_closed=False), rule("b", upper=upper)
    ], unit="degC")
    assert result["status"] == "conflict"
    assert result["hard_interval"] is None
    assert all(row["status"] == "conflict" for row in result["candidates"])


def test_typical_disagreement_never_causes_hard_conflict():
    result = range_screen([5], [
        rule("a", kind="typical", upper=0), rule("b", kind="typical", lower=10)
    ], unit="degC")
    assert result["status"] == "ok"
    assert result["candidates"][0]["status"] == "outside_reference"
    assert result["candidates"][0]["outside_typical"] == ["a", "b"]


@pytest.mark.parametrize("bad", [True, math.inf, math.nan, "1"])
def test_nonfinite_or_wrong_type(bad):
    with pytest.raises(DataError):
        range_screen([bad], [], unit="degC")
    with pytest.raises(DataError):
        range_screen([1], [rule("bad", lower=bad)], unit="degC")


@pytest.mark.parametrize("rules", [
    [rule("a", lower=2, upper=1)],
    [rule("a", lower=1, upper=1, upper_closed=False)],
    [rule("a", lower=1), rule("a", upper=2)],
    [rule("a", lower=1, requires={"pressure": 1})],
    [rule("a", lower=1, source="")],
])
def test_invalid_rule(rules):
    with pytest.raises(DataError):
        range_screen([1], rules, unit="degC")

def test_anchor_enclosures_skip_only_candidates_that_cannot_match():
    # At t=2 these families bound the measured position, without evaluating
    # the rest of the trajectory. An uncertain family must still be evaluated.
    candidates = [
        {"lower": 1, "upper": 2}, {"lower": 2, "upper": 3},
        {"lower": 3, "upper": 3}, {"lower": 3, "lower_closed": False}, {},
    ]
    goals = [rule("t=2", unit="m", lower=3, upper=3, requires={"time_s": "2"})]
    screened = range_screen(candidates, goals, unit="m", facts={"time_s": "2"})
    assert [row["status"] for row in screened["candidates"]] == [
        "rejected", "not_excluded", "not_excluded", "rejected", "undetermined"]
    # Brute-force oracle on defined positions at t=2. In particular the
    # unknown candidate really matches, so treating it as rejected is wrong.
    evaluated = []
    def evaluate(index):
        evaluated.append(index)
        return [2, 3, 3, 4, 3][index] == 3
    def run(indices):
        return [i for i in indices if evaluate(i)]
    assert run(range(5)) == [1, 2, 4] and len(evaluated) == 5
    evaluated.clear()
    assert run(i for i, row in enumerate(screened["candidates"])
               if row["status"] != "rejected") == [1, 2, 4]
    assert evaluated == [1, 2, 4]
    assert all(row["status"] == "undetermined" for row in
               range_screen(candidates, goals, unit="m")["candidates"])


def test_interval_references_conflict_and_touching_endpoints():
    candidates = [{"lower": 5, "upper": 6}, {"lower": 5, "lower_closed": False}, {}]
    typical = [rule("reference", kind="typical", upper=5)]
    assert [row["status"] for row in range_screen(candidates, typical, unit="degC")["candidates"]] == [
        "not_excluded", "outside_reference", "undetermined"]
    hard = [rule("min", lower=5), rule("max", upper=5, upper_closed=False)]
    assert all(row["status"] == "conflict" for row in
               range_screen(candidates, hard, unit="degC")["candidates"])


@pytest.mark.parametrize("candidate", [
    {"upper": math.inf}, {"lower": 2, "upper": 1},
    {"lower": 1, "upper": 1, "upper_closed": False},
    {"upper_closed": 0}, {"unit": "m"},
])
def test_invalid_candidate_ranges_fail_closed(candidate):
    with pytest.raises(DataError):
        range_screen([candidate], [], unit="m")
