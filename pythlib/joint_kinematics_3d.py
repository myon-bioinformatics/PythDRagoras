"""General-purpose 3D joint kinematics, anatomical slicing, and DRR ray geometry.

Pure standard library, deterministic, and independent of any external solver or
domain application (inspired by the mathematical structure of shoulder motion
visualizations described by nabe_ai_dev_pt).

Four capabilities are provided:

1. 3D Euler angles and rotation matrices: intrinsic "YXY" (ISB shoulder
   standard Y-X'-Y''), "YXZ", and "XYZ" conversions, decomposition with
   gimbal-lock fallbacks, and smooth periodic cyclic angle interpolation with
   analytical angular velocities.
2. Multi-link 3D forward kinematics: arbitrary serial link chains, branching
   skeletons with explicit parent-frame offsets, and a three-link shoulder
   convenience model. Explicit reference bases re-express the same rotation
   without inferring missing joint-axis twist.
3. Anatomical three-plane slicing: exact closed-form intersection of an
   oriented 3D ellipsoid or a finite right circular cylinder with axial,
   coronal, sagittal, or arbitrary planes (including clipped cylinder caps).
4. Digitally reconstructed radiograph (DRR) ray geometry: exact ray-ellipsoid
   chord lengths and Beer-Lambert optical-depth line integrals for True AP,
   True Lateral, Scapular Y, or custom projection directions.

All vectors are 3-tuples of finite floats; all rotation matrices are 3x3
row-major tuples of finite floats with orthonormal columns and determinant +1.
Invalid or non-representable inputs (booleans, non-finite numbers, overflowing
integers, non-positive lengths or radii, improper matrices, non-sequence
containers, unknown identifiers, or overflowing derived outputs) raise
ValueError.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

Vec3 = tuple[float, float, float]
Mat3 = tuple[Vec3, Vec3, Vec3]
EulerOrder = Literal["YXY", "YXZ", "XYZ"]
Waveform = Literal["cosine", "sine"]
AnatomicalPlane = Literal["axial", "coronal", "sagittal"]
DRRView = Literal["true_ap", "true_lateral", "scapular_y"]
CylinderSliceShape = Literal[
    "none",
    "point",
    "line",
    "circle",
    "ellipse",
    "clipped_ellipse",
    "rectangle",
]

__all__ = [
    "ANATOMICAL_PLANE_NORMALS",
    "DRR_VIEW_DIRECTIONS",
    "EULER_ORDERS",
    "AttenuatingEllipsoid",
    "CylinderSlice",
    "DRRProjection",
    "EllipsoidSlice",
    "KinematicsLink",
    "JointPose",
    "LinkPose",
    "PeriodicAngleState",
    "RayEllipsoidHit",
    "ShoulderChainState",
    "drr_projection_line_integral",
    "euler_to_rotation_matrix",
    "forward_kinematics_chain",
    "forward_kinematics_skeleton",
    "interpolate_periodic_angles",
    "ray_ellipsoid_chord_length",
    "resolve_drr_view",
    "resolve_plane_normal",
    "rotation_matrix_to_euler",
    "reexpress_rotation",
    "shoulder_chain_kinematics",
    "slice_cylinder_plane",
    "slice_ellipsoid_plane",
]

EULER_ORDERS: tuple[EulerOrder, ...] = ("YXY", "YXZ", "XYZ")

_IDENTITY_MAT3: Mat3 = (
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
)

# Right-handed anatomical frame: +X lateral, +Y anterior, +Z superior.
ANATOMICAL_PLANE_NORMALS: dict[AnatomicalPlane, Vec3] = {
    "axial": (0.0, 0.0, 1.0),
    "coronal": (0.0, 1.0, 0.0),
    "sagittal": (1.0, 0.0, 0.0),
}

# Grashey True AP tilted 35 deg laterally; Scapular Y is orthogonal to True AP.
_GRASHEY_RAD = math.radians(35.0)
DRR_VIEW_DIRECTIONS: dict[DRRView, Vec3] = {
    "true_ap": (math.sin(_GRASHEY_RAD), -math.cos(_GRASHEY_RAD), 0.0),
    "true_lateral": (1.0, 0.0, 0.0),
    "scapular_y": (math.cos(_GRASHEY_RAD), math.sin(_GRASHEY_RAD), 0.0),
}


@dataclass(frozen=True, slots=True)
class PeriodicAngleState:
    """Interpolated Euler angles and analytical angular velocities at time t."""

    t: float
    period: float
    phase: float
    waveform: Waveform
    angles: Vec3
    angular_velocity: Vec3


@dataclass(frozen=True, slots=True)
class KinematicsLink:
    """Definition of one rigid link in a 3D serial kinematic chain."""

    name: str
    length: float
    local_axis: Vec3
    angles: Vec3
    order: EulerOrder = "YXY"


@dataclass(frozen=True, slots=True)
class LinkPose:
    """World-frame pose of a single evaluated kinematic link."""

    name: str
    start_position: Vec3
    end_position: Vec3
    direction: Vec3
    rotation: Mat3
    length: float


@dataclass(frozen=True, slots=True)
class JointPose:
    """World-frame joint origin and orientation, indexed by skeleton declaration."""

    position: Vec3
    rotation: Mat3


@dataclass(frozen=True, slots=True)
class ShoulderChainState:
    """World-frame joint positions and bone unit directions for a 3-link shoulder."""

    sternoclavicular: Vec3
    acromioclavicular: Vec3
    glenohumeral: Vec3
    elbow: Vec3
    clavicle_direction: Vec3
    scapula_direction: Vec3
    humerus_direction: Vec3
    links: tuple[LinkPose, ...]


@dataclass(frozen=True, slots=True)
class EllipsoidSlice:
    """Closed-form intersection of an oriented 3D ellipsoid and a plane."""

    intersects: bool
    is_tangent: bool
    ellipse_center_3d: Vec3 | None
    semi_axes: tuple[float, float]
    major_axis_3d: Vec3 | None
    minor_axis_3d: Vec3 | None
    area: float
    plane_normal: Vec3
    offset: float


@dataclass(frozen=True, slots=True)
class CylinderSlice:
    """Closed-form intersection of a finite right circular cylinder and a plane."""

    intersects: bool
    shape: CylinderSliceShape
    center_3d: Vec3 | None
    semi_axes: tuple[float, float]
    width: float
    length: float
    area: float
    plane_normal: Vec3
    offset: float


@dataclass(frozen=True, slots=True)
class RayEllipsoidHit:
    """Exact intersection of a ray line with an oriented 3D ellipsoid."""

    hit: bool
    is_tangent: bool
    t_enter: float | None
    t_exit: float | None
    chord_length: float


@dataclass(frozen=True, slots=True)
class AttenuatingEllipsoid:
    """Ellipsoid geometry paired with a non-negative linear attenuation mu."""

    center: Vec3
    radii: Vec3
    rotation: Mat3
    attenuation: float


@dataclass(frozen=True, slots=True)
class DRRProjection:
    """Beer-Lambert line integral along one DRR projection ray."""

    view_direction: Vec3
    optical_depth: float
    transmission: float
    hits: tuple[RayEllipsoidHit, ...]


def _require_finite(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return value


def _require_finite_vec3(v: Vec3, name: str) -> Vec3:
    return (
        _require_finite(v[0], f"{name}[0]"),
        _require_finite(v[1], f"{name}[1]"),
        _require_finite(v[2], f"{name}[2]"),
    )


def _require_real(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {value!r}")
    try:
        out = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} is out of float range, got {value!r}") from exc
    return _require_finite(out, name)


def _require_positive(value: object, name: str) -> float:
    out = _require_real(value, name)
    if out <= 0.0:
        raise ValueError(f"{name} must be > 0, got {out!r}")
    return out


def _require_non_negative(value: object, name: str) -> float:
    out = _require_real(value, name)
    if out < 0.0:
        raise ValueError(f"{name} must be >= 0, got {out!r}")
    return out


def _require_sequence(value: object, name: str) -> Sequence[object]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ValueError(f"{name} must be a sequence")
    return value


def _require_vec3(value: object, name: str) -> Vec3:
    seq = _require_sequence(value, name)
    if len(seq) != 3:
        raise ValueError(f"{name} must be a length-3 sequence of real numbers")
    return (
        _require_real(seq[0], f"{name}[0]"),
        _require_real(seq[1], f"{name}[1]"),
        _require_real(seq[2], f"{name}[2]"),
    )


def _require_positive_vec3(value: object, name: str) -> Vec3:
    v = _require_vec3(value, name)
    return (
        _require_positive(v[0], f"{name}[0]"),
        _require_positive(v[1], f"{name}[1]"),
        _require_positive(v[2], f"{name}[2]"),
    )


def _require_unit_direction(value: object, name: str) -> Vec3:
    v = _require_vec3(value, name)
    scale = max(abs(v[0]), abs(v[1]), abs(v[2]))
    if scale == 0.0:
        raise ValueError(f"{name} must be non-zero")
    sv = (v[0] / scale, v[1] / scale, v[2] / scale)
    length = _norm(sv)
    return (sv[0] / length, sv[1] / length, sv[2] / length)


def _require_mat3(value: object, name: str) -> Mat3:
    seq = _require_sequence(value, name)
    if len(seq) != 3:
        raise ValueError(f"{name} must be a 3x3 sequence of real numbers")
    return (
        _require_vec3(seq[0], f"{name}[0]"),
        _require_vec3(seq[1], f"{name}[1]"),
        _require_vec3(seq[2], f"{name}[2]"),
    )


def _require_order(order: object) -> EulerOrder:
    if not isinstance(order, str) or order not in EULER_ORDERS:
        raise ValueError(f"order must be one of {EULER_ORDERS}, got {order!r}")
    return order  # type: ignore[return-value]


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(v: Vec3) -> float:
    return math.hypot(*v)


def _add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _scale(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


def _mat_transpose(m: Mat3) -> Mat3:
    return (
        (m[0][0], m[1][0], m[2][0]),
        (m[0][1], m[1][1], m[2][1]),
        (m[0][2], m[1][2], m[2][2]),
    )


def _mat_mul(a: Mat3, b: Mat3) -> Mat3:
    bt = _mat_transpose(b)
    return (
        (_dot(a[0], bt[0]), _dot(a[0], bt[1]), _dot(a[0], bt[2])),
        (_dot(a[1], bt[0]), _dot(a[1], bt[1]), _dot(a[1], bt[2])),
        (_dot(a[2], bt[0]), _dot(a[2], bt[1]), _dot(a[2], bt[2])),
    )


def _mat_vec(m: Mat3, v: Vec3) -> Vec3:
    return (_dot(m[0], v), _dot(m[1], v), _dot(m[2], v))


def _mat_det(m: Mat3) -> float:
    return _dot(m[0], _cross(m[1], m[2]))


def _require_rotation_matrix(value: object, name: str, tol: float = 1e-6) -> Mat3:
    tol_f = _require_positive(tol, "tol")
    m = _require_mat3(value, name)
    gram = _mat_mul(_mat_transpose(m), m)
    for i in range(3):
        for j in range(3):
            target = 1.0 if i == j else 0.0
            if abs(gram[i][j] - target) > tol_f:
                raise ValueError(f"{name} must be orthonormal within tol={tol_f}")
    if abs(_mat_det(m) - 1.0) > tol_f:
        raise ValueError(f"{name} must have determinant +1 within tol={tol_f}")
    return m


def _rot_x(angle: float) -> Mat3:
    c = math.cos(angle)
    s = math.sin(angle)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _rot_y(angle: float) -> Mat3:
    c = math.cos(angle)
    s = math.sin(angle)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _rot_z(angle: float) -> Mat3:
    c = math.cos(angle)
    s = math.sin(angle)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def _clamp_unit(value: float) -> float:
    if value < -1.0:
        return -1.0
    if value > 1.0:
        return 1.0
    return value


def _orthonormal_plane_basis(normal: Vec3) -> tuple[Vec3, Vec3]:
    ref: Vec3 = (1.0, 0.0, 0.0) if abs(normal[0]) < 0.9 else (0.0, 1.0, 0.0)
    raw_u = _cross(ref, normal)
    norm_u = _norm(raw_u)
    u = _scale(raw_u, 1.0 / norm_u)
    v = _cross(normal, u)
    return (u, v)


def _scale_radii(radii: Vec3, name: str) -> tuple[float, Vec3]:
    r_scale = max(radii)
    rs = (radii[0] / r_scale, radii[1] / r_scale, radii[2] / r_scale)
    if min(rs) == 0.0:
        raise ValueError(f"{name} aspect ratio is out of float range")
    return (r_scale, rs)


def euler_to_rotation_matrix(angles: Sequence[float], order: EulerOrder = "YXY") -> Mat3:
    """Convert intrinsic 3D Euler angles (radians) into a proper 3x3 rotation matrix.

    Supported intrinsic sequences are:
    - "YXY": ISB shoulder standard R = Ry(a1) * Rx(a2) * Ry(a3)
    - "YXZ": R = Ry(a1) * Rx(a2) * Rz(a3)
    - "XYZ": R = Rx(a1) * Ry(a2) * Rz(a3)
    """
    a1, a2, a3 = _require_vec3(angles, "angles")
    seq = _require_order(order)
    if seq == "YXY":
        return _mat_mul(_mat_mul(_rot_y(a1), _rot_x(a2)), _rot_y(a3))
    if seq == "YXZ":
        return _mat_mul(_mat_mul(_rot_y(a1), _rot_x(a2)), _rot_z(a3))
    return _mat_mul(_mat_mul(_rot_x(a1), _rot_y(a2)), _rot_z(a3))


def rotation_matrix_to_euler(
    matrix: Sequence[Sequence[float]],
    order: EulerOrder = "YXY",
    *,
    tol: float = 1e-6,
    gimbal_tol: float = 1e-9,
) -> Vec3:
    """Decompose a proper 3x3 rotation matrix into intrinsic Euler angles (radians).

    Handles gimbal-lock configurations by fixing the third angle to 0.0 and
    solving the combined first angle analytically.
    """
    seq = _require_order(order)
    g_tol = _require_positive(gimbal_tol, "gimbal_tol")
    r = _require_rotation_matrix(matrix, "matrix", tol=tol)

    if seq == "YXY":
        cb = _clamp_unit(r[1][1])
        beta = math.acos(cb)
        if math.hypot(r[0][1], r[2][1]) > g_tol:
            alpha = math.atan2(r[0][1], r[2][1])
            gamma = math.atan2(r[1][0], -r[1][2])
            return (alpha, beta, gamma)
        if cb >= 0.0:
            return (math.atan2(r[0][2], r[0][0]), 0.0, 0.0)
        return (math.atan2(-r[0][2], r[0][0]), math.pi, 0.0)

    if seq == "YXZ":
        sb = _clamp_unit(-r[1][2])
        beta = math.asin(sb)
        if math.hypot(r[0][2], r[2][2]) > g_tol:
            alpha = math.atan2(r[0][2], r[2][2])
            gamma = math.atan2(r[1][0], r[1][1])
            return (alpha, beta, gamma)
        if sb >= 0.0:
            return (math.atan2(r[0][1], r[0][0]), 0.5 * math.pi, 0.0)
        return (math.atan2(-r[0][1], r[0][0]), -0.5 * math.pi, 0.0)

    sb = _clamp_unit(r[0][2])
    beta = math.asin(sb)
    if math.hypot(r[1][2], r[2][2]) > g_tol:
        alpha = math.atan2(-r[1][2], r[2][2])
        gamma = math.atan2(-r[0][1], r[0][0])
        return (alpha, beta, gamma)
    if sb >= 0.0:
        return (math.atan2(r[1][0], r[1][1]), 0.5 * math.pi, 0.0)
    return (math.atan2(-r[1][0], r[1][1]), -0.5 * math.pi, 0.0)


def interpolate_periodic_angles(
    t: float,
    period: float,
    start_angles: Sequence[float],
    peak_angles: Sequence[float],
    waveform: Waveform = "cosine",
) -> PeriodicAngleState:
    """Evaluate smooth periodic angle motion and its analytical time derivative.

    - "cosine": w(t) = 0.5 * (1 - cos(2*pi*t/T)), ranging in [0, 1] with zero
      velocity at t = 0, T/2, and T.
    - "sine":   w(t) = sin(2*pi*t/T), ranging in [-1, 1].
    """
    t_f = _require_real(t, "t")
    period_f = _require_positive(period, "period")
    start = _require_vec3(start_angles, "start_angles")
    peak = _require_vec3(peak_angles, "peak_angles")
    if waveform not in ("cosine", "sine"):
        raise ValueError(f"waveform must be 'cosine' or 'sine', got {waveform!r}")

    omega = _require_finite((2.0 * math.pi) / period_f, "angular frequency")
    phase = _require_finite(omega * t_f, "phase")
    if waveform == "cosine":
        weight = 0.5 * (1.0 - math.cos(phase))
        dweight_dt = 0.5 * omega * math.sin(phase)
    else:
        weight = math.sin(phase)
        dweight_dt = omega * math.cos(phase)

    deltas = _require_finite_vec3(_sub(peak, start), "angle delta")
    angles = _require_finite_vec3(_add(start, _scale(deltas, weight)), "angles")
    velocity = _require_finite_vec3(_scale(deltas, dweight_dt), "angular_velocity")
    return PeriodicAngleState(
        t=t_f,
        period=period_f,
        phase=phase,
        waveform=waveform,
        angles=angles,
        angular_velocity=velocity,
    )


def forward_kinematics_chain(
    root_position: Sequence[float],
    links: Sequence[KinematicsLink],
) -> tuple[LinkPose, ...]:
    """Compute cumulative world orientations and joint positions for a 3D link chain."""
    pos = _require_vec3(root_position, "root_position")
    seq_links = _require_sequence(links, "links")
    rot = _IDENTITY_MAT3
    poses: list[LinkPose] = []
    for index, link in enumerate(seq_links):
        if not isinstance(link, KinematicsLink):
            raise ValueError(f"links[{index}] must be a KinematicsLink")
        if not isinstance(link.name, str) or not link.name.strip():
            raise ValueError(f"links[{index}].name must be a non-empty string")
        length = _require_positive(link.length, f"links[{index}].length")
        axis = _require_unit_direction(link.local_axis, f"links[{index}].local_axis")
        local_rot = euler_to_rotation_matrix(link.angles, link.order)
        rot = _mat_mul(rot, local_rot)
        direction = _mat_vec(rot, axis)
        end_pos = _require_finite_vec3(
            _add(pos, _scale(direction, length)),
            f"links[{index}].end_position",
        )
        poses.append(
            LinkPose(
                name=link.name,
                start_position=pos,
                end_position=end_pos,
                direction=direction,
                rotation=rot,
                length=length,
            )
        )
        pos = end_pos
    return tuple(poses)


def forward_kinematics_skeleton(
    parents: Sequence[int],
    offsets: Sequence[Vec3],
    local_rotations: Sequence[Mat3],
    *,
    root_translation: Sequence[float] = (0.0, 0.0, 0.0),
) -> tuple[JointPose, ...]:
    """Evaluate an arbitrary rooted skeleton from known local rotation matrices.

    The single root has parent -1. Other parent indices may refer to any
    declared joint, not necessarily an earlier one. Offsets are vectors in the
    parent's coordinate frame; the root's offset is in world coordinates.
    A joint's rotation affects descendants, not its own offset from its parent.
    Translation and offsets use the caller's consistent length unit. A zero
    offset is valid (e.g. a coincident helper joint). Output order matches input
    indices. This is forward evaluation of explicit rotations, not pose-to-
    rotation inference or a BVH parser.
    """
    relation = _require_sequence(parents, "parents")
    rest = _require_sequence(offsets, "offsets")
    rotations = _require_sequence(local_rotations, "local_rotations")
    count = len(relation)
    if not count or len(rest) != count or len(rotations) != count:
        raise ValueError("parents, offsets and local_rotations must have the same nonzero length")
    translation = _require_vec3(root_translation, "root_translation")

    roots: list[int] = []
    children: list[list[int]] = [[] for _ in relation]
    for index, parent in enumerate(relation):
        if type(parent) is not int or not -1 <= parent < count or parent == index:
            raise ValueError(f"parents[{index}] must be -1 or a distinct valid joint index")
        if parent == -1:
            roots.append(index)
        else:
            children[parent].append(index)
    if len(roots) != 1:
        raise ValueError("parents must define exactly one root")

    vectors = [_require_vec3(value, f"offsets[{i}]") for i, value in enumerate(rest)]
    local = [_require_rotation_matrix(value, f"local_rotations[{i}]")
             for i, value in enumerate(rotations)]
    root = roots[0]
    poses: list[JointPose | None] = [None] * count
    poses[root] = JointPose(
        _require_finite_vec3(_add(translation, vectors[root]), f"joints[{root}].position"),
        local[root],
    )
    pending = [root]
    visited = 0
    while pending:
        index = pending.pop()
        pose = poses[index]
        assert pose is not None
        visited += 1
        for child in children[index]:
            position = _require_finite_vec3(
                _add(pose.position, _mat_vec(pose.rotation, vectors[child])),
                f"joints[{child}].position",
            )
            poses[child] = JointPose(position, _mat_mul(pose.rotation, local[child]))
            pending.append(child)
    if visited != count:
        raise ValueError("parents contain a cycle or a joint disconnected from the root")
    return tuple(pose for pose in poses if pose is not None)


def reexpress_rotation(
    rotation: Sequence[Sequence[float]],
    source_basis: Sequence[Sequence[float]],
    target_basis: Sequence[Sequence[float]],
) -> Mat3:
    """Represent the same physical rotation in another known reference frame.

    Basis matrices are proper rotations whose columns give each local axis
    in one shared world frame. If C maps source coordinates into target
    coordinates, the target rotation is C R C^T. Without these explicit axes,
    joint positions alone cannot determine a missing twist.
    """
    local = _require_rotation_matrix(rotation, "rotation")
    source = _require_rotation_matrix(source_basis, "source_basis")
    target = _require_rotation_matrix(target_basis, "target_basis")
    change = _mat_mul(_mat_transpose(target), source)
    return _mat_mul(_mat_mul(change, local), _mat_transpose(change))


def shoulder_chain_kinematics(
    clavicle_angles: Sequence[float],
    scapula_angles: Sequence[float],
    humerus_angles: Sequence[float],
    *,
    root_position: Sequence[float] = (0.0, 0.0, 0.0),
    clavicle_length: float = 0.15,
    scapula_length: float = 0.12,
    humerus_length: float = 0.30,
    order: EulerOrder = "YXY",
    clavicle_axis: Sequence[float] = (1.0, 0.0, 0.0),
    scapula_axis: Sequence[float] = (1.0, 0.0, 0.0),
    humerus_axis: Sequence[float] = (0.0, -1.0, 0.0),
) -> ShoulderChainState:
    """Evaluate a three-link clavicle -> scapula -> humerus shoulder chain."""
    seq = _require_order(order)
    chain = (
        KinematicsLink(
            "clavicle",
            clavicle_length,
            _require_vec3(clavicle_axis, "clavicle_axis"),
            _require_vec3(clavicle_angles, "clavicle_angles"),
            seq,
        ),
        KinematicsLink(
            "scapula",
            scapula_length,
            _require_vec3(scapula_axis, "scapula_axis"),
            _require_vec3(scapula_angles, "scapula_angles"),
            seq,
        ),
        KinematicsLink(
            "humerus",
            humerus_length,
            _require_vec3(humerus_axis, "humerus_axis"),
            _require_vec3(humerus_angles, "humerus_angles"),
            seq,
        ),
    )
    poses = forward_kinematics_chain(root_position, chain)
    clav, scap, hum = poses
    return ShoulderChainState(
        sternoclavicular=clav.start_position,
        acromioclavicular=clav.end_position,
        glenohumeral=scap.end_position,
        elbow=hum.end_position,
        clavicle_direction=clav.direction,
        scapula_direction=scap.direction,
        humerus_direction=hum.direction,
        links=poses,
    )


def resolve_plane_normal(plane: AnatomicalPlane | Sequence[float]) -> Vec3:
    """Resolve an anatomical plane name or non-zero 3D normal into a unit normal."""
    if isinstance(plane, str):
        if plane not in ANATOMICAL_PLANE_NORMALS:
            raise ValueError(
                f"plane must be one of {tuple(ANATOMICAL_PLANE_NORMALS)} "
                f"or a 3D vector, got {plane!r}"
            )
        return ANATOMICAL_PLANE_NORMALS[plane]
    return _require_unit_direction(plane, "plane")


def slice_ellipsoid_plane(
    center: Sequence[float],
    radii: Sequence[float],
    rotation: Sequence[Sequence[float]],
    plane: AnatomicalPlane | Sequence[float],
    offset: float,
    *,
    tol: float = 1e-12,
) -> EllipsoidSlice:
    """Compute the exact closed-form intersection of an oriented 3D ellipsoid and a plane.

    The ellipsoid is (x - c)^T R diag(1/r_i^2) R^T (x - c) = 1 and the plane is
    n . x = offset where n is the resolved unit normal. Coordinates are scaled
    by max(radii) internally to avoid underflow/overflow for extreme radii.
    """
    c = _require_vec3(center, "center")
    r = _require_positive_vec3(radii, "radii")
    rot = _require_rotation_matrix(rotation, "rotation")
    n = resolve_plane_normal(plane)
    off = _require_real(offset, "offset")
    tol_f = _require_positive(tol, "tol")

    r_scale, rs = _scale_radii(r, "radii")
    rt = _mat_transpose(rot)
    n_local = _mat_vec(rt, n)
    h_s = math.hypot(n_local[0] * rs[0], n_local[1] * rs[1], n_local[2] * rs[2])
    d_raw = _require_finite(off - _dot(n, c), "plane distance")
    d_s = _require_finite(d_raw / r_scale, "scaled plane distance")
    ratio = d_s / h_s

    if not math.isfinite(ratio) or abs(ratio) > math.sqrt(1.0 + tol_f):
        return EllipsoidSlice(
            intersects=False,
            is_tangent=False,
            ellipse_center_3d=None,
            semi_axes=(0.0, 0.0),
            major_axis_3d=None,
            minor_axis_3d=None,
            area=0.0,
            plane_normal=n,
            offset=off,
        )

    rhs = 1.0 - ratio * ratio

    inv_rs = (1.0 / rs[0], 1.0 / rs[1], 1.0 / rs[2])
    inv_rs2 = (inv_rs[0] * inv_rs[0], inv_rs[1] * inv_rs[1], inv_rs[2] * inv_rs[2])
    if not all(math.isfinite(x) for x in inv_rs2):
        raise ValueError("radii aspect ratio is too extreme for float64")

    def _apply_qs(vec: Vec3) -> Vec3:
        local = _mat_vec(rt, vec)
        scaled = (local[0] * inv_rs2[0], local[1] * inv_rs2[1], local[2] * inv_rs2[2])
        return _mat_vec(rot, scaled)

    e1, e2 = _orthonormal_plane_basis(n)
    q_e1 = _apply_qs(e1)
    q_e2 = _apply_qs(e2)
    q_n = _apply_qs(n)

    a00 = _dot(e1, q_e1)
    a01 = _dot(e1, q_e2)
    a11 = _dot(e2, q_e2)
    b0 = d_s * _dot(e1, q_n)
    b1 = d_s * _dot(e2, q_n)

    det_a = _require_finite(a00 * a11 - a01 * a01, "ellipse quadratic determinant")
    y0_s = (-a11 * b0 + a01 * b1) / det_a
    y1_s = (a01 * b0 - a00 * b1) / det_a
    q0 = _add(c, _scale(n, d_raw))
    center_3d = _require_finite_vec3(
        _add(q0, _add(_scale(e1, y0_s * r_scale), _scale(e2, y1_s * r_scale))),
        "ellipse_center_3d",
    )

    if rhs <= tol_f:
        return EllipsoidSlice(
            intersects=True,
            is_tangent=True,
            ellipse_center_3d=center_3d,
            semi_axes=(0.0, 0.0),
            major_axis_3d=None,
            minor_axis_3d=None,
            area=0.0,
            plane_normal=n,
            offset=off,
        )

    # Analytic symmetric 2x2 eigendecomposition: v_max -> minor semi-axis, v_min -> major.
    tr = a00 + a11
    diff = a00 - a11
    disc = math.hypot(diff, 2.0 * a01)
    lam_max = 0.5 * (tr + disc)
    lam_min = 0.5 * (tr - disc)
    theta = 0.5 * math.atan2(2.0 * a01, diff)
    ct = math.cos(theta)
    st = math.sin(theta)

    semi_minor = _require_finite(math.sqrt(rhs / lam_max) * r_scale, "semi_minor")
    semi_major = _require_finite(math.sqrt(rhs / lam_min) * r_scale, "semi_major")
    minor_axis_3d = _add(_scale(e1, ct), _scale(e2, st))
    major_axis_3d = _add(_scale(e1, -st), _scale(e2, ct))
    area = _require_finite(math.pi * semi_major * semi_minor, "area")

    return EllipsoidSlice(
        intersects=True,
        is_tangent=False,
        ellipse_center_3d=center_3d,
        semi_axes=(semi_major, semi_minor),
        major_axis_3d=major_axis_3d,
        minor_axis_3d=minor_axis_3d,
        area=area,
        plane_normal=n,
        offset=off,
    )


def _unit_disk_cap_area(t: float) -> float:
    """Area of {(x, y) : x^2 + y^2 <= 1, x <= t}."""
    if t <= -1.0:
        return 0.0
    if t >= 1.0:
        return math.pi
    return math.acos(-t) + t * math.sqrt((1.0 - t) * (1.0 + t))


def _unit_disk_strip_x_moment(x_low: float, x_high: float) -> float:
    """Exact integral of 2 * x * sqrt(1 - x^2) over [x_low, x_high] clamped to [-1, 1]."""
    lo = max(-1.0, min(1.0, x_low))
    hi = max(-1.0, min(1.0, x_high))
    hi_term = max(0.0, (1.0 - hi) * (1.0 + hi)) ** 1.5
    lo_term = max(0.0, (1.0 - lo) * (1.0 + lo)) ** 1.5
    return -(2.0 / 3.0) * (hi_term - lo_term)


def slice_cylinder_plane(
    base_center: Sequence[float],
    axis: Sequence[float],
    radius: float,
    height: float,
    plane: AnatomicalPlane | Sequence[float],
    offset: float,
    *,
    tol: float = 1e-12,
) -> CylinderSlice:
    """Compute the exact closed-form intersection of a finite right circular cylinder and a plane.

    Handles perpendicular circular cross-sections, full oblique ellipses,
    cap-clipped oblique ellipses (exact unit-disk-strip closed form with
    centroid), parallel rectangular sections, tangent line/point contacts, and
    misses. Length and area tolerances scale relative to radius and height.
    """
    p0 = _require_vec3(base_center, "base_center")
    u = _require_unit_direction(axis, "axis")
    r = _require_positive(radius, "radius")
    h = _require_positive(height, "height")
    n = resolve_plane_normal(plane)
    off = _require_real(offset, "offset")
    tol_f = _require_positive(tol, "tol")

    cos_theta = _dot(n, u)
    abs_c = abs(cos_theta)
    d0 = _require_finite(off - _dot(n, p0), "plane distance")
    r_tol = r * tol_f
    h_tol = h * tol_f

    # Case 1: Plane parallel to cylinder axis.
    if abs_c <= tol_f:
        abs_d0 = abs(d0)
        if abs_d0 > r + r_tol:
            return CylinderSlice(False, "none", None, (0.0, 0.0), 0.0, 0.0, 0.0, n, off)
        center = _require_finite_vec3(
            _add(_add(p0, _scale(u, 0.5 * h)), _scale(n, d0)),
            "center_3d",
        )
        if abs_d0 >= r - r_tol:
            return CylinderSlice(True, "line", center, (0.0, 0.0), 0.0, h, 0.0, n, off)
        width = _require_finite(
            2.0 * math.sqrt((r - abs_d0) * (r + abs_d0)),
            "width",
        )
        area = _require_finite(width * h, "area")
        return CylinderSlice(True, "rectangle", center, (0.0, 0.0), width, h, area, n, off)

    # Case 2: Plane perpendicular to cylinder axis.
    if 1.0 - abs_c <= tol_f:
        s_hit = _require_finite(d0 / cos_theta, "axial intercept")
        if s_hit < -h_tol or s_hit > h + h_tol:
            return CylinderSlice(False, "none", None, (0.0, 0.0), 0.0, 0.0, 0.0, n, off)
        s_clamped = max(0.0, min(h, s_hit))
        center = _require_finite_vec3(_add(p0, _scale(u, s_clamped)), "center_3d")
        area = _require_finite(math.pi * r * r, "area")
        return CylinderSlice(
            True,
            "circle",
            center,
            (r, r),
            _require_finite(2.0 * r, "width"),
            _require_finite(2.0 * r, "length"),
            area,
            n,
            off,
        )

    # Case 3: Oblique plane; work in dimensionless unit-disk coordinates u = x / r.
    w = _sub(n, _scale(u, cos_theta))
    s_perp = _norm(w)
    e1 = _scale(w, 1.0 / s_perp)

    x_a = d0 / s_perp
    x_b = (d0 - cos_theta * h) / s_perp
    u_low = min(x_a, x_b) / r
    u_high = max(x_a, x_b) / r

    semi_major = _require_finite(r / abs_c, "semi_major")
    semi_minor = r
    width = _require_finite(2.0 * semi_minor, "width")
    length = _require_finite(2.0 * semi_major, "length")

    # Full unclipped ellipse lies strictly inside the cylinder height.
    if u_low <= -1.0 + tol_f and u_high >= 1.0 - tol_f:
        s_center = _require_finite(d0 / cos_theta, "ellipse axial center")
        center = _require_finite_vec3(_add(p0, _scale(u, s_center)), "center_3d")
        area = _require_finite(math.pi * semi_major * semi_minor, "area")
        return CylinderSlice(
            True,
            "ellipse",
            center,
            (semi_major, semi_minor),
            width,
            length,
            area,
            n,
            off,
        )

    # Miss outside cylinder end-caps.
    if u_high < -1.0 - tol_f or u_low > 1.0 + tol_f:
        return CylinderSlice(False, "none", None, (0.0, 0.0), 0.0, 0.0, 0.0, n, off)

    # Single rim tangent point (scale-invariant unit-disk area check).
    unit_area = _unit_disk_cap_area(u_high) - _unit_disk_cap_area(u_low)
    if unit_area <= tol_f:
        u_pt = max(-1.0, min(1.0, 0.5 * (u_low + u_high)))
        x_pt = u_pt * r
        s_pt = max(0.0, min(h, (d0 - s_perp * x_pt) / cos_theta))
        center = _require_finite_vec3(
            _add(_add(p0, _scale(u, s_pt)), _scale(e1, x_pt)),
            "center_3d",
        )
        return CylinderSlice(True, "point", center, (0.0, 0.0), 0.0, 0.0, 0.0, n, off)

    # Exact cap-clipped oblique ellipse with analytic centroid.
    x_bar = (_unit_disk_strip_x_moment(u_low, u_high) / unit_area) * r
    s_bar = (d0 - s_perp * x_bar) / cos_theta
    center = _require_finite_vec3(
        _add(_add(p0, _scale(u, s_bar)), _scale(e1, x_bar)),
        "center_3d",
    )
    area = _require_finite(unit_area * semi_minor * semi_major, "area")
    return CylinderSlice(
        True,
        "clipped_ellipse",
        center,
        (semi_major, semi_minor),
        width,
        length,
        area,
        n,
        off,
    )


def resolve_drr_view(view_or_direction: DRRView | Sequence[float]) -> Vec3:
    """Resolve a named DRR view or custom non-zero 3D vector into a unit ray direction."""
    if isinstance(view_or_direction, str):
        if view_or_direction not in DRR_VIEW_DIRECTIONS:
            raise ValueError(
                f"view_or_direction must be one of {tuple(DRR_VIEW_DIRECTIONS)} "
                f"or a 3D vector, got {view_or_direction!r}"
            )
        return DRR_VIEW_DIRECTIONS[view_or_direction]
    return _require_unit_direction(view_or_direction, "view_or_direction")


def ray_ellipsoid_chord_length(
    ray_origin: Sequence[float],
    ray_direction: Sequence[float],
    center: Sequence[float],
    radii: Sequence[float],
    rotation: Sequence[Sequence[float]],
    *,
    tol: float = 1e-12,
) -> RayEllipsoidHit:
    """Compute exact full-line intersection parameters and chord length with an ellipsoid.

    The ray direction is normalized internally so t_enter, t_exit, and
    chord_length are reported in world distance units along the line
    ray_origin + t * unit(ray_direction). Evaluation uses closest-approach
    coordinates normalized by max(radii) for scale invariance and numerical
    stability across extreme radii.
    """
    origin = _require_vec3(ray_origin, "ray_origin")
    direction = _require_unit_direction(ray_direction, "ray_direction")
    c = _require_vec3(center, "center")
    r = _require_positive_vec3(radii, "radii")
    rot = _require_rotation_matrix(rotation, "rotation")
    tol_f = _require_positive(tol, "tol")

    r_scale, rs = _scale_radii(r, "radii")
    rt = _mat_transpose(rot)
    o_world = _require_finite_vec3(_sub(origin, c), "ray offset")
    o_local = _mat_vec(rt, o_world)
    d_local = _mat_vec(rt, direction)
    o_s = _require_finite_vec3(
        (
            (o_local[0] / r_scale) / rs[0],
            (o_local[1] / r_scale) / rs[1],
            (o_local[2] / r_scale) / rs[2],
        ),
        "scaled ray origin",
    )
    d_s = _require_finite_vec3(
        (d_local[0] / rs[0], d_local[1] / rs[1], d_local[2] / rs[2]),
        "scaled ray direction",
    )

    a = _require_finite(_dot(d_s, d_s), "ray quadratic coefficient")
    t_closest_s = _require_finite(-_dot(o_s, d_s) / a, "ray closest parameter")
    p_s = _add(o_s, _scale(d_s, t_closest_s))
    p_norm = _norm(p_s)

    if not math.isfinite(p_norm) or p_norm > math.sqrt(1.0 + tol_f):
        return RayEllipsoidHit(False, False, None, None, 0.0)

    margin = 1.0 - p_norm * p_norm
    if margin <= tol_f:
        t_mid = _require_finite(t_closest_s * r_scale, "t_mid")
        return RayEllipsoidHit(True, True, t_mid, t_mid, 0.0)

    dt_s = math.sqrt(margin / a)
    t_enter = _require_finite((t_closest_s - dt_s) * r_scale, "t_enter")
    t_exit = _require_finite((t_closest_s + dt_s) * r_scale, "t_exit")
    chord_length = _require_finite(2.0 * dt_s * r_scale, "chord_length")
    return RayEllipsoidHit(True, False, t_enter, t_exit, chord_length)


def drr_projection_line_integral(
    ray_origin: Sequence[float],
    view_or_direction: DRRView | Sequence[float],
    ellipsoids: Sequence[AttenuatingEllipsoid],
    *,
    tol: float = 1e-12,
) -> DRRProjection:
    """Compute exact Beer-Lambert optical depth and transmission across weighted ellipsoids."""
    origin = _require_vec3(ray_origin, "ray_origin")
    direction = resolve_drr_view(view_or_direction)
    seq_ellipsoids = _require_sequence(ellipsoids, "ellipsoids")
    optical_depth = 0.0
    hits: list[RayEllipsoidHit] = []
    for index, ell in enumerate(seq_ellipsoids):
        if not isinstance(ell, AttenuatingEllipsoid):
            raise ValueError(f"ellipsoids[{index}] must be an AttenuatingEllipsoid")
        mu = _require_non_negative(ell.attenuation, f"ellipsoids[{index}].attenuation")
        hit = ray_ellipsoid_chord_length(
            origin,
            direction,
            ell.center,
            ell.radii,
            ell.rotation,
            tol=tol,
        )
        optical_depth = _require_finite(
            optical_depth + mu * hit.chord_length,
            "optical_depth",
        )
        hits.append(hit)
    return DRRProjection(
        view_direction=direction,
        optical_depth=optical_depth,
        transmission=math.exp(-optical_depth),
        hits=tuple(hits),
    )
