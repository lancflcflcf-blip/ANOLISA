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

"""Unit tests for OpenAI client timeout in scripts/analyze.py."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "analyze.py"


def _load_mod(fake_openai_cls):
    fake_openai = types.ModuleType("openai")
    fake_openai.OpenAI = fake_openai_cls  # type: ignore[attr-defined]
    with patch.dict(sys.modules, {"openai": fake_openai}):
        spec = importlib.util.spec_from_file_location("analyze_timeout_mod", SCRIPT_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        return mod


def test_llm_classify_failure_passes_timeout_to_openai() -> None:
    captured: dict[str, object] = {}

    class FakeOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)
            resp = MagicMock()
            resp.choices = [
                MagicMock(
                    message=MagicMock(
                        content='{"category": "other", "key_reason_zh": "测试原因"}'
                    )
                )
            ]
            self.chat = MagicMock()
            self.chat.completions.create.return_value = resp

    mod = _load_mod(FakeOpenAI)
    res = mod.llm_classify_failure(
        {"task_id": "T001"},
        {"task_score": 0.0, "scores": {}},
        {"wall_time_s": 1, "total_turns": 1},
        "sk-test",
        "https://api.example.com/v1",
        "m1",
        timeout=25.0,
    )
    assert res["category"] == "other"
    assert captured["timeout"] == 25.0
