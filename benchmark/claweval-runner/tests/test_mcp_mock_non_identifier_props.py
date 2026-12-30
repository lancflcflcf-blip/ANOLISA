"""Regression test: build_tool_handler supports non-identifier JSON Schema property names."""

from __future__ import annotations

import asyncio

from ce_runner.mcp_mock_services import build_tool_handler


def test_build_tool_handler_handles_hyphen_and_keyword_property_names() -> None:
    captured: list[tuple[str, dict]] = []

    async def _fake_call(tool_name: str, **kwargs):
        captured.append((tool_name, kwargs))
        return "ok"

    handler = build_tool_handler(
        _fake_call,
        "send_msg",
        {
            "x-api-key": {"type": "string"},
            "from": {"type": "string"},
            "opt-flag": {"type": "boolean"},
        },
        ["x-api-key", "from"],
    )

    result = asyncio.run(handler(x_api_key="secret", arg_from="alice", opt_flag=None))
    assert result == "ok"
    assert captured == [("send_msg", {"x-api-key": "secret", "from": "alice"})]
