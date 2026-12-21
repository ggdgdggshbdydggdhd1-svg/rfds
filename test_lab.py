"""Compare the browser's recommendation with P08 across a fixed grid."""
import itertools
import json
from pathlib import Path
import subprocess
import unittest

from demo import decide


class DecisionLab(unittest.TestCase):
    def test_grid(self):
        cases = list(itertools.product([-2, 0, 1, 2, 3], repeat=4))
        script = """
        const solve = require('./lab.js');
        const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
        console.log(JSON.stringify(cases.map(solve)));
        """
        rows = json.loads(subprocess.check_output(
            ['node', '-e', script], cwd=Path(__file__).resolve().parent,
            input=json.dumps(cases).encode()))
        self.assertEqual(len(rows), 625)
        for values, row in zip(cases, rows):
            with self.subTest(values=values):
                result = decide(row['request'])
                self.assertEqual(result['answer'], 'OPTIMAL')
                best = [result['policies'][i] for i in result['frontier']]
                self.assertEqual({p['policy']['0'] for p in best}, set(row['choices']))
                self.assertEqual({str(p['guarantee'][0]) for p in best}, {str(row['value'])})


if __name__ == '__main__':
    unittest.main()
