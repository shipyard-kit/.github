import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("dcl_reports", Path(__file__).parents[1] / "scripts/merge_dart_linter_reports.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class DartLinterReportsTest(unittest.TestCase):
    def test_valid_reports_and_empty_unused(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, u = Path(tmp) / "analyze", Path(tmp) / "unused"
            a.write_text(json.dumps({"formatVersion": 2, "records": [{"path": "lib/a.dart", "issues": []}]}))
            u.write_text(json.dumps({"formatVersion": 2, "unusedFiles": [{"path": "lib/b.dart"}]}))
            result = mod.merge(a, u, "app")
            self.assertEqual(result["records"][0]["path"], "app/lib/a.dart")
            self.assertEqual(result["unusedFiles"][0]["path"], "app/lib/b.dart")
            u.write_text("")
            self.assertEqual(mod.merge(a, u, ".")["unusedFiles"], [])

    def test_bad_reports_do_not_become_successful_empty_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, u = Path(tmp) / "analyze", Path(tmp) / "unused"
            u.write_text("")
            for value in ("", "bad output", "{}", '{"formatVersion":2,"records":{}}'):
                a.write_text(value)
                with self.subTest(value=value), self.assertRaises(ValueError):
                    mod.merge(a, u, ".")
            a.write_text('{"formatVersion":2,"records":[]}')
            for value in ("garbage", '{}', '{"formatVersion":2,"unusedFiles":null}'):
                u.write_text(value)
                with self.subTest(value=value), self.assertRaises(ValueError):
                    mod.merge(a, u, ".")

if __name__ == "__main__":
    unittest.main()
