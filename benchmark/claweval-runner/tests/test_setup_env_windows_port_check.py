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

"""Unit test verifying Windows port check does not set SO_REUSEADDR."""

from __future__ import annotations

import socket
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "setup_env.py"


def test_windows_port_probe_does_not_enable_reuseaddr() -> None:
    # Bind an ephemeral port on loopback, then verify binding without SO_REUSEADDR fails.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        port = listener.getsockname()[1]

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("127.0.0.1", port))
                bound = True
            except OSError:
                bound = False
        assert bound is False

    src = SCRIPT_PATH.read_text(encoding="utf-8")
    assert 'if os.name != "nt":\n                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)' in src
