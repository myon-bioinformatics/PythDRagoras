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
