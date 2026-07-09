import json
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
