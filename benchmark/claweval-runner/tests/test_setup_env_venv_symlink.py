"""Regression test: _setup_claw_eval_venv refuses symlinked/junctioned venv paths."""

from __future__ import annotations

from pathlib import Path

import pytest

import setup_env


def test_setup_claw_eval_venv_rejects_linked_venv_dir(
    tmp_path: Path, monkeypatch
) -> None:
    claw_eval_dir = tmp_path / "claw-eval"
    claw_eval_dir.mkdir()
    venv_dir = claw_eval_dir / ".venv"
    venv_dir.mkdir()

    monkeypatch.setattr(setup_env, "CLAW_EVAL_DIR", claw_eval_dir)

    real_is_symlink = Path.is_symlink
    monkeypatch.setattr(
        Path,
        "is_symlink",
        lambda self: True if self == venv_dir else real_is_symlink(self),
    )

    called = False

    def _forbid_run(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("setup_env.run should not be invoked")

    monkeypatch.setattr(setup_env, "run", _forbid_run)

    with pytest.raises(RuntimeError, match="linked claw-eval venv"):
        setup_env._setup_claw_eval_venv(tmp_path / "reqs.txt", tmp_path / "sb.txt")

    assert not called
