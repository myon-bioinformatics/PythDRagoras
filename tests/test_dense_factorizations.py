"""LU, QR, and Cholesky on small dense matrices."""
import math

import pythdragoras as generic
import pytest


def _mul(A, B):
    return [[math.fsum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _max_abs(A, B):
    return max(abs(A[i][j] - B[i][j]) for i in range(len(A)) for j in range(len(A[0])))


class TestDenseFactorization:
    def test_lu_reconstructs_a_pivoted_matrix(self):
        matrix = [[0.0, 2.0, 1.0], [1.0, 1.0, 0.0], [2.0, 0.0, 1.0]]
        P, L, U = generic.lu(matrix)
        assert _max_abs(_mul(P, matrix), _mul(L, U)) < 1e-12
        assert [L[i][i] for i in range(3)] == [1.0, 1.0, 1.0]
        assert all(abs(L[i][j]) < 1e-15 for i in range(3) for j in range(i + 1, 3))
        assert all(abs(U[i][j]) < 1e-15 for i in range(3) for j in range(i))

    def test_qr_has_orthonormal_columns_and_reconstructs(self):
        matrix = [[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]]
        Q, R = generic.qr(matrix)
        assert _max_abs(_mul(Q, R), matrix) < 1e-12
        gram = _mul([[Q[i][j] for i in range(3)] for j in range(2)], Q)
        identity = [[1.0 if i == j else 0.0 for j in range(2)] for i in range(2)]
        assert _max_abs(gram, identity) < 1e-12
        assert all(abs(R[i][j]) < 1e-15 for i in range(2) for j in range(i))

    def test_cholesky_reconstructs_a_symmetric_positive_definite_matrix(self):
        matrix = [[4.0, 2.0, 0.0], [2.0, 5.0, 1.0], [0.0, 1.0, 3.0]]
        L = generic.cholesky(matrix)
        LT = [[L[j][i] for j in range(3)] for i in range(3)]
        assert _max_abs(_mul(L, LT), matrix) < 1e-12
        assert all(abs(L[i][j]) < 1e-15 for i in range(3) for j in range(i + 1, 3))

    def test_factorizations_reject_bad_shapes_and_singular_inputs(self):
        with pytest.raises(ValueError):
            generic.lu([[1.0, 2.0]])
        with pytest.raises(ValueError):
            generic.lu([[1.0, 2.0], [2.0, 4.0]])
        with pytest.raises(ValueError):
            generic.qr([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        with pytest.raises(ValueError):
            generic.cholesky([[1.0, 2.0], [0.0, 1.0]])
        with pytest.raises(ValueError):
            generic.cholesky([[1.0, 2.0], [2.0, 1.0]])



def test_exact_rational_valuations_and_product_formula():
    from fractions import Fraction

    primes = (2, 3, 5, 7, 11)
    for x in (Fraction(-18, 35), Fraction(121, 32), Fraction(1, 1),
              Fraction(2**100, 3**40), Fraction(-5, 77)):
        product = abs(x)
        for p in primes:
            product *= generic.rational_p_adic_absolute(x, p)
        assert product == 1
    assert generic.rational_p_adic_valuation(Fraction(-18, 35), 3) == 2
    assert generic.rational_p_adic_valuation(Fraction(1, 32), 2) == -5
    assert generic.rational_p_adic_valuation(0, 2) is None
    assert generic.rational_p_adic_absolute(0, 2) == Fraction(0)
    assert generic.rational_p_adic_absolute(Fraction(1, 32), 2) == Fraction(32)
    values = [Fraction(a, b) for a in range(-4, 5) for b in range(1, 5)]
    for p in primes:
        for x in values:
            for y in values:
                abs_x = generic.rational_p_adic_absolute(x, p)
                abs_y = generic.rational_p_adic_absolute(y, p)
                assert generic.rational_p_adic_absolute(x*y, p) == abs_x * abs_y
                assert generic.rational_p_adic_absolute(x+y, p) <= max(abs_x, abs_y)


def test_exact_matrix_rank_over_rationals_and_prime_fields():
    from fractions import Fraction
    from itertools import product

    # Independent 2x2 determinant criterion, not another elimination path.
    for p in (2, 3, 5):
        for a, b, c, d in product(range(p), repeat=4):
            expected = 2 if (a*d-b*c) % p else int(any((a,b,c,d)))
            assert generic.exact_matrix_rank([[a,b],[c,d]], prime=p) == expected
    for a, b, c, d in product(range(-2, 3), repeat=4):
        expected = 2 if a*d-b*c else int(any((a,b,c,d)))
        assert generic.exact_matrix_rank([[a,b],[c,d]]) == expected
    # 3x3 oracle uses explicit determinant and minors. No row operations.
    import random
    from itertools import combinations

    rng = random.Random(2718)
    for p in (None, 2, 3, 5, 7):
        def nonzero(n):
            return bool(n if p is None else n % p)
        for _ in range(200):
            m = [[rng.randrange(-5, 6) for j in range(3)] for i in range(3)]
            a,b,c = m[0]
            d,e,f = m[1]
            g,h,i = m[2]
            det = a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
            minors = [m[r][u]*m[s][v]-m[r][v]*m[s][u]
                      for r,s in combinations(range(3),2)
                      for u,v in combinations(range(3),2)]
            expected = 3 if nonzero(det) else 2 if any(map(nonzero,minors)) else int(
                any(nonzero(value) for row in m for value in row))
            assert generic.exact_matrix_rank(m, prime=p) == expected
    matrix = [[2**60, 2**60+1], [2**60+1, 2**60+2]]
    assert generic.exact_matrix_rank(matrix) == 2
    assert generic.exact_matrix_rank([[1, 0], [0, 6]], prime=3) == 1
    assert generic.exact_matrix_rank([[1, 0], [0, 6]], prime=5) == 2
    matrix = [[Fraction(2,3), Fraction(4,3), 0], [1,2,0], [0,0,1]]
    original = [row[:] for row in matrix]
    assert generic.exact_matrix_rank(matrix) == 2
    assert generic.exact_matrix_rank(matrix, prime=5) == 2
    assert matrix == original
    assert generic.exact_matrix_rank([[0,0,0],[0,0,0]]) == 0
    assert generic.exact_matrix_rank([[0,1,2]]) == 1
    assert generic.exact_matrix_rank([[0],[1],[2]], prime=2) == 1
    assert generic.exact_matrix_rank([[1,2],[2,4]], prime=2147483647) == 1


def test_exact_field_inputs_reject_nonprime_denominator_and_float():
    from fractions import Fraction

    for prime in (True, 1, -3, 4, 9, 2.0, 2**31):
        with pytest.raises(ValueError):
            generic.rational_p_adic_valuation(1, prime)
        with pytest.raises(ValueError):
            generic.exact_matrix_rank([[1]], prime=prime)
    for bad in (True, 1.0, float("nan"), "1"):
        with pytest.raises(ValueError):
            generic.rational_p_adic_absolute(bad, 2)
        with pytest.raises(ValueError):
            generic.exact_matrix_rank([[bad]])
    with pytest.raises(ValueError, match="denominator"):
        generic.exact_matrix_rank([[Fraction(1, 3)]], prime=3)
    for bad in ([], [[]], [[1], [1,2]], [[0]*257], [[0]]*257, "x"):
        with pytest.raises(ValueError):
            generic.exact_matrix_rank(bad)
