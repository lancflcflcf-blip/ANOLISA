"""Regression test: phase_grade refuses to write stderr through a symlinked err log."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from ce_runner import pipeline


def test_phase_grade_rejects_symlinked_err_log(tmp_path: Path, monkeypatch) -> None:
    trace_file = tmp_path / "T001_abc.jsonl"
    trace_file.write_text('{"type": "trace_start", "task_id": "T001"}\n', encoding="utf-8")
    task_yaml = tmp_path / "task.yaml"
    task_yaml.write_text("task_id: T001\n", encoding="utf-8")

    victim = tmp_path / "victim.txt"
    victim.write_text("DO_NOT_TRUNCATE", encoding="utf-8")
    err_log = tmp_path / "grader_T001_abc.err.log"

    try:
        os.symlink(victim, err_log)
    except OSError:
        err_log.write_text("placeholder", encoding="utf-8")
        real_is_symlink = Path.is_symlink
        monkeypatch.setattr(
            Path,
            "is_symlink",
            lambda self: True if self == err_log else real_is_symlink(self),
        )

    called = False

    def _forbid_run(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("subprocess.run should not be called")

    monkeypatch.setattr(pipeline.subprocess, "run", _forbid_run)

    with pytest.raises(OSError, match="symlink"):
        pipeline.phase_grade(str(trace_file), str(task_yaml), judge_config=None)

    assert not called
    assert victim.read_text(encoding="utf-8") == "DO_NOT_TRUNCATE"
