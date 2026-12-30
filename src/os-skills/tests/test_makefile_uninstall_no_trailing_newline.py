"""Regression test: Makefile uninstall validates and removes final receipt entry without trailing newline."""

from __future__ import annotations

import unittest
from pathlib import Path

MAKEFILE = Path(__file__).resolve().parents[1] / "Makefile"


class TestMakefileUninstallLastLine(unittest.TestCase):
    def test_uninstall_read_loops_handle_missing_trailing_newline(self) -> None:
        text = MAKEFILE.read_text(encoding="utf-8")
        uninstall_section = text.split("uninstall:", 1)[1].split("clean:", 1)[0]
        self.assertEqual(
            uninstall_section.count('while IFS= read -r skill_name || [ -n "$$skill_name" ]; do'),
            2,
        )


if __name__ == "__main__":
    unittest.main()
