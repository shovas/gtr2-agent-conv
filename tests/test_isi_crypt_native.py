import random
import unittest

import isi_crypt
import isi_crypt_native


class NativeIsiCryptTests(unittest.TestCase):
    def test_native_matches_python_for_enctypes_skips_and_feedback_modes(self):
        rng = random.Random(0x28B7856A3A5996DA)
        for enctype in (0, 1):
            block_size = 64 if enctype == 0 else 128
            for skip in (0, 4):
                lengths = sorted({skip, skip + 1, skip + block_size - 1,
                                  skip + block_size, skip + block_size + 1,
                                  skip + block_size * 2 + 37})
                for size in lengths:
                    data = bytes(rng.randrange(256) for _ in range(size))
                    key = rng.getrandbits(64)
                    for encrypt in (False, True):
                        with self.subTest(enctype=enctype, skip=skip,
                                          size=size, encrypt=encrypt):
                            expected = isi_crypt.isi_crypt(
                                enctype, data, key, encrypt=encrypt, skip=skip)
                            actual = isi_crypt_native.isi_crypt(
                                enctype, data, key, encrypt=encrypt, skip=skip)
                            self.assertEqual(actual, expected)

    def test_native_encryption_round_trip_matches_python_decrypt(self):
        payload = bytes((i * 37 + 11) & 0xff for i in range(8193))
        encrypted = isi_crypt_native.isi_crypt(1, payload, 0xA119C01D72F33491,
                                               encrypt=True, skip=4)
        decrypted = isi_crypt_native.isi_crypt(1, encrypted, 0xA119C01D72F33491,
                                               encrypt=False, skip=4)
        self.assertEqual(decrypted, payload)

    def test_native_header_decrypt_matches_python_for_formula_truck(self):
        payload = b"GSC native adapter fixture\0" + bytes(range(256)) * 6
        encrypted = isi_crypt.encrypt_bytes(
            payload, skip=4,
            sign=0x28b7856a3a5996da,
            key=0x8420338A1CB573ED,
        )
        self.assertEqual(
            isi_crypt_native.decrypt_bytes(encrypted, skip=4),
            isi_crypt.decrypt_bytes(encrypted, skip=4),
        )

    def test_invalid_arguments_are_rejected(self):
        with self.assertRaises(ValueError):
            isi_crypt_native.isi_crypt(2, b"data", 1)
        with self.assertRaises(ValueError):
            isi_crypt_native.isi_crypt(1, b"data", 1, skip=-1)
        with self.assertRaises(ValueError):
            isi_crypt_native.isi_crypt(1, b"data", 1, skip=5)
        with self.assertRaises(ValueError):
            isi_crypt_native.isi_crypt(1, b"data", -1)


if __name__ == "__main__":
    unittest.main()
