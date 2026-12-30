"""Regression test: configure_openclaw merges allowedMimes without dropping user entries."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import configure_openclaw


def test_configure_openclaw_preserves_custom_allowed_mimes(
    tmp_path: Path, monkeypatch
) -> None:
    cfg_path = tmp_path / "openclaw.json"
    cfg_path.write_text(
        json.dumps(
            {
                "gateway": {
                    "http": {
                        "endpoints": {
                            "chatCompletions": {
                                "images": {
                                    "allowedMimes": ["image/svg+xml", "image/jpeg"],
                                }
                            }
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(sys, "argv", ["configure_openclaw.py", "--config", str(cfg_path)])
    configure_openclaw.main()

    updated = json.loads(cfg_path.read_text(encoding="utf-8"))
    mimes = updated["gateway"]["http"]["endpoints"]["chatCompletions"]["images"]["allowedMimes"]
    assert "image/svg+xml" in mimes
    for required in configure_openclaw._ALLOWED_IMAGE_MIMES:
        assert required in mimes
    assert len(mimes) == len(set(mimes))
