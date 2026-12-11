import unittest
from pathlib import Path
import pandas as pd
from src.analytics import briefing

BASE=Path(__file__).resolve().parents[1]/'data'/'sample'
class AnalyticsTests(unittest.TestCase):
    def test_briefing(self):
        p,d,m=[pd.read_csv(BASE/f'{name}.csv') for name in ('production','downtime','maintenance')]
        r=briefing(p,d,m,'2026-12-11')
        self.assertGreater(r['target'],0)
        self.assertGreaterEqual(r['stop_minutes'],47)
        self.assertTrue(((r['recurring']['station']=='Station 12') & (r['recurring']['reason']=='Sensor detection')).any())
        self.assertEqual(len(r['overdue']),2)
    def test_missing_column(self):
        p,d,m=[pd.read_csv(BASE/f'{name}.csv') for name in ('production','downtime','maintenance')]
        with self.assertRaises(ValueError):briefing(p.drop(columns=['target_units']),d,m,'2026-12-11')
if __name__=='__main__':unittest.main()
