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

"""Unit tests verifying _cleanup_old_traces() skips symlinked entries."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "run_integration_test.py"


def _load_mod():
    spec = importlib.util.spec_from_file_location("run_integration_cleanup_mod", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def test_cleanup_old_traces_skips_symlink_dirs(tmp_path: Path) -> None:
    mod = _load_mod()
    traces = tmp_path / "traces"
    traces.mkdir()
    old_real = traces / "run_old"
    new_real = traces / "run_new"
    sym_dir = traces / "run_sym"
    for d in (old_real, new_real, sym_dir):
        d.mkdir()
    os.utime(old_real, (1000, 1000))
    os.utime(sym_dir, (1500, 1500))
    os.utime(new_real, (2000, 2000))

    real_is_symlink = Path.is_symlink

    def fake_is_symlink(self: Path) -> bool:
        if self == sym_dir:
            return True
        return real_is_symlink(self)

    with (
        patch.object(mod, "TRACES_DIR", traces),
        patch.object(Path, "is_symlink", fake_is_symlink),
    ):
        mod._cleanup_old_traces(keep_latest=1)

    assert not old_real.exists()
    assert new_real.exists()
    assert sym_dir.exists()
