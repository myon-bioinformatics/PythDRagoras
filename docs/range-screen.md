# Contextual range screening

Before a numerical calculation, use known boundaries and reference ranges to reduce work.
After the calculation, use the same evidence to flag suspect results. A candidate that is
not excluded is not proved correct.

- **Hard:** a mathematical or physical bound under explicitly stated assumptions.
- **Typical:** an empirical or practical reference; being outside it is a flag, not a rejection.
- **Inactive:** units or assumptions do not match, or a required fact is missing.
- **Conflict:** applicable hard ranges have an empty intersection; review the premises rather than declaring every candidate impossible.

Example (illustrative, rounded Celsius temperature references):

```python
from pythdragoras import range_screen

rules = [
    {"id": "absolute-zero", "unit": "degC", "kind": "hard", "lower": -273.15,
     "source": "ordinary thermodynamic temperature: 0 K = -273.15 degC"},
    {"id": "liquid-water", "unit": "degC", "kind": "hard", "lower": 0, "upper": 100,
     "requires": {"material": "pure water", "pressure": "1 atm", "state": "equilibrium liquid"},
     "source": "illustrative rounded phase boundaries at approximately 1 atm"},
    {"id": "room-example", "unit": "degC", "kind": "typical", "lower": 15, "upper": 30,
     "source": "example practical reference interval, not a physical law"},
]
report = range_screen([-300, 20, 70, 150], rules, unit="degC",
                      facts={"material": "pure water", "pressure": "1 atm",
                             "state": "equilibrium liquid"})
# rejected, not_excluded, outside_reference, rejected
```

For exact decisions use validated bounds for the precise pressure, composition, equilibrium
and measurement uncertainty. Phase coexistence is possible at a transition; metastable
liquid can exist beyond equilibrium boundaries. The rounded example is not an authoritative
phase model. Equipment labels (home, lab, factory) alone do not imply hard temperatures.
The engine does not infer facts or convert units. It retains each supplied source and reports
skipped rules. Endpoint openness is explicit. No subject-specific values are built into the
engine, and there is no new dependency or compatibility layer.

## Use a known coordinate before evaluating a trajectory

Supply a certified enclosure of each candidate's predicted value at the same
coordinate and in the same units. For a measured coordinate, use a validated
observation interval rather than an exact point when measurement is uncertain.

```python
candidate_bounds = [
    {"lower": 1, "upper": 2},  # cannot meet the anchor
    {"lower": 2, "upper": 3},  # touches it: keep
    {},                      # no known bounds: keep
]
anchor = [{"id": "position-at-2s", "unit": "m", "kind": "hard",
           "lower": 3, "upper": 3, "requires": {"time_s": "2"},
           "source": "exact anchor (2 s, 3 m) in the example"}]
report = range_screen(candidate_bounds, anchor, unit="m", facts={"time_s": "2"})
remaining = [i for i, row in enumerate(report["candidates"])
             if row["status"] != "rejected"]
assert remaining == [1, 2]
```

An enclosure is supplied by the caller; this does not fit a curve, compute
bounds, infer missing properties or certify floating-point rounding. Use
outward bounds when numerical estimates may be inexact. Typical rules cannot
discard a candidate. Candidate rows retain input order and record their
enclosure in `value`; the scalar report and its existing point chart are
unchanged. This is not yet a chart for candidate intervals.
