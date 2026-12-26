"""Unit tests for pythlib.linear_transform_3d."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
import math

import pytest

from pythlib import linear_transform_3d as lt
from pythlib.linear_transform_3d import (
    VIDEO_TRANSFORMS,
    TransformAnalysis3D,
    TransformSample3D,
    analyze_transform3,
    apply_transform3,
    apply_transform3_batch,
    classify_orientation3,
    classify_transform3,
    compose_transforms3,
    depth_shear_matrix,
    det3,
    frobenius_norm3,
    identity_matrix,
    inverse3,
    is_orthogonal3,
    is_volume_preserving3,
    isochoric_stretch_matrix,
    lerp_matrix3,
    line_projection_morph_matrix,
    matmul3,
    pitch_matrix,
    plane_projection_morph_matrix,
    rank3,
    roll_matrix,
    sample_transform_path,
    trace3,
    transpose3,
    uniform_scale_matrix,
    x_reflection_morph_matrix,
    y_reflection_morph_matrix,
    yaw_matrix,
)

I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
Z3 = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
BAD_SCALARS = [True, False, "1", None, float("nan"), float("inf"), float("-inf"), 10**400, -(10**400), [1.0]]


def _approx_matrix(a, b, tol=1e-12):
    return all(abs(a[i][j] - b[i][j]) <= tol for i in range(3) for j in range(3))


class TestIdentityAndCatalog:
    def test_identity(self):
        assert identity_matrix() == I3
        assert det3(identity_matrix()) == 1.0

    def test_catalog_lists_ten_named_builders(self):
        names = [spec.name for spec in VIDEO_TRANSFORMS]
        assert names == [
            "yaw",
            "roll",
            "pitch",
            "depth_shear",
            "isochoric_stretch",
            "uniform_scale",
            "x_reflection_morph",
            "y_reflection_morph",
            "plane_projection_morph",
            "line_projection_morph",
        ]
        assert len(set(names)) == 10
        for spec in VIDEO_TRANSFORMS:
            assert callable(spec.builder)
            assert spec.parameter in {"theta", "k", "s", "t"}
            assert spec.description
            m = spec.builder(1.0)
            assert len(m) == 3 and all(len(row) == 3 for row in m)
        with pytest.raises(FrozenInstanceError):
            VIDEO_TRANSFORMS[0].name = "x"  # type: ignore[misc]

    def test_catalog_builders_match_functions(self):
        by_name = {spec.name: spec.builder for spec in VIDEO_TRANSFORMS}
        assert by_name["yaw"] is yaw_matrix
        assert by_name["roll"] is roll_matrix
        assert by_name["pitch"] is pitch_matrix
        assert by_name["depth_shear"] is depth_shear_matrix
        assert by_name["isochoric_stretch"] is isochoric_stretch_matrix
        assert by_name["uniform_scale"] is uniform_scale_matrix
        assert by_name["x_reflection_morph"] is x_reflection_morph_matrix
        assert by_name["y_reflection_morph"] is y_reflection_morph_matrix
        assert by_name["plane_projection_morph"] is plane_projection_morph_matrix
        assert by_name["line_projection_morph"] is line_projection_morph_matrix


class TestConstructors:
    def test_yaw_values_and_action(self):
        t = 0.7
        c, s = math.cos(t), math.sin(t)
        assert _approx_matrix(yaw_matrix(t), ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c)))
        assert yaw_matrix(0.0) == I3
        assert _approx_matrix(yaw_matrix(math.pi / 2), ((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)), 1e-15)
        # yaw fixes the y-axis
        assert apply_transform3(yaw_matrix(t), (0.0, 1.0, 0.0)) == pytest.approx((0.0, 1.0, 0.0))

    def test_roll_values_and_action(self):
        t = -1.1
        c, s = math.cos(t), math.sin(t)
        assert _approx_matrix(roll_matrix(t), ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c)))
        assert roll_matrix(0) == I3
        assert apply_transform3(roll_matrix(t), (1.0, 0.0, 0.0)) == pytest.approx((1.0, 0.0, 0.0))

    def test_pitch_values_and_action(self):
        t = 2.0
        c, s = math.cos(t), math.sin(t)
        assert _approx_matrix(pitch_matrix(t), ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0)))
        assert pitch_matrix(0.0) == I3
        assert apply_transform3(pitch_matrix(t), (0.0, 0.0, 1.0)) == pytest.approx((0.0, 0.0, 1.0))

    @pytest.mark.parametrize("builder", [yaw_matrix, roll_matrix, pitch_matrix])
    @pytest.mark.parametrize("theta", [-3.0, -0.4, 0.0, 1.3, math.pi, 7.5])
    def test_rotations_are_special_orthogonal(self, builder, theta):
        m = builder(theta)
        a = analyze_transform3(m)
        assert a.determinant == pytest.approx(1.0, abs=1e-12)
        assert a.rank == 3
        assert a.orientation == "preserving"
        assert a.is_orthogonal
        assert a.is_volume_preserving
        assert a.group == "SO(3)"
        assert _approx_matrix(inverse3(m), transpose3(m))
        assert _approx_matrix(matmul3(m, builder(-theta)), I3)

    def test_depth_shear(self):
        assert depth_shear_matrix(2.5) == ((1.0, 0.0, 2.5), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        assert depth_shear_matrix(0.0) == I3
        assert apply_transform3(depth_shear_matrix(2.0), (1.0, 1.0, 3.0)) == (7.0, 1.0, 3.0)
        a = analyze_transform3(depth_shear_matrix(2.5))
        assert a.determinant == 1.0
        assert a.group == "SL(3)"
        assert not a.is_orthogonal
        assert a.is_volume_preserving
        assert _approx_matrix(inverse3(depth_shear_matrix(2.5)), depth_shear_matrix(-2.5))

    def test_isochoric_stretch(self):
        m = isochoric_stretch_matrix(2.0)
        assert m == ((2.0, 0.0, 0.0), (0.0, 0.25, 0.0), (0.0, 0.0, 2.0))
        assert isochoric_stretch_matrix(1.0) == I3
        for s in (0.1, 0.5, 1.0, 3.0, 10.0):
            a = analyze_transform3(isochoric_stretch_matrix(s))
            assert a.determinant == pytest.approx(1.0, rel=1e-12)
            assert a.rank == 3
            assert a.is_volume_preserving
            assert a.group == ("SO(3)" if s == 1.0 else "SL(3)")

    def test_isochoric_rejects_nonpositive(self):
        for s in (0, 0.0, -1, -0.5):
            with pytest.raises(ValueError, match="positive"):
                isochoric_stretch_matrix(s)
        with pytest.raises(ValueError, match="floating-point range"):
            isochoric_stretch_matrix(1e-300)
        with pytest.raises(ValueError, match="floating-point range"):
            isochoric_stretch_matrix(1e300)

    def test_uniform_scale(self):
        assert uniform_scale_matrix(3.0) == ((3.0, 0.0, 0.0), (0.0, 3.0, 0.0), (0.0, 0.0, 3.0))
        assert uniform_scale_matrix(1.0) == I3
        a = analyze_transform3(uniform_scale_matrix(2.0))
        assert a.determinant == 8.0
        assert a.group == "GL(3)"
        assert a.orientation == "preserving"
        neg = analyze_transform3(uniform_scale_matrix(-1.0))
        assert neg.determinant == -1.0
        assert neg.group == "O(3)"
        assert neg.orientation == "reversing"
        assert analyze_transform3(uniform_scale_matrix(0.0)).group == "singular"
        assert analyze_transform3(uniform_scale_matrix(-2.0)).group == "GL(3)"

    @pytest.mark.parametrize(
        "builder, expected",
        [
            (x_reflection_morph_matrix, lambda t: ((t, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))),
            (y_reflection_morph_matrix, lambda t: ((1.0, 0.0, 0.0), (0.0, t, 0.0), (0.0, 0.0, 1.0))),
            (plane_projection_morph_matrix, lambda t: ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, t))),
        ],
    )
    def test_single_axis_morphs(self, builder, expected):
        for t in (-1.0, -0.3, 0.0, 0.5, 1.0, 2.0):
            assert builder(t) == expected(t)
        assert builder(1.0) == I3
        refl = analyze_transform3(builder(-1.0))
        assert refl.determinant == -1.0
        assert refl.orientation == "reversing"
        assert refl.rank == 3
        assert refl.is_orthogonal
        assert refl.is_volume_preserving
        assert refl.group == "O(3)"
        collapsed = analyze_transform3(builder(0.0))
        assert collapsed.determinant == 0.0
        assert collapsed.orientation == "collapsed"
        assert collapsed.rank == 2
        assert collapsed.group == "singular"
        assert not collapsed.is_volume_preserving

    def test_reflection_morph_midpoints(self):
        half = analyze_transform3(x_reflection_morph_matrix(0.5))
        assert half.determinant == 0.5
        assert half.group == "GL(3)"
        neg_half = analyze_transform3(y_reflection_morph_matrix(-0.5))
        assert neg_half.determinant == -0.5
        assert neg_half.orientation == "reversing"
        assert neg_half.group == "GL(3)"

    def test_line_projection_morph(self):
        assert line_projection_morph_matrix(0.25) == ((1.0, 0.0, 0.0), (0.0, 0.25, 0.0), (0.0, 0.0, 0.25))
        assert line_projection_morph_matrix(1.0) == I3
        collapsed = analyze_transform3(line_projection_morph_matrix(0.0))
        assert collapsed.rank == 1
        assert collapsed.orientation == "collapsed"
        assert collapsed.group == "singular"
        assert apply_transform3(line_projection_morph_matrix(0.0), (2.0, 3.0, 4.0)) == (2.0, 0.0, 0.0)
        refl = analyze_transform3(line_projection_morph_matrix(-1.0))
        assert refl.determinant == 1.0
        assert refl.group == "SO(3)"
        assert refl.orientation == "preserving"

    def test_plane_projection_endpoint(self):
        assert apply_transform3(plane_projection_morph_matrix(0.0), (2.0, 3.0, 4.0)) == (2.0, 3.0, 0.0)

    @pytest.mark.parametrize(
        "builder",
        [
            yaw_matrix,
            roll_matrix,
            pitch_matrix,
            depth_shear_matrix,
            isochoric_stretch_matrix,
            uniform_scale_matrix,
            x_reflection_morph_matrix,
            y_reflection_morph_matrix,
            plane_projection_morph_matrix,
            line_projection_morph_matrix,
        ],
    )
    def test_constructor_validation(self, builder):
        for bad in BAD_SCALARS:
            with pytest.raises(ValueError):
                builder(bad)


class TestArithmetic:
    A = ((1.0, 2.0, 3.0), (0.0, 1.0, 4.0), (5.0, 6.0, 0.0))
    B = ((2.0, 0.0, 1.0), (1.0, 3.0, 0.0), (0.0, 1.0, 2.0))

    def test_matmul(self):
        assert matmul3(self.A, I3) == self.A
        assert matmul3(I3, self.A) == self.A
        assert matmul3(self.A, self.B) == ((4.0, 9.0, 7.0), (1.0, 7.0, 8.0), (16.0, 18.0, 5.0))
        assert matmul3(self.A, self.B) != matmul3(self.B, self.A)
        assert matmul3([[1, 2, 3], [0, 1, 4], [5, 6, 0]], self.B) == matmul3(self.A, self.B)

    def test_apply(self):
        assert apply_transform3(self.A, (1.0, 0.0, -1.0)) == (-2.0, -4.0, 5.0)
        assert apply_transform3(I3, [4, 5, 6]) == (4.0, 5.0, 6.0)
        v = (0.3, -1.2, 2.5)
        lhs = apply_transform3(self.A, apply_transform3(self.B, v))
        rhs = apply_transform3(matmul3(self.A, self.B), v)
        assert lhs == pytest.approx(rhs)

    def test_apply_batch(self):
        pts = [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), [0.0, 0.0, 1.0]]
        assert apply_transform3_batch(self.A, pts) == ((1.0, 0.0, 5.0), (2.0, 1.0, 6.0), (3.0, 4.0, 0.0))
        assert apply_transform3_batch(self.A, []) == ()
        with pytest.raises(ValueError):
            apply_transform3_batch(self.A, "abc")
        with pytest.raises(ValueError):
            apply_transform3_batch(self.A, [(1.0, 2.0)])
        with pytest.raises(ValueError):
            apply_transform3_batch(self.A, ((1.0, 2.0, True),))

    def test_det_trace_transpose_norm(self):
        assert det3(self.A) == pytest.approx(1.0)
        assert det3(I3) == 1.0
        assert det3(Z3) == 0.0
        assert det3(((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0))) == -1.0
        assert trace3(self.A) == 2.0
        assert trace3(I3) == 3.0
        assert transpose3(self.A) == ((1.0, 0.0, 5.0), (2.0, 1.0, 6.0), (3.0, 4.0, 0.0))
        assert transpose3(transpose3(self.A)) == self.A
        assert frobenius_norm3(I3) == pytest.approx(math.sqrt(3.0))
        assert frobenius_norm3(Z3) == 0.0
        assert frobenius_norm3(((3.0, 4.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))) == 5.0
        # overflow-safe for huge entries
        big = 1e308
        assert frobenius_norm3(((big, 0.0, 0.0), (0.0, big, 0.0), (0.0, 0.0, 0.0))) == pytest.approx(
            big * math.sqrt(2.0)
        )
        # det is multiplicative
        assert det3(matmul3(self.A, self.B)) == pytest.approx(det3(self.A) * det3(self.B))

    def test_inverse(self):
        for m in (self.A, self.B, yaw_matrix(0.4), depth_shear_matrix(-3.0), isochoric_stretch_matrix(4.0)):
            inv = inverse3(m)
            assert _approx_matrix(matmul3(m, inv), I3, 1e-12)
            assert _approx_matrix(matmul3(inv, m), I3, 1e-12)
        assert inverse3(I3) == I3
        assert _approx_matrix(inverse3(((2.0, 0.0, 0.0), (0.0, 4.0, 0.0), (0.0, 0.0, -0.5))),
                              ((0.5, 0.0, 0.0), (0.0, 0.25, 0.0), (0.0, 0.0, -2.0)))

    def test_inverse_singular_rejected(self):
        for m in (Z3, plane_projection_morph_matrix(0.0), line_projection_morph_matrix(0.0),
                  x_reflection_morph_matrix(0.0), ((1.0, 2.0, 3.0), (2.0, 4.0, 6.0), (0.0, 1.0, 1.0))):
            with pytest.raises(ValueError, match="singular"):
                inverse3(m)
        with pytest.raises(ValueError, match="singular"):
            inverse3(uniform_scale_matrix(1e-5), tol=1e-12)
        with pytest.raises(ValueError, match="nonnegative"):
            inverse3(I3, tol=-1.0)

    @pytest.mark.parametrize(
        "m, expected",
        [
            (Z3, 0),
            (I3, 3),
            (((1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), 1),
            (line_projection_morph_matrix(0.0), 1),
            # non-diagonal rank 1: all rows multiples of (1, 2, 3)
            (((1.0, 2.0, 3.0), (2.0, 4.0, 6.0), (-1.0, -2.0, -3.0)), 1),
            (((0.0, 0.0, 0.0), (0.0, 0.0, 5.0), (0.0, 0.0, 0.0)), 1),
            (plane_projection_morph_matrix(0.0), 2),
            # non-diagonal rank 2: third row = first + second
            (((1.0, 0.0, 1.0), (0.0, 1.0, 1.0), (1.0, 1.0, 2.0)), 2),
            (((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 1.0)), 2),
            (((1.0, 2.0, 3.0), (0.0, 1.0, 4.0), (5.0, 6.0, 0.0)), 3),
            (uniform_scale_matrix(-2.0), 3),
        ],
    )
    def test_rank(self, m, expected):
        assert rank3(m) == expected

    def test_rank_scale_invariance_and_tolerance(self):
        r1 = ((1.0, 2.0, 3.0), (2.0, 4.0, 6.0), (-1.0, -2.0, -3.0))
        tiny = tuple(tuple(x * 1e-200 for x in row) for row in r1)
        assert rank3(tiny) == 1
        near = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1e-13))
        assert rank3(near) == 2
        assert rank3(near, tol=1e-14) == 3
        with pytest.raises(ValueError, match="nonnegative"):
            rank3(I3, tol=-1e-3)

    def test_orientation(self):
        assert classify_orientation3(2.0) == "preserving"
        assert classify_orientation3(-2.0) == "reversing"
        assert classify_orientation3(0.0) == "collapsed"
        assert classify_orientation3(1e-13) == "collapsed"
        assert classify_orientation3(-1e-13) == "collapsed"
        assert classify_orientation3(1e-13, tol=0.0) == "preserving"
        with pytest.raises(ValueError):
            classify_orientation3(float("nan"))
        with pytest.raises(ValueError, match="nonnegative"):
            classify_orientation3(1.0, tol=-1.0)

    def test_orthogonality(self):
        assert is_orthogonal3(I3)
        assert is_orthogonal3(roll_matrix(1.0))
        assert is_orthogonal3(x_reflection_morph_matrix(-1.0))
        assert not is_orthogonal3(uniform_scale_matrix(2.0))
        assert not is_orthogonal3(depth_shear_matrix(1.0))
        assert not is_orthogonal3(Z3)
        assert not is_orthogonal3(uniform_scale_matrix(1e200))

    def test_volume_preservation_uses_absolute_determinant(self):
        assert is_volume_preserving3(I3)
        assert is_volume_preserving3(depth_shear_matrix(5.0))
        assert is_volume_preserving3(y_reflection_morph_matrix(-1.0))  # det = -1
        assert is_volume_preserving3(uniform_scale_matrix(-1.0))
        assert not is_volume_preserving3(uniform_scale_matrix(2.0))
        assert not is_volume_preserving3(uniform_scale_matrix(-2.0))
        assert not is_volume_preserving3(uniform_scale_matrix(1e200))  # det overflows: not preserving

    def test_group_classification(self):
        assert classify_transform3(I3) == "SO(3)"
        assert classify_transform3(pitch_matrix(0.9)) == "SO(3)"
        assert classify_transform3(x_reflection_morph_matrix(-1.0)) == "O(3)"
        assert classify_transform3(depth_shear_matrix(1.0)) == "SL(3)"
        assert classify_transform3(isochoric_stretch_matrix(3.0)) == "SL(3)"
        # det = -1 but not orthogonal is GL(3), not SL(3)
        assert classify_transform3(((1.0, 1.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))) == "GL(3)"
        assert classify_transform3(uniform_scale_matrix(2.0)) == "GL(3)"
        assert classify_transform3(uniform_scale_matrix(-3.0)) == "GL(3)"
        assert classify_transform3(Z3) == "singular"
        assert classify_transform3(plane_projection_morph_matrix(0.0)) == "singular"

    def test_analyze(self):
        a = analyze_transform3(y_reflection_morph_matrix(-1.0))
        assert isinstance(a, TransformAnalysis3D)
        assert a.matrix == ((1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0))
        assert a.determinant == -1.0
        assert a.abs_determinant == 1.0
        assert a.trace == 1.0
        assert a.frobenius_norm == pytest.approx(math.sqrt(3.0))
        assert a.rank == 3
        assert a.orientation == "reversing"
        assert a.is_orthogonal
        assert a.is_volume_preserving
        assert a.group == "O(3)"
        with pytest.raises(FrozenInstanceError):
            a.rank = 1  # type: ignore[misc]
        z = analyze_transform3(Z3)
        assert (z.rank, z.orientation, z.group, z.frobenius_norm) == (0, "collapsed", "singular", 0.0)
        # integer input is normalized to floats
        assert analyze_transform3([[1, 0, 0], [0, 1, 0], [0, 0, 1]]).matrix == I3


class TestInterpolationCompositionSampling:
    A = ((1.0, 2.0, 3.0), (0.0, 1.0, 4.0), (5.0, 6.0, 0.0))
    B = ((2.0, 0.0, 1.0), (1.0, 3.0, 0.0), (0.0, 1.0, 2.0))

    def test_lerp(self):
        assert lerp_matrix3(self.A, self.B, 0.0) == self.A
        assert lerp_matrix3(self.A, self.B, 1.0) == self.B
        assert lerp_matrix3(self.A, self.B, 0.5) == ((1.5, 1.0, 2.0), (0.5, 2.0, 2.0), (2.5, 3.5, 1.0))
        assert lerp_matrix3(self.A, self.B, 2.0) == ((3.0, -2.0, -1.0), (2.0, 5.0, -4.0), (-5.0, -4.0, 4.0))
        assert lerp_matrix3(self.A, self.B, -1.0) == ((0.0, 4.0, 5.0), (-1.0, -1.0, 8.0), (10.0, 11.0, -2.0))
        # linear morph of the reflection family equals the constructor
        assert lerp_matrix3(I3, x_reflection_morph_matrix(-1.0), 0.25) == x_reflection_morph_matrix(0.5)

    def test_compose(self):
        assert compose_transforms3() == I3
        assert compose_transforms3(self.A) == self.A
        assert compose_transforms3(self.A, self.B) == matmul3(self.A, self.B)
        v = (1.0, -2.0, 0.5)
        lhs = apply_transform3(self.A, apply_transform3(self.B, v))
        rhs = apply_transform3(compose_transforms3(self.A, self.B), v)
        assert lhs == pytest.approx(rhs)
        c = depth_shear_matrix(0.3)
        left = compose_transforms3(compose_transforms3(self.A, self.B), c)
        right = compose_transforms3(self.A, compose_transforms3(self.B, c))
        assert _approx_matrix(left, right)
        rot = compose_transforms3(yaw_matrix(0.3), roll_matrix(0.5), pitch_matrix(-0.2))
        assert classify_transform3(rot) == "SO(3)"
        assert compose_transforms3(self.A, identity_matrix()) == self.A

    def test_sample_reflection_morph_crosses_zero(self):
        samples = sample_transform_path(x_reflection_morph_matrix, [1.0, 0.5, 0.0, -0.5, -1.0])
        assert all(isinstance(s, TransformSample3D) for s in samples)
        assert [s.param for s in samples] == [1.0, 0.5, 0.0, -0.5, -1.0]
        assert [s.analysis.orientation for s in samples] == [
            "preserving", "preserving", "collapsed", "reversing", "reversing",
        ]
        assert [s.analysis.group for s in samples] == ["SO(3)", "GL(3)", "singular", "GL(3)", "O(3)"]
        assert [s.analysis.rank for s in samples] == [3, 3, 2, 3, 3]
        assert samples[2].matrix == x_reflection_morph_matrix(0.0)

    def test_sample_projection_morphs_collapse_rank(self):
        plane = sample_transform_path(plane_projection_morph_matrix, (1.0, 0.5, 0.0))
        assert [s.analysis.rank for s in plane] == [3, 3, 2]
        line = sample_transform_path(line_projection_morph_matrix, (1.0, 0.5, 0.0))
        assert [s.analysis.rank for s in line] == [3, 3, 1]
        assert line[-1].analysis.group == "singular"

    def test_sample_validation(self):
        with pytest.raises(ValueError, match="callable"):
            sample_transform_path(3, [1.0])  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="non-empty"):
            sample_transform_path(yaw_matrix, [])
        with pytest.raises(ValueError, match="non-empty"):
            sample_transform_path(yaw_matrix, "12")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            sample_transform_path(yaw_matrix, [1.0, float("nan")])
        with pytest.raises(ValueError):
            sample_transform_path(yaw_matrix, [True])
        with pytest.raises(ValueError, match="nonnegative"):
            sample_transform_path(yaw_matrix, [1.0], tol=-1.0)
        with pytest.raises(ValueError):
            sample_transform_path(lambda p: ((p, 0.0), (0.0, 1.0)), [1.0])
        with pytest.raises(ValueError):
            sample_transform_path(lambda p: 1.0, [1.0])


class TestValidation:
    @pytest.mark.parametrize("bad", BAD_SCALARS)
    def test_bad_entries(self, bad):
        m = ((1.0, 0.0, 0.0), (0.0, bad, 0.0), (0.0, 0.0, 1.0))
        for fn in (det3, trace3, transpose3, frobenius_norm3, inverse3, rank3, is_orthogonal3,
                   is_volume_preserving3, classify_transform3, analyze_transform3):
            with pytest.raises(ValueError):
                fn(m)
        with pytest.raises(ValueError):
            apply_transform3(I3, (1.0, bad, 0.0))
        with pytest.raises(ValueError):
            matmul3(m, I3)
        with pytest.raises(ValueError):
            lerp_matrix3(I3, m, 0.5)
        with pytest.raises(ValueError):
            compose_transforms3(I3, m)

    @pytest.mark.parametrize(
        "bad",
        [
            None,
            "abc",
            5,
            ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
            ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0)),
            ((1.0, 0.0), (0.0, 1.0), (0.0, 0.0)),
            ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0)),
            ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 1.0),
        ],
    )
    def test_bad_shapes(self, bad):
        with pytest.raises(ValueError):
            det3(bad)
        with pytest.raises(ValueError):
            analyze_transform3(bad)

    def test_bad_vectors(self):
        for bad in (None, "xyz", (1.0, 2.0), (1.0, 2.0, 3.0, 4.0), 1.0):
            with pytest.raises(ValueError):
                apply_transform3(I3, bad)

    def test_bad_interpolation_parameter(self):
        for bad in BAD_SCALARS:
            with pytest.raises(ValueError):
                lerp_matrix3(I3, Z3, bad)

    def test_negative_tolerances(self):
        for fn in (is_orthogonal3, is_volume_preserving3, classify_transform3, analyze_transform3):
            with pytest.raises(ValueError, match="nonnegative"):
                fn(I3, tol=-1e-9)
        with pytest.raises(ValueError):
            analyze_transform3(I3, tol=float("nan"))

    def test_overflow_outputs(self):
        big = uniform_scale_matrix(1e200)
        with pytest.raises(ValueError, match="not finite"):
            det3(big)
        with pytest.raises(ValueError, match="not finite"):
            matmul3(big, big)
        with pytest.raises(ValueError, match="not finite"):
            apply_transform3(big, (1e200, 0.0, 0.0))
        with pytest.raises(ValueError, match="not finite"):
            trace3(((1e308, 0.0, 0.0), (0.0, 1e308, 0.0), (0.0, 0.0, 1e308)))
        with pytest.raises(ValueError, match="not finite"):
            lerp_matrix3(uniform_scale_matrix(-1e308), uniform_scale_matrix(1e308), 3.0)
        with pytest.raises(ValueError, match="not finite"):
            analyze_transform3(big)
        with pytest.raises(ValueError, match="singular"):
            inverse3(uniform_scale_matrix(1e-200))

    def test_module_is_stdlib_only(self):
        import ast
        from pathlib import Path

        tree = ast.parse(Path(lt.__file__).read_text(encoding="utf-8"))
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add((node.module or "").split(".")[0])
        assert mods <= {"__future__", "dataclasses", "math", "typing"}
