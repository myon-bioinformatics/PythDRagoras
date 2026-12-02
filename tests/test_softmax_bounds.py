"""Independent numeric checks and counterexamples for probability bounds."""
import math
from itertools import product
import pytest
from pythdragoras import DataError, sigmoid, softmax, softmax_top_bounds


def test_sigmoid_and_softmax_known_values():
    assert sigmoid(0) == 0.5
    assert sigmoid(math.log(4)) == pytest.approx(0.8)
    assert sigmoid(-math.log(4)) == pytest.approx(0.2)
    assert sigmoid(-1000) == 0
    assert sigmoid(1000) == 1
    assert softmax([math.log(2), math.log(3), 0]) == pytest.approx([1/3, 1/2, 1/6])
    assert softmax([10000, 10000, 10000]) == pytest.approx([1/3] * 3)
    assert softmax([1000, 0, -1000]) == [1, 0, 0]
    assert softmax([42]) == [1]


def test_top_probability_bounds_against_direct_exponentiation():
    for values in product(range(-3, 4), repeat=3):
        top, runner, _ = sorted(values, reverse=True)
        lo, hi = softmax_top_bounds(3, top - runner)
        expected = math.exp(top) / sum(math.exp(x) for x in values)
        assert lo - 1e-15 <= expected <= hi + 1e-15
        assert max(softmax(values)) == pytest.approx(expected)
        assert softmax([x + 1000 for x in values]) == pytest.approx(softmax(values))


def test_sharp_lower_and_two_class_bounds():
    lo, hi = softmax_top_bounds(4, 2)
    assert lo == pytest.approx(max(softmax([2, 0, 0, 0])))
    assert 0.71 < lo < hi < 0.89
    assert softmax_top_bounds(2, 3) == pytest.approx((sigmoid(3), sigmoid(3)))


@pytest.mark.parametrize("n,d", [(1, 2), (True, 2), (3, -1), (3, math.inf)])
def test_reject_invalid_bounds(n, d):
    with pytest.raises(DataError):
        softmax_top_bounds(n, d)


@pytest.mark.parametrize("values", [[], [math.inf], [math.nan], [False], ["2"]])
def test_reject_invalid_logits(values):
    with pytest.raises(DataError):
        softmax(values)
