import unittest
from evidence import summarize_frames

class EvidenceTests(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(summarize_frames([])['maximum_signal'])
    def test_missing(self):
        self.assertEqual(summarize_frames([{'timestamp_ms': 0}])['scored_count'], 0)
    def test_high_signal_inconclusive(self):
        self.assertEqual(summarize_frames([{'timestamp_ms': 0, 'signal': 1}])['verdict'], 'INCONCLUSIVE')
    def test_aggregation(self):
        r = summarize_frames([{'timestamp_ms': 0, 'signal': .2}, {'timestamp_ms': 100, 'signal': .8}])
        self.assertEqual((r['scored_count'],r['maximum_signal']), (2,.8))
    def test_invalid_scores(self):
        for x in (True, float('nan'), float('inf'), -1, 2, '0.5'):
            with self.subTest(x=x), self.assertRaises(ValueError):
                summarize_frames([{'timestamp_ms':0,'signal':x}])
    def test_invalid_times(self):
        for ts in ([0,0],[3,2],[-1],[True],[1.5]):
            with self.subTest(ts=ts), self.assertRaises(ValueError):
                summarize_frames([{'timestamp_ms':t} for t in ts])

if __name__ == '__main__': unittest.main()
