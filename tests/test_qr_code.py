"""QR module matrix: version choice, function patterns, and fixed symbol digests."""
import hashlib
import json
import unittest

from pythlib.qr_code import encode_qr


def _digest(modules):
    blob = json.dumps(modules, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


class QrCodeTests(unittest.TestCase):
    def test_version_grows_with_the_payload_and_finders_are_dark_rings(self):
        small = encode_qr("Aoi")
        self.assertEqual(small["version"], 1)
        self.assertEqual(small["ecc"], "M")
        self.assertEqual(small["size"], 21)
        self.assertEqual(len(small["modules"]), 21)
        self.assertEqual(small["modules"][13][8], 1)
        for row, col in ((0, 0), (0, 14), (14, 0)):
            self.assertEqual(small["modules"][row][col], 1)
            self.assertEqual(small["modules"][row + 1][col + 1], 0)
            self.assertEqual(small["modules"][row + 3][col + 3], 1)
        longer = encode_qr("https://example.com/portfolio")
        self.assertGreaterEqual(longer["version"], 2)
        self.assertEqual(longer["size"], 17 + 4 * longer["version"])
        self.assertTrue(all(bit in (0, 1) for row in longer["modules"] for bit in row))

    def test_utf8_and_version_seven_keep_alignment_on_the_timing_line(self):
        japanese = encode_qr("日本語", ecc="H")
        self.assertEqual(japanese["version"], 2)
        self.assertEqual(japanese["size"], 25)
        seven = encode_qr("A" * 107)
        self.assertEqual(seven["version"], 7)
        self.assertEqual(seven["size"], 45)
        alignment = [seven["modules"][row][20:25] for row in range(4, 9)]
        self.assertEqual(alignment, [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 1, 0, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ])
        ten = encode_qr("A" * 213)
        self.assertEqual(ten["version"], 10)
        self.assertEqual(ten["size"], 57)

    def test_symbol_digests_stay_fixed(self):
        expected = {
            ("Aoi", "M"): "081a194a73619383d9e6c3b9fa7ccdd158d50af29f92f32f36abec9e84d50ea1",
            ("日本語", "H"): "d76004af068330328e95381c3b197560fcba57f27fdbf61e809435e9638794d6",
            ("A" * 107, "M"): "7c5c079d91df1bb464b82efe2cc054a0c6d57052d3a9169e179dc0799c52dee6",
            ("A" * 213, "M"): "be4bbfda472e1e775bc5e891834e0081713664df9ac691e8abeebbd6fc593200",
            ("https://example.com/portfolio", "L"): "59731e27e69aca00891ab76af82e48f5310218c10699b29411647b20471c773c",
        }
        for (text, ecc), digest in expected.items():
            self.assertEqual(_digest(encode_qr(text, ecc=ecc)["modules"]), digest)

    def test_rejects_bad_ecc_and_oversized_payload(self):
        with self.assertRaises(ValueError):
            encode_qr("Aoi", ecc="Z")
        with self.assertRaises(ValueError):
            encode_qr(b"Aoi")
        with self.assertRaises(ValueError):
            encode_qr("A" * 214, ecc="M")
        with self.assertRaises(ValueError):
            encode_qr("A" * 120, ecc="H")


if __name__ == "__main__":
    unittest.main()
