"""Regression test: cleanup_parallel skips linked/junctioned mcporter directories."""

from __future__ import annotations

from pathlib import Path

from ce_runner import tool_injector


def test_cleanup_parallel_skips_junctioned_mcporter_dir(
    tmp_path: Path, monkeypatch
) -> None:
    state_dir = tmp_path / "openclaw_state"
    state_dir.mkdir()
    config_path = state_dir / "openclaw.json"
    config_path.write_text('{"agents": {"list": []}, "mcp": {"servers": {}}}\n', encoding="utf-8")

    mcporter_dir = state_dir / "mcporter"
    mcporter_dir.mkdir()
    sentinel = mcporter_dir / "claw-eval-sentinel.json"
    sentinel.write_text('{"keep": true}\n', encoding="utf-8")

    real_is_path_link = tool_injector._is_path_link

    def _fake_is_path_link(path: Path, *, strict_errors: bool = False) -> bool:
        if path == mcporter_dir:
            return True
        return real_is_path_link(path, strict_errors=strict_errors)

    monkeypatch.setattr(tool_injector, "_is_path_link", _fake_is_path_link)

    injector = tool_injector.ToolInjector(config_path=str(config_path))
    injector.cleanup_parallel({"task_slots": {}}, skip_dirs=True)

    assert sentinel.exists(), "External sentinel file must not be deleted through a linked mcporter dir"
