"""Unit tests for pythlib.joint_kinematics_3d (stdlib-only)."""

from __future__ import annotations

import math
import unittest

from pythlib import joint_kinematics_3d as jk


def _mat_mul(a, b):
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def _mat_t(m):
    return tuple(tuple(m[j][i] for j in range(3)) for i in range(3))


def _mat_vec(m, v):
    return tuple(sum(m[i][j] * v[j] for j in range(3)) for i in range(3))


def _mat_det(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _simpson(fn, lo, hi, steps):
    h = (hi - lo) / steps
    total = fn(lo) + fn(hi)
    for i in range(1, steps):
        x = lo + i * h
        total += (4.0 if i % 2 == 1 else 2.0) * fn(x)
    return total * (h / 3.0)


class RotationAndEulerTests(unittest.TestCase):
    def assertMatClose(self, a, b, places=10):
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(a[i][j], b[i][j], places=places)

    def assertProperRotation(self, m, places=12):
        gram = _mat_mul(_mat_t(m), m)
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        self.assertMatClose(gram, identity, places=places)
        self.assertAlmostEqual(_mat_det(m), 1.0, places=places)

    def test_euler_round_trip_all_orders(self):
        samples = (
            (0.0, 0.3, 0.0),
            (0.4, 0.7, -0.5),
            (-1.1, 0.25, 0.9),
            (2.2, 1.1, -2.0),
            (-0.6, -0.4, 0.3),
        )
        for order in jk.EULER_ORDERS:
            for angles in samples:
                rot = jk.euler_to_rotation_matrix(angles, order=order)
                self.assertProperRotation(rot)
                recovered = jk.rotation_matrix_to_euler(rot, order=order)
                rebuilt = jk.euler_to_rotation_matrix(recovered, order=order)
                self.assertMatClose(rot, rebuilt, places=10)

    def test_yxy_non_singular_exact_recovery(self):
        angles = (0.55, 0.95, -0.35)
        rot = jk.euler_to_rotation_matrix(angles, order="YXY")
        recovered = jk.rotation_matrix_to_euler(rot, order="YXY")
        for got, exp in zip(recovered, angles, strict=True):
            self.assertAlmostEqual(got, exp, places=12)

    def test_gimbal_lock_all_branches(self):
        cases = (
            ("YXY", (0.7, 0.0, 0.4)),
            ("YXY", (0.7, math.pi, -0.4)),
            ("YXZ", (0.5, 0.5 * math.pi, -0.3)),
            ("YXZ", (0.5, -0.5 * math.pi, 0.3)),
            ("XYZ", (0.6, 0.5 * math.pi, 0.2)),
            ("XYZ", (0.6, -0.5 * math.pi, -0.2)),
        )
        for order, angles in cases:
            rot = jk.euler_to_rotation_matrix(angles, order=order)
            self.assertProperRotation(rot)
            recovered = jk.rotation_matrix_to_euler(rot, order=order)
            self.assertEqual(recovered[2], 0.0)
            rebuilt = jk.euler_to_rotation_matrix(recovered, order=order)
            self.assertMatClose(rot, rebuilt, places=10)

    def test_rotation_decomposition_clamps_unit_entry_overshoot(self):
        eps = 1e-8
        over_pos = ((1.0, 0.0, 0.0), (0.0, 1.0 + eps, 0.0), (0.0, 0.0, 1.0))
        over_neg = ((1.0, 0.0, 0.0), (0.0, -1.0 - eps, 0.0), (0.0, 0.0, -1.0))
        self.assertEqual(
            jk.rotation_matrix_to_euler(over_pos, order="YXY"),
            (0.0, 0.0, 0.0),
        )
        self.assertEqual(
            jk.rotation_matrix_to_euler(over_neg, order="YXY"),
            (0.0, math.pi, 0.0),
        )


class PeriodicInterpolationTests(unittest.TestCase):
    def test_cosine_boundaries_and_velocity(self):
        start = (0.1, -0.2, 0.3)
        peak = (1.1, 0.8, -0.7)
        period = 4.0

        s0 = jk.interpolate_periodic_angles(0.0, period, start, peak, waveform="cosine")
        s_mid = jk.interpolate_periodic_angles(2.0, period, start, peak, waveform="cosine")
        s_end = jk.interpolate_periodic_angles(4.0, period, start, peak, waveform="cosine")

        for i in range(3):
            self.assertAlmostEqual(s0.angles[i], start[i], places=12)
            self.assertAlmostEqual(s_mid.angles[i], peak[i], places=12)
            self.assertAlmostEqual(s_end.angles[i], start[i], places=12)
            self.assertAlmostEqual(s0.angular_velocity[i], 0.0, places=12)
            self.assertAlmostEqual(s_mid.angular_velocity[i], 0.0, places=12)
            self.assertAlmostEqual(s_end.angular_velocity[i], 0.0, places=12)

    def test_sine_and_cosine_finite_difference_velocity(self):
        start = (-0.3, 0.2, 0.5)
        peak = (0.9, 1.4, -0.1)
        period = 3.5
        eps = 1e-6

        for waveform in ("cosine", "sine"):
            for t in (0.0, 0.45, 1.1, 2.7, 3.5):
                cur = jk.interpolate_periodic_angles(
                    t, period, start, peak, waveform=waveform
                )
                plus = jk.interpolate_periodic_angles(
                    t + eps, period, start, peak, waveform=waveform
                )
                minus = jk.interpolate_periodic_angles(
                    t - eps, period, start, peak, waveform=waveform
                )
                for i in range(3):
                    fd = (plus.angles[i] - minus.angles[i]) / (2.0 * eps)
                    self.assertAlmostEqual(cur.angular_velocity[i], fd, places=6)

        q = jk.interpolate_periodic_angles(
            period / 4.0, period, start, peak, waveform="sine"
        )
        for i in range(3):
            self.assertAlmostEqual(q.angles[i], peak[i], places=12)


class ForwardKinematicsTests(unittest.TestCase):
    def test_empty_chain_returns_empty_tuple(self):
        self.assertEqual(jk.forward_kinematics_chain((1.0, 2.0, 3.0), ()), ())

    def test_shoulder_chain_continuity_and_lengths(self):
        state = jk.shoulder_chain_kinematics(
            (0.2, 0.15, -0.1),
            (-0.3, 0.25, 0.2),
            (0.4, 0.9, -0.35),
            root_position=(0.1, -0.2, 1.3),
            clavicle_length=0.16,
            scapula_length=0.13,
            humerus_length=0.31,
            order="YXY",
        )
        self.assertEqual(len(state.links), 3)
        self.assertEqual(state.sternoclavicular, (0.1, -0.2, 1.3))
        self.assertEqual(state.acromioclavicular, state.links[0].end_position)
        self.assertEqual(state.acromioclavicular, state.links[1].start_position)
        self.assertEqual(state.glenohumeral, state.links[1].end_position)
        self.assertEqual(state.glenohumeral, state.links[2].start_position)
        self.assertEqual(state.elbow, state.links[2].end_position)

        self.assertAlmostEqual(
            _dist(state.sternoclavicular, state.acromioclavicular), 0.16, places=12
        )
        self.assertAlmostEqual(
            _dist(state.acromioclavicular, state.glenohumeral), 0.13, places=12
        )
        self.assertAlmostEqual(
            _dist(state.glenohumeral, state.elbow), 0.31, places=12
        )

        for d in (
            state.clavicle_direction,
            state.scapula_direction,
            state.humerus_direction,
        ):
            self.assertAlmostEqual(math.sqrt(_dot(d, d)), 1.0, places=12)

    def test_neutral_shoulder_chain_coordinates(self):
        state = jk.shoulder_chain_kinematics(
            (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        )
        self.assertAlmostEqual(state.acromioclavicular[0], 0.15, places=12)
        self.assertAlmostEqual(state.glenohumeral[0], 0.27, places=12)
        self.assertAlmostEqual(state.elbow[0], 0.27, places=12)
        self.assertAlmostEqual(state.elbow[1], -0.30, places=12)
        self.assertAlmostEqual(state.elbow[2], 0.0, places=12)

    def test_giant_local_axis_normalizes_safely(self):
        poses = jk.forward_kinematics_chain(
            (0.0, 0.0, 0.0),
            (jk.KinematicsLink("huge_axis", 2.0, (1e200, 0.0, 0.0), (0.0, 0.0, 0.0)),),
        )
        self.assertEqual(poses[0].direction, (1.0, 0.0, 0.0))
        self.assertEqual(poses[0].end_position, (2.0, 0.0, 0.0))


class BranchingSkeletonTests(unittest.TestCase):
    identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    z90 = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
    zminus90 = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))
    x90 = ((1, 0, 0), (0, 0, -1), (0, 1, 0))

    def test_invented_dog_branches_and_out_of_order_root(self):
        # A trunk root with separate limbs, tail and a coincident helper.
        parents = (3, 3, 0, -1, 3, 1)
        offsets = ((1, 0, 0), (-1, 0, 0), (0, 0, -1),
                   (1, 0, 0), (0, 1, 0), (0, 0, 0))
        local = (self.x90, self.identity, self.identity,
                 self.z90, self.identity, self.identity)
        poses = jk.forward_kinematics_skeleton(
            parents, offsets, local, root_translation=(10, 20, 30))
        self.assertEqual(tuple(p.position for p in poses),
                         ((11, 21, 30), (11, 19, 30), (10, 21, 30),
                          (11, 20, 30), (10, 20, 30), (11, 19, 30)))
        self.assertEqual(poses[2].rotation, _mat_mul(self.z90, self.x90))
        self.assertEqual(poses[4].rotation, self.z90)
        # A joint declaration permutation must not alter physical poses.
        permutation = (3, 4, 2, 5, 0, 1)
        index = {old: new for new, old in enumerate(permutation)}
        reordered = jk.forward_kinematics_skeleton(
            tuple(-1 if parents[j] == -1 else index[parents[j]] for j in permutation),
            tuple(offsets[j] for j in permutation),
            tuple(local[j] for j in permutation), root_translation=(10, 20, 30))
        self.assertEqual(reordered, tuple(poses[j] for j in permutation))

    def test_invented_eagle_symmetric_wing_tips(self):
        parents = (-1, 0, 1, 0, 3, 0)
        offsets = ((0, 0, 0), (-1, 0, 0), (-1, 0, 0),
                   (1, 0, 0), (1, 0, 0), (0, -2, 0))
        local = (self.identity, self.zminus90, self.identity,
                 self.z90, self.identity, self.identity)
        poses = jk.forward_kinematics_skeleton(parents, offsets, local)
        self.assertEqual(tuple(p.position for p in poses),
                         ((0, 0, 0), (-1, 0, 0), (-1, 1, 0),
                          (1, 0, 0), (1, 1, 0), (0, -2, 0)))
        for i in range(1, len(poses)):
            self.assertAlmostEqual(_dist(poses[i].position, poses[parents[i]].position),
                                   _dist(offsets[i], (0, 0, 0)))

    def test_serial_chain_agrees_with_existing_api(self):
        links = (
            jk.KinematicsLink("first", 2.0, (1, 0, 0), (.2, -.3, .4), "XYZ"),
            jk.KinematicsLink("second", 1.5, (0, 1, 0), (-.5, .1, .7), "YXZ"),
        )
        expected = jk.forward_kinematics_chain((3, 4, 5), links)
        poses = jk.forward_kinematics_skeleton(
            (-1, 0, 1), ((0, 0, 0), (2, 0, 0), (0, 1.5, 0)),
            (jk.euler_to_rotation_matrix(links[0].angles, links[0].order),
             jk.euler_to_rotation_matrix(links[1].angles, links[1].order),
             self.identity), root_translation=(3, 4, 5))
        for i, link in enumerate(expected):
            self.assertEqual(poses[i].position, link.start_position)
            self.assertEqual(poses[i].rotation, link.rotation)
            for got, want in zip(poses[i + 1].position, link.end_position):
                self.assertAlmostEqual(got, want)

    def test_explicit_basis_reexpression_preserves_physical_vector(self):
        source, target, rotation = self.z90, self.x90, self.zminus90
        converted = jk.reexpress_rotation(rotation, source, target)
        # Compare physical action on a vector represented in both frames.
        v = (2, -3, 5)
        source_vector = _mat_vec(_mat_t(source), v)
        target_vector = _mat_vec(_mat_t(target), v)
        self.assertEqual(_mat_vec(source, _mat_vec(rotation, source_vector)),
                         _mat_vec(target, _mat_vec(converted, target_vector)))
        self.assertEqual(jk.reexpress_rotation(converted, target, source), rotation)
        self.assertEqual(jk.reexpress_rotation(rotation, source, source), rotation)
        self.assertAlmostEqual(_mat_det(converted), 1.0)

    def test_deep_skeleton_does_not_depend_on_python_recursion(self):
        count = 1500
        poses = jk.forward_kinematics_skeleton(
            (-1, *range(count - 1)), ((1, 0, 0),) * count, (self.identity,) * count)
        self.assertEqual(len(poses), count)
        self.assertEqual(poses[-1].position, (float(count), 0, 0))

    def test_rejects_invalid_skeleton_and_frames(self):
        unit, zero = self.identity, (0, 0, 0)
        invalid = (
            ((), (), ()),
            ((0,), (zero,), (unit,)),
            ((-1, -1), (zero, zero), (unit, unit)),
            ((-1, 2, 1), (zero,)*3, (unit,)*3),
            ((1, 0), (zero, zero), (unit, unit)),
            ((-1, True), (zero, zero), (unit, unit)),
            ((-1, 2), (zero, zero), (unit, unit)),
            ((-1,), (), (unit,)),
            ((-1,), ((math.nan, 0, 0),), (unit,)),
            ((-1,), ((True, 0, 0),), (unit,)),
            ((-1,), (zero,), (((-1, 0, 0), (0, 1, 0), (0, 0, 1)),)),
        )
        for parents, offsets, rotations in invalid:
            with self.subTest(parents=parents, offsets=offsets):
                with self.assertRaises(ValueError):
                    jk.forward_kinematics_skeleton(parents, offsets, rotations)
        with self.assertRaises(ValueError):
            jk.forward_kinematics_skeleton((-1,), ((1e308, 0, 0),), (unit,),
                                           root_translation=(1e308, 0, 0))
        reflection = ((-1, 0, 0), (0, 1, 0), (0, 0, 1))
        for matrices in ((reflection, unit, unit), (unit, reflection, unit),
                         (unit, unit, reflection), (unit, unit, ((0, 0, 0),)*3)):
            with self.assertRaises(ValueError):
                jk.reexpress_rotation(*matrices)


class EllipsoidSlicingTests(unittest.TestCase):
    def test_axis_aligned_standard_planes(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        radii = (2.0, 3.0, 5.0)

        ax = jk.slice_ellipsoid_plane((0.0, 0.0, 0.0), radii, identity, "axial", 0.0)
        self.assertTrue(ax.intersects)
        self.assertFalse(ax.is_tangent)
        self.assertAlmostEqual(ax.semi_axes[0], 3.0, places=12)
        self.assertAlmostEqual(ax.semi_axes[1], 2.0, places=12)
        self.assertAlmostEqual(ax.area, math.pi * 6.0, places=12)
        self.assertAlmostEqual(_dot(ax.major_axis_3d, ax.minor_axis_3d), 0.0, places=12)

        cor = jk.slice_ellipsoid_plane((1.0, 2.0, 3.0), radii, identity, "coronal", 2.0)
        self.assertAlmostEqual(cor.area, math.pi * 10.0, places=12)
        self.assertAlmostEqual(cor.ellipse_center_3d[1], 2.0, places=12)

        sag = jk.slice_ellipsoid_plane((1.0, 2.0, 3.0), radii, identity, "sagittal", 1.0)
        self.assertAlmostEqual(sag.area, math.pi * 15.0, places=12)
        self.assertAlmostEqual(sag.ellipse_center_3d[0], 1.0, places=12)

    def test_tangent_and_miss(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        tang = jk.slice_ellipsoid_plane(
            (0.0, 0.0, 1.0), (2.0, 3.0, 4.0), identity, "axial", 5.0
        )
        self.assertTrue(tang.intersects)
        self.assertTrue(tang.is_tangent)
        self.assertEqual(tang.area, 0.0)
        self.assertEqual(tang.semi_axes, (0.0, 0.0))
        self.assertAlmostEqual(tang.ellipse_center_3d[2], 5.0, places=12)

        miss = jk.slice_ellipsoid_plane(
            (0.0, 0.0, 1.0), (2.0, 3.0, 4.0), identity, "axial", 5.1
        )
        self.assertFalse(miss.intersects)
        self.assertFalse(miss.is_tangent)
        self.assertIsNone(miss.ellipse_center_3d)
        self.assertEqual(miss.area, 0.0)

    def test_rotated_ellipsoid_center_and_cavalieri_volume(self):
        radii = (1.5, 2.2, 3.4)
        rot = jk.euler_to_rotation_matrix((0.6, 0.85, -0.4), order="YXZ")
        rt = _mat_t(rot)
        center = (0.5, -0.7, 1.2)
        expected_vol = (4.0 / 3.0) * math.pi * radii[0] * radii[1] * radii[2]

        for plane in ("axial", "coronal", "sagittal", (1.0, 2.0, 2.0)):
            n = jk.resolve_plane_normal(plane)
            n_local = _mat_vec(rt, n)
            qinv_n_local = tuple(n_local[i] * radii[i] * radii[i] for i in range(3))
            qinv_n = _mat_vec(rot, qinv_n_local)
            h_sq = _dot(n, qinv_n)
            support = math.sqrt(h_sq)
            c_off = _dot(n, center)
            vol = _simpson(
                lambda d, p=plane: jk.slice_ellipsoid_plane(
                    center, radii, rot, p, d
                ).area,
                c_off - support,
                c_off + support,
                120,
            )
            self.assertAlmostEqual(vol, expected_vol, places=6)

            d_off = 0.3 * support
            mid = jk.slice_ellipsoid_plane(center, radii, rot, plane, c_off + d_off)
            expected_center = tuple(
                center[i] + (d_off / h_sq) * qinv_n[i] for i in range(3)
            )
            for i in range(3):
                self.assertAlmostEqual(
                    mid.ellipse_center_3d[i], expected_center[i], places=12
                )
            self.assertAlmostEqual(
                _dot(mid.plane_normal, mid.ellipse_center_3d), c_off + d_off, places=12
            )
            self.assertAlmostEqual(
                _dot(mid.plane_normal, mid.major_axis_3d), 0.0, places=12
            )
            self.assertAlmostEqual(
                _dot(mid.plane_normal, mid.minor_axis_3d), 0.0, places=12
            )

    def test_extreme_radii_scaling_and_overflow_contract(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

        # Tiny radii: no ZeroDivisionError and no NaN.
        tiny_200 = jk.slice_ellipsoid_plane(
            (0.0, 0.0, 0.0), (1e-200, 1e-200, 1e-200), identity, "axial", 0.0
        )
        self.assertTrue(tiny_200.intersects)
        self.assertTrue(all(math.isfinite(x) for x in tiny_200.semi_axes))
        self.assertAlmostEqual(tiny_200.semi_axes[0] / 1e-200, 1.0, places=12)
        self.assertTrue(math.isfinite(tiny_200.area))

        tiny_160 = jk.slice_ellipsoid_plane(
            (0.0, 0.0, 0.0), (1e-160, 1e-160, 1e-160), identity, "axial", 0.0
        )
        self.assertTrue(tiny_160.intersects)
        self.assertAlmostEqual(tiny_160.semi_axes[0] / 1e-160, 1.0, places=12)
        self.assertTrue(math.isfinite(tiny_160.area))
        self.assertGreater(tiny_160.area, 0.0)

        # Giant radii where area = pi * r^2 overflows float64 -> ValueError.
        for huge in (1e155, 1e200):
            with self.assertRaises(ValueError):
                jk.slice_ellipsoid_plane(
                    (0.0, 0.0, 0.0), (huge, huge, huge), identity, "axial", 0.0
                )

        # Extreme aspect ratio causing underflow/overflow -> ValueError.
        with self.assertRaises(ValueError):
            jk.slice_ellipsoid_plane(
                (0.0, 0.0, 0.0), (1.0, 1e-320, 1.0), identity, "axial", 0.0
            )
        with self.assertRaises(ValueError):
            jk.ray_ellipsoid_chord_length(
                (0.0, 0.0, 0.0),
                (1.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
                (1e200, 1e-200, 1e200),
                identity,
            )
        with self.assertRaises(ValueError):
            jk.slice_ellipsoid_plane(
                (0.0, 0.0, 0.0), (1.0, 1e-200, 1.0), identity, "axial", 0.0
            )


class CylinderSlicingTests(unittest.TestCase):
    def test_perpendicular_circle_and_miss(self):
        c = jk.slice_cylinder_plane(
            (1.5, -2.0, 3.0), (0.0, 0.0, 1.0), 2.0, 10.0, "axial", 7.0
        )
        self.assertTrue(c.intersects)
        self.assertEqual(c.shape, "circle")
        self.assertEqual(c.semi_axes, (2.0, 2.0))
        self.assertAlmostEqual(c.width, 4.0, places=12)
        self.assertAlmostEqual(c.length, 4.0, places=12)
        self.assertAlmostEqual(c.area, math.pi * 4.0, places=12)
        self.assertEqual(c.center_3d, (1.5, -2.0, 7.0))

        m_low = jk.slice_cylinder_plane(
            (0.0, 0.0, 3.0), (0.0, 0.0, 1.0), 2.0, 10.0, "axial", 2.5
        )
        m_high = jk.slice_cylinder_plane(
            (0.0, 0.0, 3.0), (0.0, 0.0, 1.0), 2.0, 10.0, "axial", 13.5
        )
        self.assertFalse(m_low.intersects)
        self.assertEqual(m_low.shape, "none")
        self.assertFalse(m_high.intersects)
        self.assertEqual(m_high.area, 0.0)

    def test_parallel_rectangle_line_miss_and_giant_axis(self):
        rect = jk.slice_cylinder_plane(
            (1.0, -2.0, 3.0), (0.0, 0.0, 1.0), 5.0, 8.0, "sagittal", 4.0
        )
        self.assertTrue(rect.intersects)
        self.assertEqual(rect.shape, "rectangle")
        self.assertAlmostEqual(rect.width, 8.0, places=12)
        self.assertAlmostEqual(rect.length, 8.0, places=12)
        self.assertAlmostEqual(rect.area, 64.0, places=12)
        self.assertEqual(rect.center_3d, (4.0, -2.0, 7.0))

        line = jk.slice_cylinder_plane(
            (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 5.0, 8.0, "sagittal", 6.0
        )
        self.assertTrue(line.intersects)
        self.assertEqual(line.shape, "line")
        self.assertEqual(line.area, 0.0)

        miss = jk.slice_cylinder_plane(
            (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 5.0, 8.0, "sagittal", 6.2
        )
        self.assertFalse(miss.intersects)
        self.assertEqual(miss.shape, "none")

        giant_ax = jk.slice_cylinder_plane(
            (0.0, 0.0, 0.0), (1e200, 0.0, 0.0), 2.0, 6.0, "sagittal", 3.0
        )
        self.assertEqual(giant_ax.shape, "circle")
        self.assertAlmostEqual(giant_ax.area, math.pi * 4.0, places=12)

    def test_oblique_full_ellipse_miss_point_and_clipped_centroids(self):
        normal = (math.sin(math.radians(30.0)), 0.0, math.cos(math.radians(30.0)))
        sin_t = normal[0]
        cos_t = normal[2]
        r = 2.0
        h = 10.0
        base = (1.5, -2.0, 3.0)
        base_off = _dot(normal, base)

        full = jk.slice_cylinder_plane(
            base, (0.0, 0.0, 1.0), r, h, normal, base_off + 5.0 * cos_t
        )
        self.assertTrue(full.intersects)
        self.assertEqual(full.shape, "ellipse")
        self.assertAlmostEqual(full.semi_axes[0], r / cos_t, places=12)
        self.assertAlmostEqual(full.semi_axes[1], r, places=12)
        self.assertAlmostEqual(full.width, 2.0 * r, places=12)
        self.assertAlmostEqual(full.length, 2.0 * r / cos_t, places=12)
        self.assertAlmostEqual(full.area, math.pi * r * r / cos_t, places=12)
        self.assertAlmostEqual(full.center_3d[0], base[0], places=12)
        self.assertAlmostEqual(full.center_3d[1], base[1], places=12)
        self.assertAlmostEqual(full.center_3d[2], base[2] + 5.0, places=12)

        # Plane through base center cuts the x <= 0 half-disk: centroid x_bar = -4r/(3*pi).
        half = jk.slice_cylinder_plane(base, (0.0, 0.0, 1.0), r, h, normal, base_off)
        self.assertTrue(half.intersects)
        self.assertEqual(half.shape, "clipped_ellipse")
        self.assertAlmostEqual(half.width, 2.0 * r, places=12)
        self.assertAlmostEqual(half.length, 2.0 * r / cos_t, places=12)
        self.assertAlmostEqual(half.area, 0.5 * math.pi * r * r / cos_t, places=10)
        expected_x_bar = -4.0 * r / (3.0 * math.pi)
        expected_z_bar = (-sin_t * expected_x_bar) / cos_t
        self.assertAlmostEqual(half.center_3d[0], base[0] + expected_x_bar, places=10)
        self.assertAlmostEqual(half.center_3d[1], base[1], places=12)
        self.assertAlmostEqual(half.center_3d[2], base[2] + expected_z_bar, places=10)

        # Plane through top center cuts the x >= 0 half-disk: centroid x_bar = +4r/(3*pi).
        half_top = jk.slice_cylinder_plane(
            base, (0.0, 0.0, 1.0), r, h, normal, base_off + h * cos_t
        )
        self.assertTrue(half_top.intersects)
        self.assertEqual(half_top.shape, "clipped_ellipse")
        self.assertAlmostEqual(half_top.area, 0.5 * math.pi * r * r / cos_t, places=10)
        self.assertAlmostEqual(
            half_top.center_3d[0], base[0] - expected_x_bar, places=10
        )
        self.assertAlmostEqual(
            half_top.center_3d[2], base[2] + h - expected_z_bar, places=10
        )

        # Verify disk-strip exactness against numerical integration for double-cap clip.
        short_h = 0.6
        dbl = jk.slice_cylinder_plane(
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 1.0),
            r,
            short_h,
            normal,
            0.5 * short_h * cos_t,
        )
        self.assertEqual(dbl.shape, "clipped_ellipse")
        x_lim = min(r, 0.5 * short_h * cos_t / sin_t)
        expected_disk = _simpson(
            lambda x: 2.0 * math.sqrt(max(0.0, r * r - x * x)), -x_lim, x_lim, 400
        )
        self.assertAlmostEqual(dbl.area, expected_disk / cos_t, places=6)
        self.assertAlmostEqual(dbl.center_3d[0], 0.0, places=12)
        self.assertAlmostEqual(dbl.center_3d[2], 0.5 * short_h, places=12)

        # Single rim tangent point on bottom edge.
        pt_off = base_off - r * sin_t
        pt = jk.slice_cylinder_plane(base, (0.0, 0.0, 1.0), r, h, normal, pt_off)
        self.assertTrue(pt.intersects)
        self.assertEqual(pt.shape, "point")
        self.assertEqual(pt.area, 0.0)

        # Miss outside bottom edge.
        miss = jk.slice_cylinder_plane(base, (0.0, 0.0, 1.0), r, h, normal, pt_off - 0.2)
        self.assertFalse(miss.intersects)
        self.assertEqual(miss.shape, "none")

    def test_tiny_cylinders_use_scale_relative_tolerance(self):
        # r = 1e-13 central parallel cut must be classified as rectangle, not line.
        r_tiny = 1e-13
        rect = jk.slice_cylinder_plane(
            (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), r_tiny, 1e-12, "sagittal", 0.0
        )
        self.assertEqual(rect.shape, "rectangle")
        self.assertAlmostEqual(rect.width / r_tiny, 2.0, places=12)
        self.assertGreater(rect.area, 0.0)

        # r = 1e-7 oblique half-cut must be clipped_ellipse, not point.
        r_small = 1e-7
        normal = (math.sin(math.radians(30.0)), 0.0, math.cos(math.radians(30.0)))
        half = jk.slice_cylinder_plane(
            (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), r_small, 1.0, normal, 0.0
        )
        self.assertEqual(half.shape, "clipped_ellipse")
        expected_area = 0.5 * math.pi * r_small * r_small / normal[2]
        self.assertAlmostEqual(half.area / expected_area, 1.0, places=10)


class DRRRayGeometryTests(unittest.TestCase):
    def test_view_directions_grashey_35_and_giant_vector(self):
        ap = jk.resolve_drr_view("true_ap")
        lat = jk.resolve_drr_view("true_lateral")
        sy = jk.resolve_drr_view("scapular_y")
        grashey = math.radians(35.0)
        self.assertAlmostEqual(ap[0], math.sin(grashey), places=12)
        self.assertAlmostEqual(ap[1], -math.cos(grashey), places=12)
        self.assertAlmostEqual(ap[2], 0.0, places=12)
        self.assertEqual(lat, (1.0, 0.0, 0.0))
        self.assertAlmostEqual(sy[0], math.cos(grashey), places=12)
        self.assertAlmostEqual(sy[1], math.sin(grashey), places=12)
        self.assertAlmostEqual(sy[2], 0.0, places=12)
        self.assertAlmostEqual(_dot(ap, sy), 0.0, places=12)

        custom = jk.resolve_drr_view((3.0, 4.0, 0.0))
        self.assertAlmostEqual(custom[0], 0.6, places=12)
        self.assertAlmostEqual(custom[1], 0.8, places=12)

        giant = jk.resolve_drr_view((1e200, 1e200, 0.0))
        inv_s2 = 1.0 / math.sqrt(2.0)
        self.assertAlmostEqual(giant[0], inv_s2, places=12)
        self.assertAlmostEqual(giant[1], inv_s2, places=12)
        self.assertEqual(giant[2], 0.0)

        giant_n = jk.resolve_plane_normal((1e200, 0.0, 0.0))
        self.assertEqual(giant_n, (1.0, 0.0, 0.0))

    def test_ray_ellipsoid_diameter_z_scaling_tangent_and_miss(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        radii = (1.5, 2.5, 4.0)

        hx = jk.ray_ellipsoid_chord_length(
            (-10.0, 0.0, 0.0), (2.0, 0.0, 0.0), (0.0, 0.0, 0.0), radii, identity
        )
        self.assertTrue(hx.hit)
        self.assertFalse(hx.is_tangent)
        self.assertAlmostEqual(hx.chord_length, 3.0, places=12)
        self.assertAlmostEqual(hx.t_enter, 8.5, places=12)
        self.assertAlmostEqual(hx.t_exit, 11.5, places=12)

        # Off-center ray along +X with non-zero z offset tests o_local[2] / r[2].
        hz = jk.ray_ellipsoid_chord_length(
            (-5.0, 0.0, 2.4), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0), radii, identity
        )
        # (x / 1.5)^2 + (2.4 / 4.0)^2 = 1 -> |x| = 1.5 * 0.8 = 1.2 -> chord = 2.4.
        self.assertTrue(hz.hit)
        self.assertAlmostEqual(hz.t_enter, 3.8, places=12)
        self.assertAlmostEqual(hz.t_exit, 6.2, places=12)
        self.assertAlmostEqual(hz.chord_length, 2.4, places=12)

        # Ray origin at ellipsoid center still gives full chord diameter.
        hc = jk.ray_ellipsoid_chord_length(
            (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0), radii, identity
        )
        self.assertAlmostEqual(hc.chord_length, 5.0, places=12)

        # Rotation invariance of central chord length.
        rot = jk.euler_to_rotation_matrix((0.4, 0.9, -0.7), order="YXY")
        rotated_dir = tuple(rot[i][2] for i in range(3))
        hr = jk.ray_ellipsoid_chord_length(
            (1.0, -2.0, 3.0), rotated_dir, (1.0, -2.0, 3.0), radii, rot
        )
        self.assertAlmostEqual(hr.chord_length, 8.0, places=12)

        # Tangent ray and missing ray.
        ht = jk.ray_ellipsoid_chord_length(
            (0.0, 2.5, -5.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), radii, identity
        )
        self.assertTrue(ht.hit)
        self.assertTrue(ht.is_tangent)
        self.assertEqual(ht.chord_length, 0.0)

        hm = jk.ray_ellipsoid_chord_length(
            (0.0, 2.6, -5.0), (0.0, 0.0, 1.0), (0.0, 0.0, 0.0), radii, identity
        )
        self.assertFalse(hm.hit)
        self.assertFalse(hm.is_tangent)
        self.assertIsNone(hm.t_enter)
        self.assertIsNone(hm.t_exit)
        self.assertEqual(hm.chord_length, 0.0)

        # Extreme scales: no NaN at 1e-160 and no false tangency at 1e155.
        for scale in (1e-160, 1e155):
            hs = jk.ray_ellipsoid_chord_length(
                (0.0, 0.0, 0.0),
                (1.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
                (scale, scale, scale),
                identity,
            )
            self.assertTrue(hs.hit)
            self.assertFalse(hs.is_tangent)
            self.assertAlmostEqual(hs.chord_length / (2.0 * scale), 1.0, places=12)

    def test_drr_beer_lambert_all_views(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        bone = jk.AttenuatingEllipsoid((0.0, 0.0, 0.0), (2.0, 2.0, 2.0), identity, 0.3)
        muscle = jk.AttenuatingEllipsoid(
            (0.0, 0.0, 0.0), (4.0, 4.0, 4.0), identity, 0.1
        )

        for view in ("true_ap", "true_lateral", "scapular_y"):
            proj = jk.drr_projection_line_integral((0.0, 0.0, 0.0), view, (bone, muscle))
            expected_tau = 0.3 * 4.0 + 0.1 * 8.0
            self.assertAlmostEqual(proj.optical_depth, expected_tau, places=12)
            self.assertAlmostEqual(
                proj.transmission, math.exp(-expected_tau), places=12
            )
            self.assertEqual(len(proj.hits), 2)

        empty_proj = jk.drr_projection_line_integral((0.0, 0.0, 0.0), "true_ap", ())
        self.assertEqual(empty_proj.optical_depth, 0.0)
        self.assertEqual(empty_proj.transmission, 1.0)


class ValidationTests(unittest.TestCase):
    def test_scalar_and_vector_validation(self):
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        for bad_num in (
            True,
            False,
            "1",
            float("nan"),
            float("inf"),
            float("-inf"),
            10**400,
        ):
            with self.assertRaises(ValueError):
                jk.interpolate_periodic_angles(bad_num, 1.0, (0, 0, 0), (1, 1, 1))
        for bad_pos in (0.0, -1.0, float("nan")):
            with self.assertRaises(ValueError):
                jk.interpolate_periodic_angles(0.0, bad_pos, (0, 0, 0), (1, 1, 1))
        with self.assertRaises(ValueError):
            jk.interpolate_periodic_angles(1.0, 1e-320, (0, 0, 0), (1, 1, 1))
        with self.assertRaises(ValueError):
            jk.interpolate_periodic_angles(1e308, 1.0, (0, 0, 0), (1, 1, 1))
        with self.assertRaises(ValueError):
            jk.interpolate_periodic_angles(
                0.0, 1.0, (0, 0, 0), (1, 1, 1), waveform="triangle"
            )
        for bad_vec in ((1.0, 2.0), "abc", b"abc", None):
            with self.assertRaises(ValueError):
                jk.euler_to_rotation_matrix(bad_vec)
        with self.assertRaises(ValueError):
            jk.euler_to_rotation_matrix((0.0, 0.0, 0.0), order="ZYZ")
        with self.assertRaises(ValueError):
            jk.resolve_plane_normal("oblique")
        with self.assertRaises(ValueError):
            jk.resolve_plane_normal((0.0, 0.0, 0.0))
        with self.assertRaises(ValueError):
            jk.resolve_drr_view("lateral")
        with self.assertRaises(ValueError):
            jk.resolve_drr_view((0.0, 0.0, 0.0))
        with self.assertRaises(ValueError):
            jk.slice_ellipsoid_plane((0, 0, 0), (1, 0, 1), identity, "axial", 0.0)
        with self.assertRaises(ValueError):
            jk.ray_ellipsoid_chord_length(
                (0, 0, 0), (1, 0, 0), (0, 0, 0), (1, -1, 1), identity
            )

    def test_matrix_and_container_validation(self):
        with self.assertRaises(ValueError):
            jk.rotation_matrix_to_euler(((1, 0), (0, 1)))
        # Non-orthonormal matrix.
        with self.assertRaises(ValueError):
            jk.rotation_matrix_to_euler(
                ((2.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
            )
        # Reflection matrix (orthonormal, det = -1).
        with self.assertRaises(ValueError):
            jk.rotation_matrix_to_euler(
                ((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
            )
        with self.assertRaises(ValueError):
            jk.forward_kinematics_chain((0, 0, 0), None)
        with self.assertRaises(ValueError):
            jk.forward_kinematics_chain((0, 0, 0), ("not_a_link",))
        with self.assertRaises(ValueError):
            jk.forward_kinematics_chain(
                (0, 0, 0), (jk.KinematicsLink(" ", 1.0, (1, 0, 0), (0, 0, 0)),)
            )
        with self.assertRaises(ValueError):
            jk.drr_projection_line_integral((0, 0, 0), "true_ap", None)
        with self.assertRaises(ValueError):
            jk.drr_projection_line_integral((0, 0, 0), "true_ap", ("not_an_ellipsoid",))
        identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        with self.assertRaises(ValueError):
            jk.drr_projection_line_integral(
                (0, 0, 0),
                "true_ap",
                (jk.AttenuatingEllipsoid((0, 0, 0), (1, 1, 1), identity, -0.1),),
            )
        with self.assertRaises(ValueError):
            jk.drr_projection_line_integral(
                (0, 0, 0),
                "true_ap",
                (jk.AttenuatingEllipsoid((0, 0, 0), (1e200, 1e200, 1e200), identity, 1e200),),
            )


if __name__ == "__main__":
    unittest.main()
