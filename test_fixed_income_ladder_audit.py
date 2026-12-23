import unittest
from fixed_income_ladder_audit import run


class TestTool(unittest.TestCase):
    def base(self,**extra):
        d=dict(as_of='2026-01-01',opening_cash=10,buckets=[dict(end='2026-06-30',required_cash=50),dict(end='2026-12-31',required_cash=40)],holdings=[dict(id='A',maturity='2026-06-30',principal=50,coupons=[dict(date='2026-06-30',amount=5)]),dict(id='B',maturity='2027-01-01',principal=100,coupons=[dict(date='2026-12-31',amount=4)])]);d.update(extra);return d
    def test_bucket_boundary(self):
        self.assertEqual(run(self.base())['buckets'][0]['principal'],'50')
    def test_beyond_horizon(self):
        self.assertEqual(run(self.base())['principal_after_horizon'],'100')
    def test_shortfall(self):
        r=run(self.base()); self.assertEqual(r['shortfall_buckets'],1);self.assertEqual(r['buckets'][1]['cumulative_shortfall'],'21')
    def test_coupon_after_maturity(self):
        with self.assertRaises(ValueError):run(self.base(holdings=[dict(id='A',maturity='2026-06-30',principal=50,coupons=[dict(date='2026-07-01',amount=5)])]))
    def test_duplicate_ids(self):
        d=self.base();d['holdings']+=d['holdings'][:1]
        with self.assertRaises(ValueError):run(d)
    def test_unordered_buckets(self):
        d=self.base();d['buckets'].reverse()
        with self.assertRaises(ValueError):run(d)
    def test_carryforward(self):
        r=run(self.base());self.assertEqual(r['buckets'][0]['ending_cumulative_balance'],'15')


if __name__ == "__main__":
    unittest.main()
