"""PythDRagoras — 本当にその説明で十分か？ 汎用版（標準ライブラリだけ・この 1 ファイルで動く）

題材を問わない計算だけを置く。シーズン表の検証（残差・順位の偏り・命題の実行）は pythlib/season.py。

  🧮 classification_metrics(tp, fp, fn, tn)  混同行列の指標（pythlib/propositions.py もこれを使う）
  🎲 binom_tail / run_tail / markov_run_tail  回数・連続の珍しさ
  📏 wilson_interval(k, n)                  二項比率の Wilson 信頼区間
  ✂️ apply_exclusions(rows, exclude, key)     理由つきの除外。何を・なぜ除いたかを返す
  🧱 littlebit(M, rank, stages)               低ランク × 符号の二値化 × スケール（交互最小二乗）
  📐 regularized_lstsq / project_on_linear_vertex_basis
                                          正則化最小二乗と、線形頂点基底への射影
  📐 linear_basis_vertices / vertex_normals  係数から頂点を作り、面積重みの法線を返す
  📐 convert_basis_coefficients / barycentric_landmarks
                                          別の線形基底への係数変換と、重心座標の標点
  📐 pinhole_project / pinhole_intrinsics_from_image
                                          ピンホール投影と、画像サイズからの焦点距離
  📐 lu / qr / cholesky                     部分ピボット付き LU、薄い QR、対称正定値のコレスキー
  📏 overlap_bounds(X, rank, stages)          行どうしの内積の近似と、Cauchy–Schwarz で示せる誤差幅
  🔝 mcc_upper(...)                           tp・fp が区間にあるときの MCC の上限
  🔢 to_bits / or_counts                      0/1 の列を整数のビット列にして、OR の tp・fp を popcount で数える

  python pythdragoras.py metrics 40 10 5 45
  python pythdragoras.py littlebit matrix.json --rank 2

LittleBit は発想と計算手法だけを借りる（公式実装の踏襲ではない）。行列は list の list、数百行・列までを想定
（純 Python の片側 Jacobi SVD）。numpy 版は pythlib/littlebit_prune.py で、近似の結果が一致することをテストで確かめる。
"""
from __future__ import annotations

import math
from functools import lru_cache
from fractions import Fraction

_EPS = math.ulp(1.0)


class PropositionError(ValueError):
    """命題ファイルの誤り（終了コード 64）。"""

class DataError(PropositionError):
    """データの誤り。命題が参照する列がない、など（終了コード 65）。"""

def walsh_hadamard8(values, *, half=False):
    """Natural-order integer H8; optional floor(H8/2), not orthonormal.

    The exact transform applied twice gives eight times the input. The half
    form deliberately retains arithmetic right-shift rounding of odd negatives.
    Neither form mutates its input or uses multiplication/floating point.
    """
    if type(half) is not bool or len(values) != 8 or any(type(v) is not int for v in values):
        raise ValueError("FWHT requires eight integers and a boolean half flag")
    out = list(values)
    step = 1
    while step < 8:
        for start in range(0, 8, step << 1):
            for i in range(start, start + step):
                a, b = out[i], out[i + step]
                out[i], out[i + step] = a + b, a - b
        step <<= 1
    return [v >> 1 for v in out] if half else out


def rotate_8bit(value, shift=1):
    """Rotate the low eight bits left; shifts wrap modulo eight."""
    value &= 255
    shift &= 7
    return ((value << shift) | (value >> (8 - shift))) & 255


def ternary_mask_l1(ap, an, bp, bn):
    """L1 distance for ternary vectors encoded by disjoint nonnegative masks.

    Each positive-to-negative change costs two; vacancy transitions cost one.
    The caller supplies valid disjoint masks (the survey encoders enforce this).
    """
    conflict = ((ap & bn) | (an & bp)).bit_count()
    vacancy = ((ap | an) ^ (bp | bn)).bit_count()
    return (conflict << 1) + vacancy


def classification_metrics(tp: int, fp: int, fn: int, tn: int) -> dict:
    """Diagnostic classification axes; never change a proposition's verdict."""
    if any(type(v) is not int or v < 0 for v in (tp, fp, fn, tn)):
        raise DataError("confusion counts must be nonnegative integers")
    n = tp + fp + fn + tn
    divide = lambda a, b: a / b if b else None
    recall, specificity = divide(tp, tp + fn), divide(tn, tn + fp)
    denominator = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    values = dict(precision=divide(tp, tp + fp), recall=recall,
                  f1=divide(2 * tp, 2 * tp + fp + fn), accuracy=divide(tp + tn, n),
                  balanced_accuracy=(recall + specificity) / 2 if recall is not None and specificity is not None else None,
                  mcc=divide(tp * tn - fp * fn, denominator))
    reasons = dict(precision="no_positive_predictions", recall="no_positive_targets",
                   f1="no_positive_predictions_or_targets", accuracy="no_determined_units",
                   balanced_accuracy="missing_target_class", mcc="constant_prediction_or_target")
    return dict(n=n, tp=tp, fp=fp, fn=fn, tn=tn, **values,
                none_reasons={key: reasons[key] if value is None else None for key, value in values.items()})


def _finite_logit(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise DataError("logits must be finite real numbers")
    return value


def sigmoid(x: float) -> float:
    """Stable logistic function. Branch on the sign to avoid exp overflow."""
    x = _finite_logit(x)
    if x >= 0:
        return 1 / (1 + math.exp(-x))
    z = math.exp(x)
    return z / (1 + z)


def softmax(logits) -> list[float]:
    """Normalize finite logits by subtracting the maximum before exponentiating."""
    values = [_finite_logit(x) for x in logits]
    if not values:
        raise DataError("softmax requires at least one logit")
    top = max(values)
    weights = [math.exp(x - top) for x in values]
    total = math.fsum(weights)
    return [w / total for w in weights]


def softmax_top_bounds(count: int, gap: float) -> tuple[float, float]:
    """Bounds for the largest softmax probability from n and top-minus-runner-up.

    With d >= 0, 1/(1+(n-1)exp(-d)) <= p_max <= 1/(1+exp(-d)).
    Both limits coincide for two classes. These are real-arithmetic bounds
    evaluated in floating point, not certified outward-rounded intervals.
    """
    if type(count) is not int or count < 2:
        raise DataError("count must be an integer >= 2")
    gap = _finite_logit(gap)
    if gap < 0:
        raise DataError("top minus runner-up gap must be nonnegative")
    return sigmoid(gap - math.log(count - 1)), sigmoid(gap)


def _range_number(value):
    if type(value) is int or type(value) is float and math.isfinite(value):
        return value
    raise DataError("range values must be finite integers or floats")


def range_screen(candidates, rules, *, unit: str, facts=None) -> dict:
    """Screen scalar candidates or certified candidate ranges, without evaluating the target.

    Rules are records with id, unit, kind ('hard' or 'typical'), source,
    optional lower/upper (None is unbounded), lower_closed/upper_closed
    (default True) and requires (exact string-valued context facts).
    Only applicable hard rules can reject; typical rules flag candidates.
    Missing assumptions and unit mismatches are reported, never guessed.
    Comparisons are of supplied numbers, with no conversion or rounding.
    A candidate mapping uses lower/upper and optional lower_closed/upper_closed
    with the same endpoint semantics. Omit both bounds when unknown. Keep a
    candidate unless its enclosure is disjoint from the allowed range.
    """
    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())

    def context(value):
        return isinstance(value, dict) and all(
            nonempty(k) and nonempty(v) for k, v in value.items())

    facts = {} if facts is None else facts
    if not nonempty(unit) or not context(facts):
        raise DataError("range screening needs a unit and string-valued facts")
    if not isinstance(candidates, (tuple, list)) or not isinstance(rules, (tuple, list)):
        raise DataError("candidates and rules must be sequences")
    active, skipped, seen = [], [], set()
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) - {
            "id", "unit", "kind", "source", "lower", "upper",
            "lower_closed", "upper_closed", "requires"
        }:
            raise DataError("invalid range rule fields")
        key = rule.get("id")
        kind = rule.get("kind")
        if (not nonempty(key) or key in seen or not nonempty(rule.get("unit"))
                or kind not in ("hard", "typical") or not nonempty(rule.get("source"))):
            raise DataError("range rules need distinct ids, unit, kind and source")
        seen.add(key)
        lower, upper = rule.get("lower"), rule.get("upper")
        lc, uc = rule.get("lower_closed", True), rule.get("upper_closed", True)
        required = rule.get("requires", {})
        if type(lc) is not bool or type(uc) is not bool or not context(required):
            raise DataError("invalid range endpoints or assumptions")
        if lower is None and upper is None:
            raise DataError("range needs at least one endpoint")
        if lower is not None:
            lower = _range_number(lower)
        if upper is not None:
            upper = _range_number(upper)
        if lower is not None and upper is not None and (
                lower > upper or lower == upper and not (lc and uc)):
            raise DataError("empty range rule")
        if rule["unit"] != unit:
            skipped.append({"id": key, "reason": "unit_mismatch"})
        elif any(k not in facts for k in required):
            skipped.append({"id": key, "reason": "missing_assumptions"})
        elif any(facts[k] != v for k, v in required.items()):
            skipped.append({"id": key, "reason": "assumption_mismatch"})
        else:
            active.append({**rule, "lower": lower, "upper": upper,
                           "lower_closed": lc, "upper_closed": uc})
    hard = [r for r in active if r["kind"] == "hard"]
    typical = [r for r in active if r["kind"] == "typical"]
    lows = [r["lower"] for r in hard if r["lower"] is not None]
    highs = [r["upper"] for r in hard if r["upper"] is not None]
    lower, upper = max(lows, default=None), min(highs, default=None)
    lc = all(r["lower_closed"] for r in hard if r["lower"] == lower)
    uc = all(r["upper_closed"] for r in hard if r["upper"] == upper)
    conflict = lower is not None and upper is not None and (
        lower > upper or lower == upper and not (lc and uc))

    def outside(bounds, rule):
        lo, hi, closed_lo, closed_hi = bounds
        rule_lo, rule_hi = rule["lower"], rule["upper"]
        return ((hi is not None and rule_lo is not None and
                 (hi < rule_lo or hi == rule_lo and not (closed_hi and rule["lower_closed"])))
                or (lo is not None and rule_hi is not None and
                    (lo > rule_hi or lo == rule_hi and not (closed_lo and rule["upper_closed"]))))

    rows = []
    for value in candidates:
        if isinstance(value, dict):
            if set(value) - {"lower", "upper", "lower_closed", "upper_closed"}:
                raise DataError("invalid candidate range fields")
            lo, hi = (None if value.get(key) is None else _range_number(value[key])
                      for key in ("lower", "upper"))
            closed_lo, closed_hi = value.get("lower_closed", True), value.get("upper_closed", True)
            if type(closed_lo) is not bool or type(closed_hi) is not bool:
                raise DataError("invalid candidate range endpoints")
            if lo is not None and hi is not None and (lo > hi or lo == hi and not (closed_lo and closed_hi)):
                raise DataError("empty candidate range")
            bounds = lo, hi, closed_lo, closed_hi
            value = {"lower": lo, "upper": hi, "lower_closed": closed_lo, "upper_closed": closed_hi}
        else:
            point = _range_number(value)
            bounds = point, point, True, True
        violated = [r["id"] for r in hard if outside(bounds, r)]
        atypical = [r["id"] for r in typical if outside(bounds, r)]
        # Inconsistent premises cannot justify a candidate verdict.
        status = ("conflict" if conflict else "rejected" if violated else
                  "outside_reference" if atypical else
                  "not_excluded" if active and bounds[:2] != (None, None) else "undetermined")
        rows.append({"value": value, "status": status,
                     "violated_hard": violated, "outside_typical": atypical})
    return {"unit": unit, "facts": dict(facts), "active": active, "skipped": skipped,
            "status": "conflict" if conflict else "ok",
            "hard_interval": None if not hard or conflict else
            {"lower": lower, "upper": upper, "lower_closed": lc, "upper_closed": uc},
            "candidates": rows}


def wilson_interval(k: int, n: int, z: float = 1.959963984540054, *,
                    digits: int | None = None) -> tuple[float, float]:
    """Wilson score interval for binomial counts; no observations give [0, 1].

    With digits=None return the unrounded bounds. An explicit precision
    rounds the bounds and fixes the exact zero/all-success endpoints for
    threshold comparisons.
    """
    if type(k) is not int or type(n) is not int or not 0 <= k <= n:
        raise ValueError("counts must be integers with 0 <= k <= n")
    if isinstance(z, bool) or not isinstance(z, (int, float)) or not math.isfinite(z) or z <= 0:
        raise ValueError("z must be positive and finite")
    if digits is not None and (type(digits) is not int or digits < 0):
        raise ValueError("digits must be a nonnegative integer or None")
    if n == 0:
        return (0.0, 1.0)
    p, z2 = k / n, z * z
    denominator = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denominator
    lo, hi = max(0.0, center - half), min(1.0, center + half)
    if digits is not None:
        lo = 0.0 if k == 0 else round(lo, digits)
        hi = 1.0 if k == n else round(hi, digits)
    return (lo, hi)


def binom_tail(n: int, k: int, p: float) -> float:
    """P(X >= k), X ~ Binomial(n, p)。"""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def run_tail(n: int, r: int, p: float) -> float:
    """独立な n 回の試行で、確率 p の事象が r 回以上連続する確率。"""
    if r <= 0:
        return 1.0

    @lru_cache(maxsize=None)
    def no_run(i: int, cur: int) -> float:  # 残り i 回で、現在 cur 連続中のとき、r 連続に達しない確率
        if cur >= r:
            return 0.0
        if i == 0:
            return 1.0
        return p * no_run(i - 1, cur + 1) + (1 - p) * no_run(i - 1, 0)

    return 1 - no_run(n, 0)


def markov_run_tail(n: int, r: int, p_bb: float, p_tb: float, pi_b: float) -> float:
    """2状態マルコフ連鎖（下位/上位）で、n シーズン中に下位が r 回以上連続する確率。

    p_bb = P(翌年も下位 | 今年下位), p_tb = P(翌年下位 | 今年上位), pi_b = 最初の年に下位の確率。
    戦力の持ち越し（前年の順位が翌年に影響すること）を入れた帰無仮説。
    """
    if r <= 0:
        return 1.0
    if n == 0:
        return 0.0

    @lru_cache(maxsize=None)
    def no_run(i: int, cur: int, last_bottom: bool) -> float:  # 残り i 年、現在 cur 連続、直前が下位か
        if cur >= r:
            return 0.0
        if i == 0:
            return 1.0
        pb = p_bb if last_bottom else p_tb
        return pb * no_run(i - 1, cur + 1, True) + (1 - pb) * no_run(i - 1, 0, False)

    first = pi_b * no_run(n - 1, 1, True) + (1 - pi_b) * no_run(n - 1, 0, False)
    return 1 - first


def apply_exclusions(table, exclude: list[dict], key: str = "season"):
    """exclude = [{key: 値, "reason": "..."}]。理由のない除外は受け付けない。

    table は dict の list か、polars の DataFrame（列の演算だけ使い、polars は import しない）。残りと、除いた記録を返す。
    """
    for e in exclude:
        if not str(e.get("reason", "")).strip():
            raise ValueError(f"除外には理由が必要: {e}")
    values = [int(e[key]) for e in exclude]
    if hasattr(table, "filter"):
        column = table[key]
        record = [{**e, "rows_removed": int((column == int(e[key])).sum())} for e in exclude]
        return table.filter(~column.is_in(values)), record
    rows = list(table)
    record = [{**e, "rows_removed": sum(1 for r in rows if r.get(key) == int(e[key]))} for e in exclude]
    return [r for r in rows if r.get(key) not in values], record


# ── 🧱 LittleBit（行列は list の list） ─────────────────────────────────────────────

def _matrix(M) -> list[list[float]]:
    rows = [[float(v) for v in row] for row in M]
    if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError("行列は空でない長方形（list の list）にする")
    if not all(math.isfinite(v) for r in rows for v in r):
        raise ValueError("行列の値は有限の数にする")
    return rows


def _t(A):
    return [list(col) for col in zip(*A)]


def _mul(A, B):
    Bt = _t(B)
    return [[math.fsum(a * b for a, b in zip(row, col)) for col in Bt] for row in A]


def _checked_prime(prime: int) -> int:
    """Bound trial-division validation to a 31-bit prime modulus."""
    if type(prime) is not int or not 2 <= prime <= 2**31 - 1:
        raise ValueError("prime must be an integer between 2 and 2**31 - 1")
    if prime == 2:
        return prime
    if prime % 2 == 0 or any(prime % d == 0 for d in range(3, math.isqrt(prime) + 1, 2)):
        raise ValueError("modulus must be prime")
    return prime


def _exact_rational(value: int | Fraction) -> Fraction:
    if type(value) not in (int, Fraction):
        raise ValueError("exact rational input must be an integer or Fraction")
    return Fraction(value)


def rational_p_adic_valuation(value: int | Fraction, prime: int) -> int | None:
    """Return v_p(q) exactly, with None representing v_p(0) = +infinity.

    Definition and product formula: MIT 18.785 (2015), Lecture 1, sec. 1.3.
    https://math.mit.edu/classes/18.785/2015fa/LectureNotes1.pdf
    """
    p = _checked_prime(prime)
    q = _exact_rational(value)
    if not q:
        return None

    def exponent(n: int) -> int:
        result = 0
        while n % p == 0:
            n //= p
            result += 1
        return result

    return exponent(abs(q.numerator)) - exponent(q.denominator)


def rational_p_adic_absolute(value: int | Fraction, prime: int) -> Fraction:
    """Return |q|_p = p**(-v_p(q)) without a floating-point conversion."""
    valuation = rational_p_adic_valuation(value, prime)
    return Fraction(0) if valuation is None else Fraction(prime) ** (-valuation)


def exact_matrix_rank(matrix, *, prime: int | None = None) -> int:
    """Rank over Q, or over F_p when a prime modulus is given.

    Entries are integers/Fractions only. Reduction into F_p requires nonzero
    denominators modulo p. Do not round, use a tolerance, or reuse an SVD of
    real floats for this distinct algebraic operation. The matrix is unchanged.
    """
    p = _checked_prime(prime) if prime is not None else None
    if type(matrix) not in (list, tuple) or not 1 <= len(matrix) <= 256:
        raise ValueError("matrix must contain 1 through 256 rows")
    if type(matrix[0]) not in (list, tuple) or not 1 <= len(matrix[0]) <= 256:
        raise ValueError("matrix must contain 1 through 256 columns")
    columns = len(matrix[0])
    rows = []
    for row in matrix:
        if type(row) not in (list, tuple) or len(row) != columns:
            raise ValueError("matrix must be rectangular")
        values = []
        for value in row:
            q = _exact_rational(value)
            if p is None:
                values.append(q)
            else:
                if q.denominator % p == 0:
                    raise ValueError("denominator is not invertible modulo prime")
                values.append(q.numerator * pow(q.denominator, -1, p) % p)
        rows.append(values)
    rank = 0
    for column in range(columns):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        lead = rows[rank][column]
        inverse = pow(lead, -1, p) if p is not None else 0
        for i in range(rank + 1, len(rows)):
            if not rows[i][column]:
                continue
            if p is None:
                factor = rows[i][column] / lead
                for j in range(column, columns):
                    rows[i][j] -= factor * rows[rank][j]
            else:
                factor = rows[i][column] * inverse % p
                for j in range(column, columns):
                    rows[i][j] = (rows[i][j] - factor * rows[rank][j]) % p
        rank += 1
        if rank == len(rows):
            break
    return rank


def svd(A) -> tuple[list[list[float]], list[float], list[list[float]]]:
    """薄い SVD（片側 Jacobi）。U (m×k)、S (k、降順)、Vt (k×n)、k = min(m, n)。U の各列は絶対値最大の成分を正にする。"""
    A = _matrix(A)
    transposed = len(A) < len(A[0])
    W = [row[:] for row in (_t(A) if transposed else A)]
    m, n = len(W), len(W[0])
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _sweep in range(60):
        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                app = math.fsum(W[i][p] * W[i][p] for i in range(m))
                aqq = math.fsum(W[i][q] * W[i][q] for i in range(m))
                apq = math.fsum(W[i][p] * W[i][q] for i in range(m))
                if abs(apq) <= _EPS * math.sqrt(app * aqq) or apq == 0.0:
                    continue
                rotated = True
                tau = (aqq - app) / (2.0 * apq)
                t = math.copysign(1.0, tau) / (abs(tau) + math.sqrt(1.0 + tau * tau))
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c
                for R in (W, V):
                    for row in R:
                        a, b = row[p], row[q]
                        row[p], row[q] = c * a - s * b, s * a + c * b
        if not rotated:
            break
    norms = [math.sqrt(math.fsum(W[i][j] * W[i][j] for i in range(m))) for j in range(n)]
    order = sorted(range(n), key=lambda j: (-norms[j], j))
    S = [norms[j] for j in order]
    U = [[W[i][j] / norms[j] if norms[j] > 0.0 else 0.0 for j in order] for i in range(m)]
    Vt = [[V[i][j] for i in range(n)] for j in order]
    for k in range(n):
        if U and max((U[i][k] for i in range(m)), key=abs) < 0.0:
            for i in range(m):
                U[i][k] = -U[i][k]
            Vt[k] = [-v for v in Vt[k]]
    if transposed:
        return _t(Vt), S, _t(U)
    return U, S, Vt


def lu(A) -> tuple[list[list[float]], list[list[float]], list[list[float]]]:
    """Partial-pivot LU: returns P, L, U with P A = L U.

    P is a permutation matrix, L is unit lower triangular, U is upper
    triangular. A zero pivot after the row swap means the matrix is singular.
    """
    A = _matrix(A)
    n = len(A)
    if len(A[0]) != n:
        raise ValueError("LU needs a square matrix")
    U = [row[:] for row in A]
    L = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    perm = list(range(n))
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(U[i][k]))
        if abs(U[pivot][k]) <= 1e-15:
            raise ValueError("matrix is singular for LU")
        if pivot != k:
            U[k], U[pivot] = U[pivot], U[k]
            perm[k], perm[pivot] = perm[pivot], perm[k]
            for j in range(k):
                L[k][j], L[pivot][j] = L[pivot][j], L[k][j]
        for i in range(k + 1, n):
            L[i][k] = U[i][k] / U[k][k]
            for j in range(k, n):
                U[i][j] -= L[i][k] * U[k][j]
            U[i][k] = 0.0
    P = [[1.0 if perm[i] == j else 0.0 for j in range(n)] for i in range(n)]
    return P, L, U


def qr(A) -> tuple[list[list[float]], list[list[float]]]:
    """Thin Householder QR for a matrix with at least as many rows as columns.

    Returns Q (m×n) with orthonormal columns and R (n×n) upper triangular,
    so A = Q R. A zero column, or a dependent column, is rejected.
    """
    A = _matrix(A)
    m, n = len(A), len(A[0])
    if m < n:
        raise ValueError("QR needs at least as many rows as columns")
    R = [row[:] for row in A]
    reflectors = []
    for k in range(n):
        column = [R[i][k] for i in range(k, m)]
        norm = math.sqrt(math.fsum(value * value for value in column))
        if norm <= 1e-15:
            raise ValueError("QR needs linearly independent columns")
        sign = 1.0 if column[0] >= 0.0 else -1.0
        column[0] += sign * norm
        scale = math.sqrt(math.fsum(value * value for value in column))
        vector = [value / scale for value in column]
        reflectors.append(vector)
        for j in range(k, n):
            dot = math.fsum(vector[i - k] * R[i][j] for i in range(k, m))
            for i in range(k, m):
                R[i][j] -= 2.0 * dot * vector[i - k]
        for i in range(k + 1, m):
            R[i][k] = 0.0
    Q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(m)]
    for k in range(n - 1, -1, -1):
        vector = reflectors[k]
        for j in range(n):
            dot = math.fsum(vector[i - k] * Q[i][j] for i in range(k, m))
            for i in range(k, m):
                Q[i][j] -= 2.0 * dot * vector[i - k]
    thin_R = [R[i][:n] for i in range(n)]
    return Q, thin_R


def cholesky(A) -> list[list[float]]:
    """Lower-triangular Cholesky factor L with A = L L^T.

    A must be square and symmetric positive definite. A non-positive pivot
    raises ValueError.
    """
    A = _matrix(A)
    n = len(A)
    if len(A[0]) != n:
        raise ValueError("Cholesky needs a square matrix")
    for i in range(n):
        for j in range(i):
            if abs(A[i][j] - A[j][i]) > 1e-12:
                raise ValueError("Cholesky needs a symmetric matrix")
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            total = math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                pivot = A[i][i] - total
                if pivot <= 1e-15:
                    raise ValueError("matrix is not positive definite")
                L[i][j] = math.sqrt(pivot)
            else:
                L[i][j] = (A[i][j] - total) / L[j][j]
    return L


def lstsq(A, b) -> list[float]:
    """最小二乗の解（最小ノルム）。numpy.linalg.lstsq(rcond=None) と同じく、ε·max(m, n)·σ_max 以下の特異値は 0 とみなす。"""
    U, S, Vt = svd(A)
    cutoff = _EPS * max(len(U), len(Vt[0])) * (S[0] if S else 0.0)
    coef = [math.fsum(U[i][k] * b[i] for i in range(len(U))) / s if s > cutoff else 0.0 for k, s in enumerate(S)]
    return [math.fsum(Vt[k][j] * coef[k] for k in range(len(S))) for j in range(len(Vt[0]))]


_REG_EPS = 1e-16


def regularized_lstsq(A, b, regularization: float = 0.0) -> list[float]:
    """min ||A x - b||^2 + gamma ||x||^2 を、[A; sqrt(gamma + 1e-16) I] の最小二乗に直して既存の lstsq で解く。"""
    A = _matrix(A)
    rhs = [float(v) for v in b]
    if len(rhs) != len(A) or not all(math.isfinite(v) for v in rhs):
        raise ValueError("右辺は行列の行数と同じ長さの有限な数にする")
    gamma = float(regularization)
    if not math.isfinite(gamma) or gamma < 0.0:
        raise ValueError("regularization は 0 以上の有限な数にする")
    cols = len(A[0])
    scale = math.sqrt(gamma + _REG_EPS)
    stacked = [row[:] for row in A]
    target = rhs[:]
    for i in range(cols):
        stacked.append([scale if j == i else 0.0 for j in range(cols)])
        target.append(0.0)
    return lstsq(stacked, target)


def _points(values, label: str) -> list[list[float]]:
    points = [[float(c) for c in point] for point in values]
    if not points or any(len(point) != 3 for point in points):
        raise ValueError(f"{label} は空でない xyz の列にする")
    if not all(math.isfinite(c) for point in points for c in point):
        raise ValueError(f"{label} の値は有限の数にする")
    return points


def linear_basis_vertices(mean, basis, coefficients) -> list[list[float]]:
    """mean + Σ c_i · basis_i。basis は成分ごとの頂点列。描画やモデルファイルは持たない。"""
    origin = _points(mean, "mean")
    modes = [_points(component, "basis") for component in basis]
    coef = [float(v) for v in coefficients]
    if len(modes) != len(coef) or not all(math.isfinite(v) for v in coef):
        raise ValueError("係数の数は基底の成分数と同じにし、値は有限にする")
    if any(len(component) != len(origin) for component in modes):
        raise ValueError("各基底成分の頂点数は mean と同じにする")
    out = []
    for v, point in enumerate(origin):
        out.append([
            point[axis] + math.fsum(coef[i] * modes[i][v][axis] for i in range(len(coef)))
            for axis in range(3)
        ])
    return out


def project_on_linear_vertex_basis(vertices, mean, basis, *, indices=None, regularization: float = 0.0,
                                   num_components: int | None = None) -> dict:
    """頂点を線形基底へ射影する。選んだ頂点だけで ||mean + B c - vertices|| を正則化最小二乗する。"""
    target = _points(vertices, "vertices")
    origin = _points(mean, "mean")
    modes = [_points(component, "basis") for component in basis]
    if len(target) != len(origin) or any(len(component) != len(origin) for component in modes) or not modes:
        raise ValueError("vertices・mean・各基底成分は同じ頂点数にする")
    used = len(modes) if num_components is None else int(num_components)
    if used < 1 or used > len(modes):
        raise ValueError("num_components は基底の先頭から取る成分数にする")
    if indices is None:
        chosen = list(range(len(origin)))
    else:
        chosen = [int(i) for i in indices]
        if not chosen or any(i < 0 or i >= len(origin) for i in chosen):
            raise ValueError("indices は範囲内の頂点を 1 つ以上指す")
    rows = []
    rhs = []
    for vertex in chosen:
        for axis in range(3):
            rows.append([modes[c][vertex][axis] for c in range(used)])
            rhs.append(target[vertex][axis] - origin[vertex][axis])
    coefficients = regularized_lstsq(rows, rhs, regularization)
    reconstruction = linear_basis_vertices(origin, modes[:used], coefficients)
    return {"coefficients": coefficients, "reconstruction": reconstruction}


def _vector(values, label: str) -> list[float]:
    out = [float(v) for v in values]
    if not out or not all(math.isfinite(v) for v in out):
        raise ValueError(f"{label} は空でない有限な数の列にする")
    return out


def convert_basis_coefficients(coefficients, source_basis, target_basis, regularization: float = 0.0) -> list[float]:
    """source 基底の係数が作る変位を、target 基底へ正則化最小二乗で移す。

    source_basis と target_basis は同じ長さのベクトル列。GNM の OpenXR 変換のうち、
    学習済み TFLite を使わない線形部分だけを担う。
    """
    coef = [float(v) for v in coefficients]
    source = [_vector(vector, "source_basis") for vector in source_basis]
    target = [_vector(vector, "target_basis") for vector in target_basis]
    if len(coef) != len(source) or not source or not target:
        raise ValueError("係数の数は source 基底の本数と同じにし、target 基底は空にしない")
    width = len(source[0])
    if any(len(vector) != width for vector in source + target) or not all(math.isfinite(v) for v in coef):
        raise ValueError("基底ベクトルは同じ長さにし、係数は有限にする")
    displacement = [
        math.fsum(coef[i] * source[i][k] for i in range(len(coef)))
        for k in range(width)
    ]
    rows = [[target[c][k] for c in range(len(target))] for k in range(width)]
    return regularized_lstsq(rows, displacement, regularization)


def barycentric_landmarks(vertices, indices, weights) -> list[list[float]]:
    """各標点を、頂点番号と重心重みの加重平均で返す。定義ファイルは読まない。"""
    points = _points(vertices, "vertices")
    index_rows = [list(row) for row in indices]
    weight_rows = [list(row) for row in weights]
    if not index_rows or len(index_rows) != len(weight_rows):
        raise ValueError("indices と weights は同じ数の標点にする")
    out = []
    for ids, ws in zip(index_rows, weight_rows):
        if not ids or len(ids) != len(ws):
            raise ValueError("各標点の頂点番号と重みは同じ長さにする")
        chosen = []
        for index, weight in zip(ids, ws):
            vertex = int(index)
            mass = float(weight)
            if vertex < 0 or vertex >= len(points) or not math.isfinite(mass):
                raise ValueError("標点の頂点番号か重みが不正")
            chosen.append((vertex, mass))
        out.append([
            math.fsum(mass * points[vertex][axis] for vertex, mass in chosen)
            for axis in range(3)
        ])
    return out


def pinhole_intrinsics_from_image(width, height, fov_degrees: float = 60.0) -> dict:
    """画像の対角と対角画角から、正方形画素の焦点距離と主点を返す。"""
    size = [float(width), float(height)]
    fov = float(fov_degrees)
    if not all(math.isfinite(v) and v > 0.0 for v in size) or not math.isfinite(fov) or not 0.0 < fov < 180.0:
        raise ValueError("幅と高さは正の有限、画角は 0 度より大きく 180 度より小さくする")
    focal = math.hypot(*size) / (2.0 * math.tan(0.5 * math.radians(fov)))
    return {"focal_length": [focal, focal], "principal_point": [size[0] / 2.0, size[1] / 2.0], "skew": 0.0}


def pinhole_project(points, camera_position, world_to_camera, focal_length, principal_point, skew: float = 0.0) -> list[list[float]]:
    """世界座標の点を、カメラ中心・世界からカメラへの回転・焦点距離・主点で画素へ投影する。

    画素は (fx x/z + skew y/z + cx, fy y/z + cy)。z が 0 の点は投影しない。
    """
    world = _points(points, "points")
    center = _points([camera_position], "camera_position")[0]
    rotation = _matrix(world_to_camera)
    if len(rotation) != 3 or len(rotation[0]) != 3:
        raise ValueError("world_to_camera は 3×3 の回転にする")
    focal = [float(v) for v in focal_length]
    principal = [float(v) for v in principal_point]
    shear = float(skew)
    if len(focal) != 2 or len(principal) != 2 or not all(math.isfinite(v) for v in focal + principal + [shear]):
        raise ValueError("焦点距離と主点は有限な 2 要素、skew は有限にする")
    if focal[0] == 0.0 or focal[1] == 0.0:
        raise ValueError("焦点距離は 0 にしない")
    pixels = []
    for point in world:
        translated = [point[axis] - center[axis] for axis in range(3)]
        local = [math.fsum(rotation[row][axis] * translated[axis] for axis in range(3)) for row in range(3)]
        if local[2] == 0.0:
            raise ValueError("カメラ座標の z が 0 の点は投影できない")
        norm_x, norm_y = local[0] / local[2], local[1] / local[2]
        pixels.append([focal[0] * norm_x + shear * norm_y + principal[0], focal[1] * norm_y + principal[1]])
    return pixels


def vertex_normals(positions, triangles) -> list[list[float]]:
    """三角形の外積を頂点へ足し、長さ 1 に揃えた法線。面積は外積の長さに含まれる。"""
    points = _points(positions, "positions")
    normals = [[0.0, 0.0, 0.0] for _ in points]
    if not triangles:
        raise ValueError("triangles は空にしない")
    for tri in triangles:
        if len(tri) != 3:
            raise ValueError("三角形は頂点番号 3 つにする")
        i, j, k = (int(tri[0]), int(tri[1]), int(tri[2]))
        if min(i, j, k) < 0 or max(i, j, k) >= len(points):
            raise ValueError("三角形の頂点番号が範囲外")
        ax, ay, az = (points[j][t] - points[i][t] for t in range(3))
        bx, by, bz = (points[k][t] - points[i][t] for t in range(3))
        cross = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        for vertex in (i, j, k):
            for axis in range(3):
                normals[vertex][axis] += cross[axis]
    out = []
    for normal in normals:
        length = math.sqrt(math.fsum(c * c for c in normal))
        out.append([c / length for c in normal] if length else [0.0, 0.0, 0.0])
    return out


def _sign(x: float) -> float:
    return -1.0 if x < 0.0 else 1.0  # 0 は +1（numpy 版と同じ）


def littlebit(M, rank: int, stages: int = 2, als_iters: int = 6) -> list[dict]:
    """M ≈ Σ_段 diag(h) sign(U) diag(l) sign(V)^T diag(g)。段ごとに h・u（±1）・l・v（±1）・g を返す。"""
    R = _matrix(M)
    if rank < 1 or stages < 1 or als_iters < 0:
        raise ValueError("rank と stages は 1 以上、als_iters は 0 以上にする")
    m, n = len(R), len(R[0])
    mean = lambda xs: math.fsum(xs) / len(xs)
    parts = []
    for _ in range(stages):
        U, S, Vt = svd(R)
        r = min(rank, len(S))
        if r <= 0 or S[0] == 0.0:
            break
        Us = [[_sign(U[i][k]) for k in range(r)] for i in range(m)]
        Vs = [[_sign(Vt[k][j]) for k in range(r)] for j in range(n)]
        h = [mean([abs(U[i][k]) for k in range(r)]) for i in range(m)]
        g = [mean([abs(Vt[k][j]) for k in range(r)]) for j in range(n)]
        h = [x / (mean(h) or 1.0) for x in h]
        g = [x / (mean(g) or 1.0) for x in g]
        l = [S[k] * mean([abs(U[i][k]) for i in range(m)]) * mean([abs(Vt[k][j]) for j in range(n)])
             / ((mean(h) or 1.0) * (mean(g) or 1.0)) for k in range(r)]
        for _it in range(als_iters):
            C = [[math.fsum(Us[i][k] * l[k] * Vs[j][k] for k in range(r)) for j in range(n)] for i in range(m)]
            h = [math.fsum(R[i][j] * C[i][j] * g[j] for j in range(n))
                 / max(math.fsum((C[i][j] * g[j]) ** 2 for j in range(n)), 1e-12) for i in range(m)]
            g = [math.fsum(R[i][j] * C[i][j] * h[i] for i in range(m))
                 / max(math.fsum((C[i][j] * h[i]) ** 2 for i in range(m)), 1e-12) for j in range(n)]
            Hu = [[h[i] * Us[i][k] for k in range(r)] for i in range(m)]
            Gv = [[g[j] * Vs[j][k] for k in range(r)] for j in range(n)]
            HH, GG = _mul(_t(Hu), Hu), _mul(_t(Gv), Gv)
            A = [[HH[a][b] * GG[a][b] for b in range(r)] for a in range(r)]  # 因子の内積。m×n の外積を作らない
            RGv = _mul(R, Gv)
            b = [math.fsum(Hu[i][k] * RGv[i][k] for i in range(m)) for k in range(r)]
            l = lstsq(A, b)
        part = {"h": h, "u": Us, "l": l, "v": Vs, "g": g}
        parts.append(part)
        approx = reconstruct([part], m, n)
        R = [[R[i][j] - approx[i][j] for j in range(n)] for i in range(m)]
    return parts


def reconstruct(parts: list[dict], m: int | None = None, n: int | None = None) -> list[list[float]]:
    """littlebit の段を足し合わせた近似 Â。"""
    if not parts:
        return [[0.0] * (n or 0) for _ in range(m or 0)]
    m, n = len(parts[0]["h"]), len(parts[0]["g"])
    out = [[0.0] * n for _ in range(m)]
    for p in parts:
        r = len(p["l"])
        for i in range(m):
            for j in range(n):
                out[i][j] += p["h"][i] * p["g"][j] * math.fsum(p["u"][i][k] * p["l"][k] * p["v"][j][k] for k in range(r))
    return out


def overlap_bounds(X, rank: int, stages: int = 2) -> tuple[list[list[float]], list[list[float]]]:
    """行どうしの内積 x_a·x_b の近似 â_a·â_b と、|x_a·x_b − â_a·â_b| ≤ ||r_a||·||x_b|| + ||â_a||·||r_b|| の幅（対称）。"""
    X = _matrix(X)
    m, n = len(X), len(X[0])
    Ahat = reconstruct(littlebit(X, rank, stages), m, n)
    approx = _mul(Ahat, _t(Ahat))
    norm = lambda row: math.sqrt(math.fsum(v * v for v in row))
    residual = [norm([X[i][j] - Ahat[i][j] for j in range(n)]) for i in range(m)]
    row_norm, approx_norm = [norm(r) for r in X], [norm(r) for r in Ahat]
    err = [[residual[a] * row_norm[b] + approx_norm[a] * residual[b] for b in range(m)] for a in range(m)]
    return approx, [[max(err[a][b], err[b][a]) for b in range(m)] for a in range(m)]


def mcc_upper(tp_lo: float, tp_hi: float, fp_lo: float, fp_hi: float, n_pos: int, n_neg: int) -> float:
    """tp ∈ [tp_lo, tp_hi]、fp ∈ [fp_lo, fp_hi] のときの MCC の上限。

    分子 tp·N − fp·P は tp の上端と fp の下端で最大。分母の s(n−s) は凹なので s = tp+fp の区間の両端で最小。
    分子の最大が 0 以下なら上限は 0、分母が 0 になりうるなら上限は ∞（捨てない側に倒す）。
    """
    n = n_pos + n_neg
    num = tp_hi * n_neg - fp_lo * n_pos
    if num <= 0:
        return 0.0
    s_lo, s_hi = min(max(tp_lo + fp_lo, 0), n), min(max(tp_hi + fp_hi, 0), n)
    q = min(s_lo * (n - s_lo), s_hi * (n - s_hi))
    return num / math.sqrt(n_pos * n_neg * q) if q > 0 and n_pos * n_neg > 0 else math.inf


def to_bits(values) -> int:
    """0/1（真偽）の列を整数のビット列にする。i 番目の値が i ビット目。"""
    return sum(1 << i for i, v in enumerate(values) if v)


def or_counts(a: int, b: int, target: int, n: int) -> tuple[int, int]:
    """条件 a または b が成り立つ単位のうち、target が真の数（tp）と偽の数（fp）。n は単位の数。"""
    hit = a | b
    return (hit & target).bit_count(), (hit & ~target & ((1 << n) - 1)).bit_count()


def main(argv=None):
    import argparse
    import json
    import sys
    from pathlib import Path
    argv = list(sys.argv[1:] if argv is None else argv)
    # Retain the initial draft's positional interface.
    if argv and argv[0] not in ("metrics", "bayes", "expected", "pythagorean", "littlebit",
                                "conditions", "set-cover", "-h", "--help"):
        argv.insert(0, "metrics")
    parser = argparse.ArgumentParser(description="Calculate classification metrics, expectations, LittleBit factors, conditions, and set cover.")
    sub = parser.add_subparsers(dest="command", required=True)
    metrics = sub.add_parser("metrics", help="classification metrics from confusion counts")
    metrics.add_argument("counts", nargs="*", type=int, metavar="COUNT", help="🔢 TP FP FN TN, or use the four named counts")
    for name, about in (("tp", "true positives"), ("fp", "false positives"), ("fn", "false negatives"), ("tn", "true negatives")):
        metrics.add_argument("--" + name, type=int, help=f"🔢 {about}")
    bayes = sub.add_parser("bayes", help="posterior probability given a positive result")
    for name, about in (("prior", "P(condition)"), ("sensitivity", "P(positive | condition)"), ("specificity", "P(negative | no condition)")):
        bayes.add_argument("--" + name, type=float, required=True, help=f"🎲 {about}, 0 to 1")
    expected = sub.add_parser("expected", help="expected value from value/probability pairs")
    expected.add_argument("pairs", type=float, nargs="+", metavar="NUMBER", help="🎲 value probability value probability …; probabilities sum to 1")
    pyth = sub.add_parser("pythagorean", help="Pythagorean expectation")
    pyth.add_argument("--for", dest="scored", type=float, required=True, help="📐 nonnegative amount for")
    pyth.add_argument("--against", type=float, required=True, help="📐 nonnegative amount against")
    pyth.add_argument("--exponent", type=float, default=2.0, help="📐 positive exponent (default: %(default)s)")
    lb = sub.add_parser("littlebit", help="🧱 LittleBit factors of a JSON matrix (list of rows)")
    lb.add_argument("matrix", nargs="?", type=Path, help="JSON file; standard input when omitted")
    lb.add_argument("--rank", type=int, default=2, help="📐 rank of each ±1 factor pair, 1 or more (default: %(default)s)")
    lb.add_argument("--stages", type=int, default=2, help="🧱 residual stages, 1 or more (default: %(default)s)")
    sub.add_parser("conditions", help="evaluate named conditions from one JSON stdin request")
    sub.add_parser("set-cover", help="select candidate sets covering a declared universe from JSON stdin")
    args = parser.parse_args(argv)
    if args.command in ("conditions", "set-cover"):
        # These package-backed operations reuse the canonical implementation,
        # not a copy in the standalone numerical entry.
        try:
            from pythlib.conditions import compare_conditions, set_cover_min
        except ModuleNotFoundError as exc:
            if exc.name not in ("pythlib", "pythlib.conditions"):
                raise
            parser.error("conditions/set-cover require the PythDRagoras package or source checkout")
        def unique(pairs):
            row = {}
            for key, value in pairs:
                if key in row:
                    raise ValueError("duplicate JSON key")
                row[key] = value
            return row
        def reject_constant(value):
            raise ValueError("nonfinite JSON number")
        try:
            raw = sys.stdin.buffer.read((1 << 20) + 1)
            if len(raw) > 1 << 20:
                raise ValueError("request exceeds 1 MiB")
            request = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                                 parse_constant=reject_constant)
            fields = {"facts", "conditions"} if args.command == "conditions" else {"universe", "candidate_sets"}
            if not isinstance(request, dict) or set(request) != fields:
                raise ValueError("expected exactly " + ", ".join(sorted(fields)))
            if args.command == "conditions":
                result = compare_conditions(request["facts"], request["conditions"])
            else:
                # Keep the existing exact/greedy cutoff. No arbitrary
                # exponential-search limit from input or claim of a test pass.
                result = set_cover_min(request["universe"], request["candidate_sets"])
        except (ValueError, TypeError, RecursionError) as exc:
            parser.error(str(exc))
    elif args.command == "metrics":
        flags = [args.tp, args.fp, args.fn, args.tn]
        if args.counts and any(x is not None for x in flags):
            parser.error("use four positional counts or all four named counts")
        counts = args.counts if args.counts else flags
        if len(counts) != 4 or any(x is None for x in counts):
            parser.error("provide TP FP FN TN counts")
        try:
            result = classification_metrics(*counts)
        except DataError as exc:
            parser.error(str(exc))
    elif args.command == "bayes":
        prior, sensitivity, specificity = args.prior, args.sensitivity, args.specificity
        if any(not math.isfinite(x) or not 0 <= x <= 1 for x in (prior, sensitivity, specificity)):
            parser.error("probabilities must be finite and between 0 and 1")
        # Test mathematical zero before multiplication: valid tiny probabilities
        # can otherwise underflow and be mistaken for an impossible result.
        true_possible = prior > 0 and sensitivity > 0
        false_possible = prior < 1 and specificity < 1
        if true_possible and false_possible:
            log_true = math.log(prior) + math.log(sensitivity)
            log_false = math.log1p(-prior) + math.log1p(-specificity)
            scale = max(log_true, log_false)
            true_weight = math.exp(log_true - scale)
            false_weight = math.exp(log_false - scale)
            posterior = true_weight / (true_weight + false_weight)
        else:
            posterior = float(true_possible) if true_possible or false_possible else None
        result = {"posterior": posterior,
                  "none_reason": "positive_result_has_zero_probability" if posterior is None else None}
    elif args.command == "expected":
        pairs = args.pairs
        if len(pairs) % 2 or any(not math.isfinite(x) for x in pairs):
            parser.error("provide finite value/probability pairs")
        values, probabilities = pairs[::2], pairs[1::2]
        if any(not 0 <= p <= 1 for p in probabilities) or not math.isclose(sum(probabilities), 1.0, rel_tol=1e-9, abs_tol=1e-9):
            parser.error("probabilities must be between 0 and 1 and sum to 1")
        result = {"expected_value": math.fsum(v * p for v, p in zip(values, probabilities))}
    elif args.command == "littlebit":
        try:
            text = args.matrix.read_text(encoding="utf-8") if args.matrix else sys.stdin.read()
            M = _matrix(json.loads(text))
            parts = littlebit(M, args.rank, args.stages)
        except (OSError, ValueError, TypeError) as exc:
            parser.error(f"littlebit: {exc}")
        approx = reconstruct(parts, len(M), len(M[0]))
        total = math.sqrt(math.fsum(v * v for row in M for v in row))
        diff = math.sqrt(math.fsum((x - y) ** 2 for row, arow in zip(M, approx) for x, y in zip(row, arow)))
        result = {"shape": [len(M), len(M[0])], "rank": args.rank, "stages": len(parts),
                  "relative_error": diff / total if total else 0.0,
                  "parts": [{**p, "u": [[int(x) for x in row] for row in p["u"]],
                             "v": [[int(x) for x in row] for row in p["v"]]} for p in parts]}
    else:
        a, b, exponent = args.scored, args.against, args.exponent
        if any(not math.isfinite(x) for x in (a, b, exponent)) or min(a, b) < 0 or exponent <= 0:
            parser.error("scores must be nonnegative finite numbers and exponent must be positive")
        if a == b == 0:
            result = {"expectation": None, "none_reason": "both_scores_zero"}
        else:
            scale = max(a, b)
            x, y = (a / scale) ** exponent, (b / scale) ** exponent
            result = {"expectation": x / (x + y), "none_reason": None, "exponent": exponent}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
