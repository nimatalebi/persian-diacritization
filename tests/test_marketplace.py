import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Marketplace(unittest.TestCase):
    def test_bundles(self):
        versions = set()
        for catalog, manifest in [
            (".agents/plugins", ".codex-plugin"),
            (".claude-plugin", ".claude-plugin"),
        ]:
            data = json.loads((ROOT / catalog / "marketplace.json").read_text("utf8"))
            self.assertEqual(data["name"], "nimatalebi-skills")
            entry, = data["plugins"]
            source = entry["source"]
            bundle = ROOT / (source if isinstance(source, str) else source["path"])
            plugin = json.loads((bundle / manifest / "plugin.json").read_text("utf8"))
            self.assertEqual(plugin["name"], entry["name"])
            self.assertEqual(entry["name"], "persian-diacritization")
            versions.add(plugin["version"])
            for path in [ROOT / "LICENSE", *(ROOT / "skills").rglob("*")]:
                if path.is_file() and "__pycache__" not in path.parts:
                    self.assertEqual(path.read_bytes(), (bundle / path.relative_to(ROOT)).read_bytes())
        self.assertEqual(len(versions), 1)
