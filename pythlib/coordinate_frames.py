"""Orthonormal coordinate frames; the existing SVD remains in pythdragoras."""
import math

from pythdragoras import littlebit, reconstruct, svd


def _coordinate_scalar(value):
    if type(value) not in (int, float):
        raise ValueError("coordinate must be a finite number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError("coordinate out of range") from error
    if not math.isfinite(value):
        raise ValueError("coordinate must be finite")
    return value


def _coordinate_rows(rows, width=None):
    result = []
    for row in rows:
        if len(result) >= 100_000:
            raise ValueError("at most 100000 coordinate rows")
        if not isinstance(row, (tuple, list)):
            raise ValueError("expected coordinate row")
        if width is None:
            width = len(row)
        if not 1 <= width <= 3 or len(row) != width:
            raise ValueError("coordinate row width mismatch")
        result.append([_coordinate_scalar(v) for v in row])
    if not result:
        raise ValueError("at least one coordinate row required")
    return result


def restore_coordinate_frame(origin, basis, coefficients, *, step):
    """Restore approximate world coordinates from an explicit orthonormal frame.

    Basis rows are unit vectors in world axes. Coefficients are integer grid
    indices; step is in the caller's coordinate unit. No molecular semantics.
    """
    if not isinstance(origin, (tuple, list)) or len(origin) not in (2, 3):
        raise ValueError("origin must have two or three coordinates")
    origin = [_coordinate_scalar(v) for v in origin]
    dims = len(origin)
    vectors = _coordinate_rows(basis, dims)
    if len(vectors) > dims:
        raise ValueError("too many basis vectors")
    for i, u in enumerate(vectors):
        for j, v in enumerate(vectors):
            product = math.fsum(a * b for a, b in zip(u, v))
            if not math.isclose(product, float(i == j), rel_tol=0., abs_tol=1e-10):
                raise ValueError("basis must be orthonormal")
    step = _coordinate_scalar(step)
    if step <= 0:
        raise ValueError("step must be positive")
    points = []
    for row in coefficients:
        if (not isinstance(row, (tuple, list)) or len(row) != len(vectors)
                or any(type(v) is not int or abs(v) > 2**53 for v in row)):
            raise ValueError("expected exactly representable integer grid indices")
        if len(points) >= 100_000:
            raise ValueError("at most 100000 coordinate rows")
        try:
            point = [math.fsum([origin[j]] + [step * q * u[j]
                                for q, u in zip(row, vectors)]) for j in range(dims)]
        except (OverflowError, ValueError) as error:
            raise ValueError("restored coordinate out of range") from error
        points.append([_coordinate_scalar(v) for v in point])
    if not points:
        raise ValueError("at least one coordinate row required")
    return points


def _max_error(value):
    if value is None:
        return None
    value = _coordinate_scalar(value)
    if value < 0:
        raise ValueError("max_error must be nonnegative")
    return value


def _reconstruction_error(points, restored, max_error):
    distances = [_coordinate_scalar(math.dist(a, b))
                 for a, b in zip(points, restored, strict=True)]
    maximum = max(distances)
    rms = maximum * math.sqrt(math.fsum((v / maximum)**2 for v in distances) / len(distances)) if maximum else 0.
    if max_error is not None and maximum > max_error:
        raise ValueError("coordinate preview exceeds requested max error")
    return {"max_distance": maximum, "rms_distance": rms, "point_distances": distances}


def coordinate_error(points, restored, *, max_error=None):
    """Measure ordered paired 2D/3D coordinates using the frame error kernel.

    Both inputs must be nonempty, finite and equally shaped. This does not
    match point IDs or align coordinates; callers establish correspondence.
    Return max_distance, rms_distance and point_distances in input units.
    An optional maximum is enforced on the measured Euclidean distance.
    """
    max_error = _max_error(max_error)
    points = _coordinate_rows(points)
    width = len(points[0])
    if width not in (2, 3):
        raise ValueError("expected 2D/3D coordinates")
    restored = _coordinate_rows(restored, width)
    if len(points) != len(restored):
        raise ValueError("coordinate row count mismatch")
    return _reconstruction_error(points, restored, max_error)


def approximate_coordinates(points, *, step, basis="identity", rank=None, origin=None,
                            max_error=None):
    """Return a quantized 2D/3D frame and measured reconstruction error.

    Default: identity matrix and zero origin. Optionally choose centered SVD
    axes (using the existing solver) and an explicit reduced rank. All grid
    indices round to nearest, ties to even. This is deliberately lossy:
    the caller must retain authoritative coordinates separately. An optional
    max_error bounds the measured world-space reconstruction distance.
    """
    max_error = _max_error(max_error)
    points = _coordinate_rows(points)
    dims = len(points[0])
    if dims not in (2, 3) or basis not in ("identity", "svd"):
        raise ValueError("expected 2D/3D coordinates and identity or svd basis")
    rank = dims if rank is None else rank
    if type(rank) is not int or not 1 <= rank <= dims:
        raise ValueError("invalid coordinate rank")
    step = _coordinate_scalar(step)
    if step <= 0:
        raise ValueError("step must be positive")
    if origin is None:
        origin = ([0.] * dims if basis == "identity" else
                  [math.fsum(row[j] / len(points) for row in points) for j in range(dims)])
    elif not isinstance(origin, (tuple, list)) or len(origin) != dims:
        raise ValueError("origin dimension mismatch")
    origin = [_coordinate_scalar(v) for v in origin]
    centered = [[_coordinate_scalar(v - o) for v, o in zip(row, origin)] for row in points]
    identity = [[float(i == j) for j in range(dims)] for i in range(dims)]
    vectors = identity
    if basis == "svd":
        scale = max(abs(v) for row in centered for v in row)
        if scale:
            # Scale before Jacobi; pad short matrices so Vt has all axes,
            # including zero-variance axes. Zero rows do not change X^T X.
            normalized = [[v / scale for v in row] for row in centered]
            normalized += [[0.] * dims for _ in range(max(0, dims - len(normalized)))]
            _, _, vectors = svd(normalized)
    vectors = vectors[:rank]
    coefficients = []
    for row in centered:
        ticks = []
        for u in vectors:
            try:
                coordinate = math.fsum(a * b for a, b in zip(row, u)) / step
            except (OverflowError, ValueError) as error:
                raise ValueError("grid index out of range") from error
            if not math.isfinite(coordinate) or abs(coordinate) > 2**53:
                raise ValueError("grid index out of range")
            ticks.append(round(coordinate))
        coefficients.append(ticks)
    restored = restore_coordinate_frame(origin, vectors, coefficients, step=step)
    return {"schema": "coordinate-approximation/1", "basis_kind": basis,
            "origin": origin, "basis": vectors, "rank": rank, "step": step,
            "coefficients": coefficients,
            "error": _reconstruction_error(points, restored, max_error)}


def _point3(point):
    if not isinstance(point, (tuple, list)) or len(point) != 3:
        raise ValueError("expected a three-dimensional point")
    return [_coordinate_scalar(v) for v in point]


def _difference(a, b):
    return [_coordinate_scalar(x-y) for x,y in zip(a,b)]


def _unit3(vector):
    length = math.hypot(*vector)
    if not math.isfinite(length) or length == 0:
        raise ValueError("degenerate local frame direction")
    return [v/length for v in vector]


def _cross3(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0]]


def local_frame_3d(a, b, c):
    """Right-handed local frame at c, x along b->c, y in the a,b,c plane.

    The basis rows are unit vectors in world coordinates. Collinear or
    coincident reference points cannot define a unique frame and are rejected.
    """
    a,b,c = map(_point3,(a,b,c))
    x = _unit3(_difference(c,b))
    reference = _unit3(_difference(a,b))
    normal = _cross3(x,reference)
    if math.hypot(*normal) <= 1e-12:
        raise ValueError("collinear local frame references")
    z = _unit3(normal)
    y = _unit3(_cross3(z,x))
    return {"origin":c,"basis":[x,y,z]}


def place_internal_point(a, b, c, *, distance, angle_deg, torsion_deg):
    """Place d from a,b,c and explicit distance, angle b-c-d, torsion.

    Torsion is the signed rotation from the projected b->a vector about
    b->c towards the projected c->d vector. Positive rotation follows the
    right-handed frame. Angles are degrees; distances keep the caller's unit.
    """
    frame = local_frame_3d(a,b,c)
    distance,angle_deg,torsion_deg = map(_coordinate_scalar,(distance,angle_deg,torsion_deg))
    if distance <= 0 or not 0 < angle_deg < 180 or not -360 <= torsion_deg <= 360:
        raise ValueError("invalid internal coordinate parameters")
    angle,torsion = map(math.radians,(angle_deg,torsion_deg))
    local = [-distance*math.cos(angle),
             distance*math.sin(angle)*math.cos(torsion),
             distance*math.sin(angle)*math.sin(torsion)]
    return [_coordinate_scalar(math.fsum([frame["origin"][j]] +
                             [v*u[j] for v,u in zip(local,frame["basis"])]))
            for j in range(3)]


def littlebit_coordinate_preview(points, *, rank, stages=2, als_iters=6,
                                  max_error=None):
    """Explicit LittleBit candidate; reuse the existing approximation kernel.

    Compare reconstructed world coordinates in linear space, not an N-by-N
    overlap matrix. Does not select a rank, claim compression, or mutate input.
    """
    points = _coordinate_rows(points)
    dims = len(points[0])
    if dims not in (2,3) or len(points)>10000:
        raise ValueError("LittleBit preview requires 1..10000 2D/3D points")
    if (type(rank) is not int or not 1 <= rank <= min(dims,len(points))
            or type(stages) is not int or not 1 <= stages <= 8
            or type(als_iters) is not int or not 0 <= als_iters <= 20):
        raise ValueError("invalid LittleBit preview parameters")
    max_error = _max_error(max_error)
    origin = [math.fsum(row[j]/len(points) for row in points) for j in range(dims)]
    centered = [_difference(row,origin) for row in points]
    scale = max(abs(v) for row in centered for v in row) or 1.
    normalized = [[v/scale for v in row] for row in centered]
    parts = littlebit(normalized,rank=rank,stages=stages,als_iters=als_iters)
    restored = reconstruct(parts,len(points),dims)
    positions = [[_coordinate_scalar(o+scale*v) for o,v in zip(origin,row)]
                 for row in restored]
    return {"schema":"littlebit-coordinate-preview/1","origin":origin,"scale":scale,
            "rank":rank,"stages":stages,"als_iters":als_iters,"parts":parts,
            "positions":positions,"max_allowed_error":max_error,
            "error":_reconstruction_error(points, positions, max_error)}

def transfer_local_points(points, *, source_anchors, target_anchors):
    """Rigidly transfer 3D points between two right-handed three-point frames.

    Each anchor triple is ordered (a,b,c) as in local_frame_3d. The origin
    c is mapped exactly; unlike a fit, this does not rescale or deform
    templates to force the other anchor distances or angles to agree.
    """
    if (not isinstance(source_anchors,(list,tuple)) or len(source_anchors)!=3
            or not isinstance(target_anchors,(list,tuple)) or len(target_anchors)!=3):
        raise ValueError("three source and target anchors required")
    source=local_frame_3d(*source_anchors)
    target=local_frame_3d(*target_anchors)
    result=[]
    for point in _coordinate_rows(points,3):
        delta=_difference(point,source["origin"])
        local=[math.fsum(v*w for v,w in zip(delta,axis)) for axis in source["basis"]]
        mapped=[_coordinate_scalar(math.fsum([target["origin"][j]]+
                                  [v*u[j] for v,u in zip(local,target["basis"])]))
                for j in range(3)]
        result.append(mapped)
    return result
