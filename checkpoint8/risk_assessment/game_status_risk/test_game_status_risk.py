import csv
import tempfile
import unittest
from pathlib import Path

from game_status_risk import classify_game_status, export_cases


class GameStatusRiskTests(unittest.TestCase):
    def test_need_boundaries(self):
        cases = [(-16, 901, 'neutral'), (-17, 901, 'high'),
                 (-8, 900, 'neutral'), (-9, 900, 'high'),
                 (-9, 901, 'neutral'), (-1, 301, 'neutral'),
                 (-1, 300, 'high'), (0, 1, 'neutral'), (1, 1, 'low')]
        for margin, seconds, expected in cases:
            with self.subTest(margin=margin, seconds=seconds):
                result = classify_game_status(margin, seconds)
                self.assertEqual(result['game_status_risk_need'], expected)
                self.assertTrue(result['game_status_risk_need_reason'])

    def test_capacity_boundaries_and_distinct_dimensions(self):
        for margin, expected in [(6, 'low'), (7, 'neutral'), (8, 'high'), (-17, 'low')]:
            self.assertEqual(classify_game_status(margin, 600)['game_status_risk_capacity'], expected)
        result = classify_game_status(1, 60)
        self.assertEqual(result['game_status_risk_need'], 'low')
        self.assertEqual(result['game_status_risk_capacity'], 'low')

    def test_invalid_inputs(self):
        for margin, seconds in [(0, 0), (0, 3601), (0, -1), (0, float('nan')),
                                (float('inf'), 100), (1.5, 100), (0, True)]:
            with self.assertRaises(ValueError):
                classify_game_status(margin, seconds)

    def test_export_preserves_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.csv'
            output = Path(directory) / 'output.csv'
            original = 'case_id,score_differential,game_seconds_remaining\nc1,-2,120\n'
            source.write_text(original)
            self.assertEqual(export_cases(source, output), 1)
            self.assertEqual(source.read_text(), original)
            with output.open() as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row['case_id'], 'c1')
            self.assertEqual(row['game_status_risk_need'], 'high')
            with self.assertRaises(ValueError):
                export_cases(source, source)


if __name__ == '__main__':
    unittest.main()
