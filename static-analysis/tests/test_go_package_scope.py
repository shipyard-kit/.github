import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('go_packages', Path(__file__).parents[1] / 'scripts/validate_go_packages.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class GoPackagesTest(unittest.TestCase):
    def test_default_and_scoped_patterns(self):
        self.assertEqual(module.packages('./...'), ['./...'])
        self.assertEqual(module.packages('./main ./linux_route'), ['./main', './linux_route'])

    def test_rejects_flags_shell_and_parent_paths(self):
        for value in ('', '-test', './main;touch /tmp/file', './main\n./other', './../secret', 'example.com/pkg', './main $(id)'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                module.packages(value)

if __name__ == '__main__':
    unittest.main()
