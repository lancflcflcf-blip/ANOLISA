"""Regression test: create_venv strips PIP_* overrides so ensurepip stays isolated."""

from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SETUP_ENV = (
    Path(__file__).resolve().parents[1]
    / "others"
    / "anolisa-guide"
    / "scripts"
    / "setup_env.py"
)


def _load_setup_env():
    spec = importlib.util.spec_from_file_location("_test_guide_setup_env_create_venv", SETUP_ENV)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestCreateVenvPipIsolation(unittest.TestCase):
    def test_create_venv_strips_pip_overrides_for_ensurepip(self) -> None:
        setup_env = _load_setup_env()
        captured_env: dict[str, str] = {}

        def _fake_run(cmd, **kwargs):
            captured_env.update(kwargs.get("env") or {})
            return mock.Mock(returncode=0)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with (
                mock.patch.object(setup_env, "VENV_DIR", root / ".venv"),
                mock.patch.object(setup_env, "CACHE_DIR", root / "cache"),
                mock.patch.object(setup_env, "USER_CACHE_DIR", root / "user_cache"),
                mock.patch.dict(
                    os.environ,
                    {
                        "PIP_USER": "1",
                        "PIP_TARGET": str(root / "bad_target"),
                        "PIP_PREFIX": str(root / "bad_prefix"),
                        "PIP_INDEX_URL": "https://mirror.example/simple",
                    },
                    clear=False,
                ),
                mock.patch.object(setup_env.subprocess, "run", side_effect=_fake_run),
            ):
                self.assertTrue(setup_env.create_venv())

        self.assertNotIn("PIP_USER", captured_env)
        self.assertNotIn("PIP_TARGET", captured_env)
        self.assertNotIn("PIP_PREFIX", captured_env)
        self.assertEqual(captured_env.get("PIP_INDEX_URL"), "https://mirror.example/simple")


if __name__ == "__main__":
    unittest.main()
