# Copyright 2026 Alibaba Cloud
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Unit tests for base64 validation in sandbox.save_env_snapshot()."""

from __future__ import annotations

import base64
from pathlib import Path

from ce_runner.sandbox import save_env_snapshot


def test_save_env_snapshot_rejects_invalid_base64_and_warns(tmp_path: Path, capsys) -> None:
    trace = tmp_path / "T001.jsonl"
    trace.write_text("{}\n", encoding="utf-8")
    snapshot = {
        "file:/workspace/bad.bin": {"encoding": "base64", "content": "!!!not-base64!!!"},
        "file:/workspace/good.bin": {
            "encoding": "base64",
            "content": base64.b64encode(b"hello").decode("ascii"),
        },
    }
    json_path = Path(save_env_snapshot(snapshot, str(trace), "T001"))
    snap_dir = json_path.parent
    assert not (snap_dir / "bad.bin").exists()
    assert (snap_dir / "good.bin").read_bytes() == b"hello"
    assert "[WARNING] Failed to save snapshot file bad.bin" in capsys.readouterr().out
