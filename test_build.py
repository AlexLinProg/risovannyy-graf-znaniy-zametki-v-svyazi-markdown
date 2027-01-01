import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from build import render
from notes import analyze


class Export(unittest.TestCase):
    def test_script_escaping(self):
        data = analyze({"x.md": "[[</script><script>alert(1)</script>]]"})
        page = render(data)
        self.assertEqual(page.count("</script>"), 1)
        payload = page.split("const data=", 1)[1].split(";\n", 1)[0]
        self.assertEqual(json.loads(payload)["missing"], data["missing"])

    def test_empty_and_overwrite(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "test.html"
            cmd = [sys.executable, "build.py", folder, "-o", str(output)]
            subprocess.run(cmd, check=True, capture_output=True, timeout=5)
            self.assertIn('"nodes": []', output.read_text(encoding="utf8"))
            output.write_text("original")
            result = subprocess.run(cmd, capture_output=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(), "original")
