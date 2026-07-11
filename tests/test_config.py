import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from think_with_mcps.config import load_config


class ConfigTests(unittest.TestCase):
    def test_load_config_reads_servers_and_keys(self) -> None:
        payload = {
            "mcp_servers": [{"name": "demo", "transport": "http", "url": "https://mcp.example"}],
            "api_keys": {"serpapi": "abc"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text(json.dumps(payload), encoding="utf-8")

            config = load_config(config_path)

        self.assertEqual(config.mcp_servers[0].name, "demo")
        self.assertEqual(config.api_keys["serpapi"], "abc")

    def test_load_config_expands_env_variables(self) -> None:
        payload = {
            "web": {"provider": "${TWM_PROVIDER}"},
            "api_keys": {"serpapi": "${TWM_SERPAPI_KEY}"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text(json.dumps(payload), encoding="utf-8")
            with patch.dict(
                "os.environ",
                {"TWM_PROVIDER": "duckduckgo", "TWM_SERPAPI_KEY": "key-123"},
                clear=False,
            ):
                config = load_config(config_path)

        self.assertEqual(config.web["provider"], "duckduckgo")
        self.assertEqual(config.api_keys["serpapi"], "key-123")


if __name__ == "__main__":
    unittest.main()
