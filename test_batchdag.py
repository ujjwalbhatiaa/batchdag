import io
from contextlib import redirect_stdout, redirect_stderr
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from batchdag import main, waves


class Tests(unittest.TestCase):
    def test_diamond(self):
        self.assertEqual(waves({'finish': ['y','x'], 'y': ['start'], 'x': ['start'], 'start': []}),
                         [['start'], ['x','y'], ['finish']])

    def test_empty(self):
        self.assertEqual(waves({}), [])

    def test_disconnected(self):
        self.assertEqual(waves({'c': ['a'], 'b': [], 'a': []}), [['a','b'], ['c']])

    def test_duplicate_dependency(self):
        self.assertEqual(waves({'b': ['a','a'], 'a': []}), [['a'], ['b']])

    def test_self_cycle(self):
        with self.assertRaisesRegex(ValueError, 'cycle detected; blocked tasks: a'):
            waves({'a': ['a']})

    def test_cycle_with_downstream(self):
        with self.assertRaisesRegex(ValueError, 'blocked tasks: a, b, c'):
            waves({'c': ['b'], 'a': ['b'], 'b': ['a'], 'unrelated': []})

    def test_unknown(self):
        with self.assertRaisesRegex(ValueError, 'unknown dependencies: missing'):
            waves({'a': ['missing']})

    def test_invalid(self):
        for payload in ([], {'a': 'b'}, {'a': [2]}, {' ': []}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                waves(payload)

    def test_cli_file(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / 'tasks.json'
            filename.write_text('{"α": []}', encoding='utf-8')
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(filename)]), 0)
            self.assertEqual(json.loads(out.getvalue()), [['α']])

    def test_cli_duplicate_key(self):
        with patch('sys.stdin', io.StringIO('{"x": [], "x": []}')), redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(['-']), 2)
        self.assertIn('duplicate task', err.getvalue())

    def test_does_not_mutate_input(self):
        original = {'test': ['build'], 'build': []}
        waves(original)
        self.assertEqual(original, {'test': ['build'], 'build': []})


if __name__ == '__main__':
    unittest.main()
