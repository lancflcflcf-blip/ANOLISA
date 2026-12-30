"""Regression test: setup.sh ignores commented .qwenpaw/bin lines in ~/.bashrc."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SETUP_SH = (
    Path(__file__).resolve().parents[1]
    / "ai"
    / "install-qwenpaw"
    / "scripts"
    / "setup.sh"
)


class TestQwenPawCommentedBashrc(unittest.TestCase):
    def test_setup_uses_comment_ignoring_pattern(self) -> None:
        text = SETUP_SH.read_text(encoding="utf-8")
        self.assertIn(r"grep -Eq -- '^[[:space:]]*[^#[:space:]].*\.qwenpaw/bin'", text)

    @unittest.skipUnless(shutil.which("bash"), "bash is required")
    def test_pattern_ignores_comment_and_matches_active_export(self) -> None:
        cmd = r"grep -Eq -- '^[[:space:]]*[^#[:space:]].*\.qwenpaw/bin' .bashrc"
        with tempfile.TemporaryDirectory() as tmp:
            bashrc = Path(tmp) / ".bashrc"
            bashrc.write_text('# export PATH="$HOME/.qwenpaw/bin:$PATH"\n', encoding="utf-8", newline="\n")
            proc = subprocess.run(
                ["bash", "-c", cmd],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0)

            bashrc.write_text(
                '# old comment\nexport PATH="$HOME/.qwenpaw/bin:$PATH"\n',
                encoding="utf-8",
                newline="\n",
            )
            proc2 = subprocess.run(
                ["bash", "-c", cmd],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc2.returncode, 0)


if __name__ == "__main__":
    unittest.main()
