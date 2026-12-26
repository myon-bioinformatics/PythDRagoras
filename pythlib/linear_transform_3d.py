"""General-purpose 3x3 linear transformation utilities (stdlib-only).

Provides the ten 3x3 matrix families shown in the "Linear Algebra in action"
demonstration (yaw, roll, pitch, depth shear, volume-fixed isochoric stretch,
uniform scale, X and Y reflection morphs, onto-a-plane and onto-a-line
projection morphs), together with 3x3 matrix arithmetic, determinant, trace,
transpose, Frobenius norm, inverse, numerical rank, orientation and group
classification, continuous linear interpolation, composition and parameter
path sampling.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Iterable, Literal, Sequence

__all__ = [
    "VIDEO_TRANSFORMS",
    "Matrix3x3",
    "Orientation3D",
    "TransformAnalysis3D",
    "TransformGroup3D",
    "TransformSample3D",
    "Vector3D",
    "VideoTransform",
    "analyze_transform3",
    "apply_transform3",
    "apply_transform3_batch",
    "classify_orientation3",
    "classify_transform3",
    "compose_transforms3",
    "depth_shear_matrix",
    "det3",
    "frobenius_norm3",
    "identity_matrix",
    "inverse3",
    "is_orthogonal3",
    "is_volume_preserving3",
    "isochoric_stretch_matrix",
    "lerp_matrix3",
    "line_projection_morph_matrix",
    "matmul3",
    "pitch_matrix",
    "plane_projection_morph_matrix",
    "rank3",
    "roll_matrix",
    "sample_transform_path",
    "trace3",
    "transpose3",
    "uniform_scale_matrix",
    "x_reflection_morph_matrix",
    "y_reflection_morph_matrix",
    "yaw_matrix",
]

Vector3D = tuple[float, float, float]
Matrix3x3 = tuple[Vector3D, Vector3D, Vector3D]
Orientation3D = Literal["preserving", "reversing", "collapsed"]
TransformGroup3D = Literal["SO(3)", "O(3)", "SL(3)", "GL(3)", "singular"]
MatrixBuilder = Callable[[float], Matrix3x3]


@dataclass(frozen=True, slots=True)
class VideoTransform:
    """One named 3x3 transformation family from the demonstration."""

    name: str
    parameter: str
    builder: MatrixBuilder
    description: str


@dataclass(frozen=True, slots=True)
class TransformAnalysis3D:
    """Summary of a 3x3 linear transformation."""

    matrix: Matrix3x3
    determinant: float
    abs_determinant: float
    trace: float
    frobenius_norm: float
    rank: int
    orientation: Orientation3D
    is_orthogonal: bool
    is_volume_preserving: bool
    group: TransformGroup3D


@dataclass(frozen=True, slots=True)
class TransformSample3D:
    """One parameter value with its transformation matrix and analysis."""

    param: float
    matrix: Matrix3x3
    analysis: TransformAnalysis3D


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------


def _validate_scalar(
    value: object,
    name: str,
    *,
    positive: bool = False,
    nonnegative: bool = False,
) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        result = float(value)  # type: ignore[arg-type]
    except OverflowError as exc:
        raise ValueError(f"{name} is out of floating-point range") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite real number")
    if positive and result <= 0.0:
        raise ValueError(f"{name} must be positive")
    if nonnegative and result < 0.0:
        raise ValueError(f"{name} must be nonnegative")
    return result


def _validate_vector3(vector: object, name: str = "vector") -> Vector3D:
    if not isinstance(vector, (tuple, list)) or len(vector) != 3:
        raise ValueError(f"{name} must be a 3-element tuple or list")
    return (
        _validate_scalar(vector[0], f"{name}[0]"),
        _validate_scalar(vector[1], f"{name}[1]"),
        _validate_scalar(vector[2], f"{name}[2]"),
    )


def _validate_matrix3(matrix: object, name: str = "matrix") -> Matrix3x3:
    if not isinstance(matrix, (tuple, list)) or len(matrix) != 3:
        raise ValueError(f"{name} must be a 3x3 nested tuple or list")
    return (
        _validate_vector3(matrix[0], f"{name}[0]"),
        _validate_vector3(matrix[1], f"{name}[1]"),
        _validate_vector3(matrix[2], f"{name}[2]"),
    )


def _fsum(values: Iterable[float], name: str) -> float:
    try:
        total = math.fsum(values)
    except OverflowError as exc:
        raise ValueError(f"{name} is not finite (overflow)") from exc
    return _finite(total, name)


def _finite(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} is not finite (overflow)")
    return value


def _finite_matrix(rows: Sequence[Sequence[float]], name: str) -> Matrix3x3:
    return (
        (_finite(rows[0][0], name), _finite(rows[0][1], name), _finite(rows[0][2], name)),
        (_finite(rows[1][0], name), _finite(rows[1][1], name), _finite(rows[1][2], name)),
        (_finite(rows[2][0], name), _finite(rows[2][1], name), _finite(rows[2][2], name)),
    )


def _diag3(a: float, b: float, c: float) -> Matrix3x3:
    return ((a, 0.0, 0.0), (0.0, b, 0.0), (0.0, 0.0, c))


# ---------------------------------------------------------------------------
# Constructors
# ---------------------------------------------------------------------------


def identity_matrix() -> Matrix3x3:
    """Return the 3x3 identity matrix."""
    return _diag3(1.0, 1.0, 1.0)


def yaw_matrix(theta: float) -> Matrix3x3:
    """Return the yaw rotation about the y-axis, R_y(theta).

    Rows: (cos t, 0, sin t), (0, 1, 0), (-sin t, 0, cos t).
    """
    t = _validate_scalar(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def roll_matrix(theta: float) -> Matrix3x3:
    """Return the roll rotation about the x-axis, R_x(theta).

    Rows: (1, 0, 0), (0, cos t, -sin t), (0, sin t, cos t).
    """
    t = _validate_scalar(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def pitch_matrix(theta: float) -> Matrix3x3:
    """Return the pitch rotation about the z-axis, R_z(theta).

    Rows: (cos t, -sin t, 0), (sin t, cos t, 0), (0, 0, 1).
    """
    t = _validate_scalar(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def depth_shear_matrix(k: float) -> Matrix3x3:
    """Return the depth shear [[1, 0, k], [0, 1, 0], [0, 0, 1]]."""
    kv = _validate_scalar(k, "k")
    return ((1.0, 0.0, kv), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def isochoric_stretch_matrix(s: float) -> Matrix3x3:
    """Return the volume-fixed stretch diag(s, 1 / s^2, s) for s > 0."""
    sv = _validate_scalar(s, "s", positive=True)
    try:
        inv_sq = 1.0 / (sv * sv)
    except (OverflowError, ZeroDivisionError) as exc:
        raise ValueError("1 / (s * s) is out of floating-point range") from exc
    if not math.isfinite(inv_sq) or inv_sq == 0.0:
        raise ValueError("1 / (s * s) is out of floating-point range")
    return _diag3(sv, inv_sq, sv)


def uniform_scale_matrix(s: float) -> Matrix3x3:
    """Return the uniform scale diag(s, s, s)."""
    sv = _validate_scalar(s, "s")
    return _diag3(sv, sv, sv)


def x_reflection_morph_matrix(t: float) -> Matrix3x3:
    """Return diag(t, 1, 1): t = -1 is the X reflection, t = 0 collapses onto the yz-plane."""
    tv = _validate_scalar(t, "t")
    return _diag3(tv, 1.0, 1.0)


def y_reflection_morph_matrix(t: float) -> Matrix3x3:
    """Return diag(1, t, 1): t = -1 is the Y reflection, t = 0 collapses onto the xz-plane."""
    tv = _validate_scalar(t, "t")
    return _diag3(1.0, tv, 1.0)


def plane_projection_morph_matrix(t: float) -> Matrix3x3:
    """Return diag(1, 1, t): t = 0 projects onto the xy-plane."""
    tv = _validate_scalar(t, "t")
    return _diag3(1.0, 1.0, tv)


def line_projection_morph_matrix(t: float) -> Matrix3x3:
    """Return diag(1, t, t): t = 0 projects onto the x-axis line."""
    tv = _validate_scalar(t, "t")
    return _diag3(1.0, tv, tv)


VIDEO_TRANSFORMS: tuple[VideoTransform, ...] = (
    VideoTransform("yaw", "theta", yaw_matrix, "Rotation about the y-axis, R_y(theta)"),
    VideoTransform("roll", "theta", roll_matrix, "Rotation about the x-axis, R_x(theta)"),
    VideoTransform("pitch", "theta", pitch_matrix, "Rotation about the z-axis, R_z(theta)"),
    VideoTransform("depth_shear", "k", depth_shear_matrix, "Shear of x along the depth z"),
    VideoTransform(
        "isochoric_stretch",
        "s",
        isochoric_stretch_matrix,
        "Volume-fixed stretch diag(s, 1 / s^2, s) with s > 0",
    ),
    VideoTransform("uniform_scale", "s", uniform_scale_matrix, "Uniform scale diag(s, s, s)"),
    VideoTransform(
        "x_reflection_morph",
        "t",
        x_reflection_morph_matrix,
        "Morph diag(t, 1, 1) from identity through the yz-plane to the X reflection",
    ),
    VideoTransform(
        "y_reflection_morph",
        "t",
        y_reflection_morph_matrix,
        "Morph diag(1, t, 1) from identity through the xz-plane to the Y reflection",
    ),
    VideoTransform(
        "plane_projection_morph",
        "t",
        plane_projection_morph_matrix,
        "Morph diag(1, 1, t) collapsing onto the xy-plane at t = 0",
    ),
    VideoTransform(
        "line_projection_morph",
        "t",
        line_projection_morph_matrix,
        "Morph diag(1, t, t) collapsing onto the x-axis line at t = 0",
    ),
)


# ---------------------------------------------------------------------------
# Arithmetic
# ---------------------------------------------------------------------------


def matmul3(a: Matrix3x3, b: Matrix3x3) -> Matrix3x3:
    """Return the matrix product of two 3x3 matrices, a multiplied by b on the right."""
    ma = _validate_matrix3(a, "a")
    mb = _validate_matrix3(b, "b")
    rows = [
        [_fsum((ma[i][k] * mb[k][j] for k in range(3)), "matrix product") for j in range(3)]
        for i in range(3)
    ]
    return _finite_matrix(rows, "matrix product")


def apply_transform3(matrix: Matrix3x3, vector: Vector3D) -> Vector3D:
    """Return the image of a 3D vector under a 3x3 matrix."""
    m = _validate_matrix3(matrix)
    v = _validate_vector3(vector)
    out = tuple(_fsum((m[i][k] * v[k] for k in range(3)), "transformed vector") for i in range(3))
    for value in out:
        _finite(value, "transformed vector")
    return (out[0], out[1], out[2])


def apply_transform3_batch(
    matrix: Matrix3x3,
    vectors: Iterable[Vector3D],
) -> tuple[Vector3D, ...]:
    """Return the images of a sequence of 3D vectors under a 3x3 matrix."""
    m = _validate_matrix3(matrix)
    if isinstance(vectors, (str, bytes)) or not isinstance(vectors, (tuple, list)):
        raise ValueError("vectors must be a tuple or list of 3D vectors")
    return tuple(
        apply_transform3(m, _validate_vector3(vec, f"vectors[{i}]"))
        for i, vec in enumerate(vectors)
    )


def det3(matrix: Matrix3x3) -> float:
    """Return the determinant of a 3x3 matrix."""
    m = _validate_matrix3(matrix)
    (a, b, c), (d, e, f), (g, h, i) = m
    return _fsum(
        (
            a * (e * i - f * h),
            -b * (d * i - f * g),
            c * (d * h - e * g),
        ),
        "determinant",
    )


def trace3(matrix: Matrix3x3) -> float:
    """Return the trace of a 3x3 matrix."""
    m = _validate_matrix3(matrix)
    return _fsum((m[0][0], m[1][1], m[2][2]), "trace")


def transpose3(matrix: Matrix3x3) -> Matrix3x3:
    """Return the transpose of a 3x3 matrix."""
    m = _validate_matrix3(matrix)
    return (
        (m[0][0], m[1][0], m[2][0]),
        (m[0][1], m[1][1], m[2][1]),
        (m[0][2], m[1][2], m[2][2]),
    )


def frobenius_norm3(matrix: Matrix3x3) -> float:
    """Return the Frobenius norm of a 3x3 matrix (overflow-safe scaling)."""
    m = _validate_matrix3(matrix)
    entries = [m[i][j] for i in range(3) for j in range(3)]
    scale = max(abs(x) for x in entries)
    if scale == 0.0:
        return 0.0
    return _finite(scale * math.sqrt(_fsum(((x / scale) ** 2 for x in entries), "Frobenius norm")), "Frobenius norm")


def inverse3(matrix: Matrix3x3, *, tol: float = 1e-12) -> Matrix3x3:
    """Return the inverse of a 3x3 matrix via the adjugate over the determinant.

    Raises ValueError when abs(det) <= tol (the matrix is singular or nearly so).
    """
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    det = det3(m)
    if abs(det) <= tolerance:
        raise ValueError(f"matrix is singular or nearly singular: abs(det) = {abs(det)!r} <= tol")
    (a, b, c), (d, e, f), (g, h, i) = m
    cof = (
        (e * i - f * h, -(d * i - f * g), d * h - e * g),
        (-(b * i - c * h), a * i - c * g, -(a * h - b * g)),
        (b * f - c * e, -(a * f - c * d), a * e - b * d),
    )
    rows = [[cof[j][r] / det for j in range(3)] for r in range(3)]
    return _finite_matrix(rows, "inverse")


def rank3(matrix: Matrix3x3, *, tol: float = 1e-12) -> int:
    """Return the numerical rank (0, 1, 2 or 3) by Gaussian elimination with complete pivoting.

    A pivot is treated as zero when its absolute value is <= tol times the
    largest absolute entry of the original matrix, so the result is scale
    invariant. The zero matrix has rank 0.
    """
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    scale = max(abs(m[i][j]) for i in range(3) for j in range(3))
    if scale == 0.0:
        return 0
    threshold = tolerance * scale
    a = [[m[i][j] / scale for j in range(3)] for i in range(3)]
    rel = threshold / scale
    rank = 0
    for k in range(3):
        best = (k, k)
        best_val = abs(a[k][k])
        for r in range(k, 3):
            for c in range(k, 3):
                if abs(a[r][c]) > best_val:
                    best_val = abs(a[r][c])
                    best = (r, c)
        if best_val <= rel:
            break
        pr, pc = best
        a[k], a[pr] = a[pr], a[k]
        for row in a:
            row[k], row[pc] = row[pc], row[k]
        pivot = a[k][k]
        for r in range(k + 1, 3):
            factor = a[r][k] / pivot
            for c in range(k, 3):
                a[r][c] -= factor * a[k][c]
        rank += 1
    return rank


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------


def classify_orientation3(det: float, *, tol: float = 1e-12) -> Orientation3D:
    """Classify a determinant as "preserving", "reversing" or "collapsed"."""
    d = _validate_scalar(det, "det")
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    if abs(d) <= tolerance:
        return "collapsed"
    return "preserving" if d > 0.0 else "reversing"


def is_orthogonal3(matrix: Matrix3x3, *, tol: float = 1e-9) -> bool:
    """Return True when the transpose times the matrix equals the identity entrywise within tol."""
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    mt = transpose3(m)
    try:
        gram = [
            [_fsum((mt[i][k] * m[k][j] for k in range(3)), "Gram matrix") for j in range(3)]
            for i in range(3)
        ]
    except ValueError:
        return False
    for i in range(3):
        for j in range(3):
            target = 1.0 if i == j else 0.0
            if not math.isfinite(gram[i][j]) or abs(gram[i][j] - target) > tolerance:
                return False
    return True


def is_volume_preserving3(matrix: Matrix3x3, *, tol: float = 1e-9) -> bool:
    """Return True when abs(abs(det) - 1) <= tol.

    The check uses the absolute determinant, so both orientation-preserving
    maps (det = +1, e.g. SL(3)) and orientation-reversing maps (det = -1,
    e.g. reflections in O(3)) count as volume preserving.
    """
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    try:
        det = det3(m)
    except ValueError:
        return False
    return abs(abs(det) - 1.0) <= tolerance


def classify_transform3(matrix: Matrix3x3, *, tol: float = 1e-9) -> TransformGroup3D:
    """Classify a 3x3 matrix as "SO(3)", "O(3)", "SL(3)", "GL(3)" or "singular".

    - abs(det) <= tol: "singular"
    - orthogonal: "SO(3)" if det > 0 else "O(3)" (orientation-reversing orthogonal maps)
    - abs(det - 1) <= tol: "SL(3)"
    - otherwise: "GL(3)"
    """
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    det = det3(m)
    if abs(det) <= tolerance:
        return "singular"
    if is_orthogonal3(m, tol=tolerance):
        return "SO(3)" if det > 0.0 else "O(3)"
    if abs(det - 1.0) <= tolerance:
        return "SL(3)"
    return "GL(3)"


def analyze_transform3(matrix: Matrix3x3, *, tol: float = 1e-9) -> TransformAnalysis3D:
    """Summarize determinant, trace, norm, rank, orientation and group of a 3x3 matrix.

    The same tol is used for rank, orientation, orthogonality, volume and group checks.
    """
    m = _validate_matrix3(matrix)
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    det = det3(m)
    return TransformAnalysis3D(
        matrix=m,
        determinant=det,
        abs_determinant=abs(det),
        trace=trace3(m),
        frobenius_norm=frobenius_norm3(m),
        rank=rank3(m, tol=tolerance),
        orientation=classify_orientation3(det, tol=tolerance),
        is_orthogonal=is_orthogonal3(m, tol=tolerance),
        is_volume_preserving=is_volume_preserving3(m, tol=tolerance),
        group=classify_transform3(m, tol=tolerance),
    )


# ---------------------------------------------------------------------------
# Interpolation, composition and sampling
# ---------------------------------------------------------------------------


def lerp_matrix3(a: Matrix3x3, b: Matrix3x3, t: float) -> Matrix3x3:
    """Return the entrywise linear interpolation (1 - t) * a + t * b (t outside [0, 1] extrapolates)."""
    ma = _validate_matrix3(a, "a")
    mb = _validate_matrix3(b, "b")
    tv = _validate_scalar(t, "t")
    rows = [
        [_fsum(((1.0 - tv) * ma[i][j], tv * mb[i][j]), "interpolated matrix") for j in range(3)]
        for i in range(3)
    ]
    return _finite_matrix(rows, "interpolated matrix")


def compose_transforms3(*matrices: Matrix3x3) -> Matrix3x3:
    """Compose 3x3 matrices in written order: first matrix times second matrix times ...

    With no arguments the identity matrix is returned.
    """
    result = identity_matrix()
    for index, matrix in enumerate(matrices):
        result = matmul3(result, _validate_matrix3(matrix, f"matrices[{index}]"))
    return result


def sample_transform_path(
    builder: MatrixBuilder,
    params: Sequence[float],
    *,
    tol: float = 1e-9,
) -> tuple[TransformSample3D, ...]:
    """Evaluate a matrix builder at each parameter and analyze every sample."""
    if not callable(builder):
        raise ValueError("builder must be callable")
    tolerance = _validate_scalar(tol, "tol", nonnegative=True)
    if isinstance(params, (str, bytes)) or not isinstance(params, (tuple, list)):
        raise ValueError("params must be a non-empty tuple or list of finite real numbers")
    if len(params) == 0:
        raise ValueError("params must be a non-empty tuple or list of finite real numbers")
    samples = []
    for index, param in enumerate(params):
        p = _validate_scalar(param, f"params[{index}]")
        matrix = _validate_matrix3(builder(p), f"builder(params[{index}])")
        samples.append(
            TransformSample3D(param=p, matrix=matrix, analysis=analyze_transform3(matrix, tol=tolerance))
        )
    return tuple(samples)
