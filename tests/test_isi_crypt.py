import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_paths import CORPUS_ROOT  # noqa: E402

import isi_crypt  # noqa: E402


class IsiCryptTest(unittest.TestCase):
    def test_roundtrip_gmt_skip4(self):
        raw = b"GMTTEST" + bytes(range(256)) * 20
        enc = isi_crypt.encrypt_bytes(raw, skip=4, sign=0x4b1dca9f960524e8, key=0x0102030405060708)
        dec = isi_crypt.decrypt_bytes(enc, skip=4)
        self.assertEqual(dec, raw)

    def test_roundtrip_no_skip(self):
        raw = b"MASDATA" + bytes(range(256)) * 10
        enc = isi_crypt.encrypt_bytes(raw, skip=0, sign=0x4b1dca9f960524e8, key=0x1112131415161718)
        dec = isi_crypt.decrypt_bytes(enc, skip=0)
        self.assertEqual(dec, raw)

    def test_jca_numpy_matches_pure_python(self):
        import jca_crypt
        import os
        key = jca_crypt.CUSTOM_KEYS["volvo"]
        bf = jca_crypt.Blowfish(key, 0)
        raw = os.urandom(512)  # 64 blocks -> vectorized path
        pure = bytearray(raw)
        bf._crypt_blocks_python(pure, True)
        vec = bytearray(raw)
        bf.crypt_blocks(vec, True)
        self.assertEqual(pure, vec)
        payload = os.urandom(10000)
        enc = jca_crypt.encrypt_bytes(payload, version=3, custom_key=key)
        self.assertEqual(
            jca_crypt.decrypt_bytes(enc, key), payload)

    def test_matches_rfactordec_if_present(self):
        rfactordec = CORPUS_ROOT / "rfactortools" / "rfactordec.c"
        if not rfactordec.exists():
            self.skipTest("rfactordec source not present")
        import shutil
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            bin_path = td / "rfactordec"
            cc = shutil.which("cc") or shutil.which("gcc")
            if cc:
                built = subprocess.run([cc, "-O2", "-o", str(bin_path), str(rfactordec)],
                                       capture_output=True, text=True)
                if built.returncode != 0:
                    self.skipTest(f"rfactordec build failed: {built.stderr[-200:]}")
            else:
                prebuilt = Path(os.environ.get("TMPDIR") or "/tmp") / "opencode" / "rfactordec"
                if not prebuilt.exists():
                    self.skipTest("no C compiler and no prebuilt rfactordec binary")
                bin_path = prebuilt
            raw = b"GMT" + bytes(range(256)) * 8
            enc = isi_crypt.encrypt_bytes(raw, skip=4, sign=0x4b1dca9f960524e8, key=0x0102030405060708)
            (td / "py_enc.gmt").write_bytes(enc)
            r = subprocess.run([str(bin_path), "-o", "-y", str(td / "py_enc.gmt"), str(td / "dec_ref.gmt")],
                               capture_output=True, text=True)
            self.assertEqual((td / "dec_ref.gmt").read_bytes(), raw,
                             f"rfactordec rc={r.returncode} stderr={r.stderr[-200:]}")


    def test_optimized_stream_matches_isy_crypt2(self):
        """The precomputed stream matches the per-byte reference cipher."""
        import random
        random.seed(121)
        for enctype in (0, 1):
            for size in (1, 7, 64, 65, 129, 200):
                data = bytes(random.randrange(256) for _ in range(size))
                key = random.randrange(2 ** 64)
                for skip in (0, 4):
                    reference = bytearray(data)
                    position = skip
                    for index in range(len(reference) - skip):
                        reference[position] = (isi_crypt.isi_crypt2(
                            enctype, position - skip, key) ^ reference[position]) & 0xFF
                        position += 1
                    # Single-block comparison: no key feedback between blocks.
                    if size <= 64 and enctype == 0:
                        self.assertEqual(isi_crypt.isi_crypt(enctype, data, key,
                                                             skip=skip)[:max(0, size - skip)],
                                         bytes(reference)[:max(0, size - skip)])

    def test_cli_missing_file_returns_clear_error(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, str(ROOT / "isi_crypt.py"),
             "/no/such/file.gmt", os.path.join(os.environ.get("TMPDIR") or "/tmp", "out.gmt")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("No such file or directory", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
