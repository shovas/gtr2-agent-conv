"""CLI tests for explicit source-VFS overlays."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import vehicle_to_gtr2


class VehicleToGtr2CliTest(unittest.TestCase):
    def test_cli_reads_and_forwards_relative_source_overlays(self):
        with tempfile.TemporaryDirectory() as tmp:
            source_file = Path(tmp) / "shared.gen"
            source_file.write_bytes(b"GEN payload")
            with mock.patch.object(vehicle_to_gtr2, "convert_car",
                                   return_value={"meshes": 2, "failed_meshes": [],
                                                 "archive_members": 3, "textures": 1}) as convert, \
                    mock.patch.object(vehicle_to_gtr2, "validate_output",
                                      return_value={"ok": True, "errors": []}) as validate:
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    code = vehicle_to_gtr2.main([
                        "source", "target", "--source-overlay",
                        f"Chevy\\chevy.gen={source_file}"])
            self.assertEqual(code, 0)
            kwargs = convert.call_args.kwargs
            self.assertEqual(kwargs["source_overlays"], {
                Path("Chevy/chevy.gen"): b"GEN payload"})
            validate.assert_called_once_with("target")
            self.assertIn("validation_ok=True", output.getvalue())

    def test_rejects_parent_traversal_before_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            source_file = Path(tmp) / "shared.gen"
            source_file.write_bytes(b"GEN payload")
            output = io.StringIO()
            with mock.patch.object(vehicle_to_gtr2, "convert_car") as convert, \
                    contextlib.redirect_stderr(output):
                code = vehicle_to_gtr2.main([
                    "source", "target", "--source-overlay",
                    f"../chevy.gen={source_file}"])
            self.assertEqual(code, 2)
            convert.assert_not_called()
            self.assertIn("safe relative path", output.getvalue())

    def test_rejects_windows_absolute_overlay_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            source_file = Path(tmp) / "shared.gen"
            source_file.write_bytes(b"GEN payload")
            output = io.StringIO()
            with mock.patch.object(vehicle_to_gtr2, "convert_car") as convert, \
                    contextlib.redirect_stderr(output):
                code = vehicle_to_gtr2.main([
                    "source", "target", "--source-overlay",
                    f"C:\\absolute\\chevy.gen={source_file}"])
            self.assertEqual(code, 2)
            convert.assert_not_called()
            self.assertIn("safe relative path", output.getvalue())


if __name__ == "__main__":
    unittest.main()
