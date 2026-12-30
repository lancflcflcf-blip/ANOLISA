"""Regression test: zero efficiency_turns still adds excluded assistant turns."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace


def _load_grader_runner(monkeypatch):
    stubs: dict[str, ModuleType] = {}
    for name in (
        "claw_eval",
        "claw_eval.graders",
        "claw_eval.graders.registry",
        "claw_eval.graders.llm_judge",
        "claw_eval.graders.base",
        "claw_eval.models",
        "claw_eval.models.scoring",
        "claw_eval.models.task",
        "claw_eval.trace",
        "claw_eval.trace.reader",
    ):
        m = ModuleType(name)
        m.__path__ = []
        stubs[name] = m

    def _fake_load_trace(path):
        start = SimpleNamespace(task_id="T001", trace_id="tr-1")
        messages = [
            {"role": "user", "content": [{"type": "text", "text": "hi"}]},
            {"role": "assistant", "content": [{"type": "text", "text": "draft"}], "stopReason": "aborted"},
            {"role": "assistant", "content": [{"type": "text", "text": "done"}]},
        ]
        end = SimpleNamespace(total_turns=2, final_text="done", wall_time_s=1.0, failure_modes=[])
        return start, messages, [], [], end, {}

    class _FakeTaskDef:
        def __init__(self, task_id="T001"):
            self.task_id = task_id
            self.prompt = SimpleNamespace(text="hi")
            self.tools = []
            self.scoring = SimpleNamespace(primary_dimensions=[])
            self.env_snapshot_commands = []
            self.sandbox = None
            self.grader = None

        @classmethod
        def from_yaml(cls, path):
            return cls()

    stubs["claw_eval.graders.registry"].get_grader = lambda *a, **kw: None
    stubs["claw_eval.graders.llm_judge"].LLMJudge = object
    stubs["claw_eval.graders.base"].AbstractGrader = object
    stubs["claw_eval.models.scoring"].compute_task_score = lambda s: 1.0
    stubs["claw_eval.models.scoring"].is_pass = lambda score: True
    stubs["claw_eval.models.task"].TaskDefinition = _FakeTaskDef
    stubs["claw_eval.trace.reader"].load_trace = _fake_load_trace
    for name, mod in stubs.items():
        monkeypatch.setitem(sys.modules, name, mod)

    src = Path(__file__).resolve().parents[1] / "src" / "ce_runner" / "grader_runner.py"
    spec = importlib.util.spec_from_file_location("_test_grader_runner_zero", src)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_grade_trace_adds_excluded_turns_when_efficiency_turns_is_zero(
    tmp_path: Path, monkeypatch
) -> None:
    grader_runner = _load_grader_runner(monkeypatch)
    trace_file = tmp_path / "T001_abc.jsonl"
    trace_file.write_text('{"type": "trace_start", "task_id": "T001", "trace_id": "tr-1"}\n{"type": "trace_end", "total_turns": 2}\n', encoding="utf-8")

    task_yaml = tmp_path / "task.yaml"
    task_yaml.write_text("task_id: T001\nprompt: hi\n", encoding="utf-8")

    class _FakeScores:
        completion = 1.0
        robustness = 1.0
        communication = 1.0
        safety = 1.0
        efficiency_turns = 0
        efficiency_tokens = 0
        efficiency_wall_time_s = 1.0

        def model_dump(self):
            return {
                "completion": self.completion,
                "robustness": self.robustness,
                "communication": self.communication,
                "safety": self.safety,
                "efficiency_turns": self.efficiency_turns,
            }

    fake_scores = _FakeScores()

    class _FakeGrader:
        def grade(self, messages, dispatches, task, audit_data=None, judge=None, **kwargs):
            return fake_scores

    monkeypatch.setattr(grader_runner, "get_grader", lambda *a, **kw: _FakeGrader())
    monkeypatch.setattr(grader_runner, "compute_task_score", lambda s: 1.0)
    monkeypatch.setattr(grader_runner, "is_pass", lambda score: True)
    monkeypatch.setattr(grader_runner, "_grading_messages", lambda msgs, *a, **kw: msgs[:-1])

    result = grader_runner.grade_trace(str(trace_file), str(task_yaml), judge_config=None)
    assert fake_scores.efficiency_turns == 1
    written = [json.loads(line) for line in trace_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    grading_events = [e for e in written if e.get("type") == "grading_result"]
    assert grading_events and grading_events[-1]["scores"]["efficiency_turns"] == 1
