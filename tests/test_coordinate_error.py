"""Public ordered-coordinate error measurement, independent of frame generation."""
import math
import unittest

from pythlib.coordinate_frames import approximate_coordinates, coordinate_error, restore_coordinate_frame


class CoordinateErrorTests(unittest.TestCase):
    def test_exact_and_known_distances(self):
        points = [[0, 0, 0], [2, 3, 4]]
        self.assertEqual(coordinate_error(points, points, max_error=0),
                         {"max_distance": 0., "rms_distance": 0., "point_distances": [0., 0.]})
        result = coordinate_error(points, [[3, 4, 0], [2, 3, 4]], max_error=5)
        self.assertEqual(result["point_distances"], [5., 0.])
        self.assertEqual(result["max_distance"], 5.)
        self.assertAlmostEqual(result["rms_distance"], math.sqrt(25 / 2))

    def test_shared_kernel_for_restored_frame(self):
        points = [[0.002, 0.004, 0.007], [1.003, 2.004, 3.005]]
        frame = approximate_coordinates(points, step=.01, max_error=.01)
        restored = restore_coordinate_frame(frame["origin"], frame["basis"],
                                            frame["coefficients"], step=frame["step"])
        self.assertEqual(coordinate_error(points, restored, max_error=.01), frame["error"])

    def test_reject_mismatch_or_nonfinite(self):
        for left, right in (([], []), ([[1, 2]], [[1, 2, 3]]),
                            ([[1, 2], [3, 4]], [[1, 2]]),
                            ([[float("nan"), 1]], [[0, 1]]),
                            ([[0, 0]], [[float("inf"), 0]]),
                            ([[0]], [[0]])):
            with self.subTest(left=left, right=right), self.assertRaises(ValueError):
                coordinate_error(left, right)
        for limit in (-1, float("nan"), 0.5, True):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                coordinate_error([[0, 0]], [[1, 0]], max_error=limit)

    def test_large_finite_distances_do_not_square_overflow(self):
        result = coordinate_error([[0, 0], [0, 0]], [[1e200, 0], [0, 0]])
        self.assertTrue(math.isfinite(result["rms_distance"]))
        self.assertAlmostEqual(result["rms_distance"] / 1e200, math.sqrt(.5))


if __name__ == "__main__":
    unittest.main()
