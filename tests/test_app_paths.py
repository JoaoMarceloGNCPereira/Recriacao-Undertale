"""Verificações offline dos caminhos usados no código e no futuro executável."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app_paths


class AppPathsTests(unittest.TestCase):
    def test_source_config_beside_project(self):
        with patch.object(sys, "frozen", False, create=True):
            self.assertEqual(
                app_paths.config_path(".env"),
                Path(app_paths.__file__).resolve().parent / ".env",
            )

    def test_frozen_config_beside_executable(self):
        with tempfile.TemporaryDirectory() as folder:
            executable = str(Path(folder) / "game.exe")
            with (
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "executable", executable),
            ):
                self.assertEqual(
                    app_paths.config_path(".env"), Path(folder).resolve() / ".env"
                )

    def test_font_independent_of_working_directory(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as folder:
            try:
                os.chdir(folder)
                self.assertTrue(app_paths.resource_path("determination.ttf").is_file())
            finally:
                os.chdir(previous)

    def test_mac_config_outside_app_bundle(self):
        with tempfile.TemporaryDirectory() as folder:
            executable = Path(folder) / "AncientTales.app/Contents/MacOS/AncientTales"
            with (
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "platform", "darwin"),
                patch.object(sys, "executable", str(executable)),
            ):
                self.assertEqual(
                    app_paths.config_path(".env"), Path(folder).resolve() / ".env"
                )

    def test_mac_command_line_config_beside_executable(self):
        with tempfile.TemporaryDirectory() as folder:
            executable = Path(folder) / "AncientTales"
            with (
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "platform", "darwin"),
                patch.object(sys, "executable", str(executable)),
            ):
                self.assertEqual(
                    app_paths.config_path(".env"), Path(folder).resolve() / ".env"
                )


if __name__ == "__main__":
    unittest.main()
