"""Regression test: validate_task_id rejects Windows reserved device names and trailing dots."""

from __future__ import annotations

import pytest

from ce_runner._common import validate_task_id


@pytest.mark.parametrize(
    "bad_id",
    ["CON", "con", "NUL", "aux.yaml", "COM1", "lpt9.txt", "T001."],
)
def test_validate_task_id_rejects_windows_reserved_and_trailing_dot(bad_id: str) -> None:
    with pytest.raises(ValueError, match="Invalid task_id"):
        validate_task_id(bad_id)


def test_validate_task_id_accepts_normal_ids() -> None:
    assert validate_task_id("T001") == "T001"
    assert validate_task_id("M042_v2.1") == "M042_v2.1"
