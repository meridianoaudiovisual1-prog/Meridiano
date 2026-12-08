import tempfile, unittest, sqlite3
from pathlib import Path
from mece_guard import Guard

class GuardTests(unittest.TestCase):
    def test_limits_and_conflicts(self):
        with tempfile.TemporaryDirectory() as d:
            g=Guard(str(Path(d)/'state.db'))
            with self.assertRaises(ValueError): g.claim('paid',['a'],1)
            g.claim('one',['a'],0)
            with self.assertRaises(sqlite3.IntegrityError): g.claim('two',['a'],0)
            g.finish('one',True)
            g.claim('two',['a'],0)
            g.finish('two',False)
            for _ in range(2):
                g.claim('two',['a'],0)
                g.finish('two',False)
            with self.assertRaises(ValueError): g.claim('two',['a'],0)

if __name__=='__main__': unittest.main()
