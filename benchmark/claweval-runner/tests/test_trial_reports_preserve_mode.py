"""Regression test: write_report_atomically preserves existing file permissions."""

from __future__ import annotations

import os
import stat
from pathlib import Path

import generate_trial_reports as gtr


def test_write_report_atomically_preserves_existing_mode(
    tmp_path: Path, monkeypatch
) -> None:
    report_path = tmp_path / "report.json"
    report_path.write_text('{"old": true}\n', encoding="utf-8")
    expected_mode = stat.S_IMODE(os.lstat(report_path).st_mode)

    chmod_calls: list[tuple[str, int]] = []
    real_chmod = os.chmod

    def _spy_chmod(path, mode):
        chmod_calls.append((str(path), mode))
        return real_chmod(path, mode)

    monkeypatch.setattr(gtr.os, "chmod", _spy_chmod)
    gtr.write_report_atomically({"new": True}, report_path)

    assert len(chmod_calls) == 1
    assert chmod_calls[0][1] == expected_mode
    assert '"new": true' in report_path.read_text(encoding="utf-8")
