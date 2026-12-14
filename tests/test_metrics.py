import sqlite3
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CohortMetricsTest(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript((ROOT/'sql/schema.sql').read_text())
        self.db.executemany('INSERT INTO players VALUES (?,?)',[('a','2026-01-01T12:00:00Z'),('b','2026-01-01T14:00:00Z'),('c','2026-02-01T00:00:00Z')])
        self.db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?)',[('e1','a','2026-01-02T00:00:00Z','session_start',None,None),('e2','a','2026-01-08T00:00:00Z','session_start',None,None),('e3','a','2026-01-08T01:00:00Z','session_start',None,None),('e4','b','2026-01-31T00:00:00Z','session_start',None,None)])
        self.db.executemany('INSERT INTO transactions VALUES (?,?,?,?,?,?)',[('t1','a','2026-01-02T00:00:00Z','purchase',1000,None),('t2','a','2026-01-03T00:00:00Z','refund',-400,'t1'),('t3','b','2026-01-03T00:00:00Z','free',0,None),('t4','b','2026-02-01T00:00:00Z','purchase',500,None)])
    def test_windows_and_finance(self):
        rows=self.db.execute((ROOT/'sql/cohorts.sql').read_text(),{'as_of':'2026-02-01'}).fetchall()
        self.assertEqual(rows[0],('2026-01-01',2,0.5,0.5,0.5,1.0,0.5,3.0,6.0))
        self.assertEqual(rows[1],('2026-02-01',1,None,None,None,None,None,None,None))
    def test_unique_ids(self):
        with self.assertRaises(sqlite3.IntegrityError): self.db.execute('INSERT INTO players VALUES (?,?)',('a','2026-01-01T00:00:00Z'))
    def test_quality(self):
        self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',('bad','a','2025-12-31T00:00:00Z','session_start',None,None))
        self.assertIn(('event_before_registration','bad'),self.db.execute((ROOT/'sql/quality.sql').read_text()).fetchall())
if __name__=='__main__': unittest.main()
