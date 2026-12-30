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

"""Unit tests verifying _resolve_default_output_dir() handles missing HOME."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import test_crawl_docs as support


class CrawlDocsMissingHomeTests(unittest.TestCase):
    def test_resolve_default_output_dir_falls_back_when_home_raises(self) -> None:
        crawl_docs = support._load_crawl_docs()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script_dir = root / "skill" / "scripts"
            script_dir.mkdir(parents=True)
            missing_static = root / "missing_static"
            with patch.object(Path, "home", side_effect=RuntimeError("Could not determine home directory.")):
                out = crawl_docs._resolve_default_output_dir(
                    static_dir=missing_static,
                    script_dir=script_dir,
                )
        self.assertEqual(out, script_dir.parent / "reference")


if __name__ == "__main__":
    unittest.main()
