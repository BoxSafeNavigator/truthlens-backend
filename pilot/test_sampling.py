import unittest
from sampling import select_timestamps

class SamplingTests(unittest.TestCase):
    def test_empty(self): self.assertEqual(select_timestamps([]), [])
    def test_single(self): self.assertEqual(select_timestamps([20]), [20])
    def test_short(self): self.assertEqual(select_timestamps([0,30,80]), [0,30,80])
    def test_uniform(self): self.assertEqual(select_timestamps(list(range(101)), 5), [0,25,50,75,100])
    def test_irregular(self): self.assertEqual(select_timestamps([0,1,2,10,95,100], 3), [0,10,100])
    def test_ties(self): self.assertEqual(select_timestamps([0,40,60,100], 3), [0,40,100])
    def test_bounds(self):
        t = list(range(10000)); r = select_timestamps(t, 240)
        self.assertLessEqual(len(r), 240); self.assertEqual((r[0],r[-1]), (0,9999)); self.assertEqual(r, sorted(set(r)))
    def test_invalid_timestamps(self):
        for t in ([True],[-1],[1,1],[2,1],[0,1.5]):
            with self.subTest(t=t), self.assertRaises(ValueError): select_timestamps(t)
    def test_invalid_limits(self):
        for n in (True,1,241,2.5):
            with self.subTest(n=n), self.assertRaises(ValueError): select_timestamps([0],n)
    def test_deduplication(self):
        self.assertEqual(select_timestamps([0,1,2,3,100],4),[0,3,100])

if __name__ == '__main__': unittest.main()
