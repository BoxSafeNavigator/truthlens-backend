import subprocess
import tempfile
import unittest
from pathlib import Path
from decode import extract_evidence

class DecodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name)/'fixture.mp4'
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=160x120:rate=10:duration=2','-c:v','mpeg4','-y',str(cls.path)],check=True)
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_actual_decode(self):
        rows = extract_evidence(self.path, 5)
        self.assertEqual(len(rows),5)
        self.assertEqual([r['timestamp_ms'] for r in rows],[0,500,900,1400,1900])
        self.assertTrue(all(r['signal'] is None for r in rows))
        self.assertEqual(len({r['rgb_sha256'] for r in rows}),5)
    def test_repeatable(self): self.assertEqual(extract_evidence(self.path,3),extract_evidence(self.path,3))
    def test_invalid_limit(self):
        with self.assertRaises(ValueError): extract_evidence(self.path,True)
    def test_wrong_type(self):
        p=Path(self.tmp.name)/'x.txt';p.write_text('test')
        with self.assertRaises(ValueError): extract_evidence(p)
    def test_corrupt(self):
        p=Path(self.tmp.name)/'bad.mp4';p.write_bytes(b'not a video')
        with self.assertRaises(subprocess.CalledProcessError): extract_evidence(p)
    def test_empty(self):
        p=Path(self.tmp.name)/'empty.mp4';p.touch()
        with self.assertRaises(ValueError): extract_evidence(p)

if __name__ == '__main__': unittest.main()
