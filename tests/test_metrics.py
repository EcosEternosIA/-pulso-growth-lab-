import io
import json
import os
import csv
import math
import unittest
from pathlib import Path
from backend.generate_demo import create_rows, HEADERS
from backend.metrics import (DataError, parse_csv, totals, groups, compare, dateseries, ratio, two_prop_test,
                             wilson_interval, recommendations)
from backend.server import derive_dashboard, draft_creative, alert_preview, ai_brief
ROOT=Path(__file__).resolve().parents[1]

def make_csv(rows, cols=HEADERS):
    f=io.StringIO(newline='');writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader();writer.writerows(rows);return f.getvalue()

class DemoDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=parse_csv((ROOT/'data/synthetic_campaigns.csv').read_text())
    def test_reproducible_generator(self):self.assertEqual(self.rows,create_rows())
    def test_count(self):self.assertEqual(len(self.rows),252)
    def test_locales_coverage(self):self.assertEqual({r['market'] for r in self.rows},{'ES-MX','ES-CO','PT-BR'})
    def test_variants_coverage(self):self.assertEqual({r['variant'] for r in self.rows},{'A','B'})
    def test_all_markets_have_three_experiments(self):
        for m in ['ES-MX','ES-CO','PT-BR']:
            self.assertEqual({r['experiment_id'] for r in self.rows if r['market']==m},{'EXP-101','EXP-102','EXP-103'})
    def test_date_range(self):self.assertEqual((self.rows[0]['date'],max(r['date'] for r in self.rows)),('2026-11-01','2026-11-14'))
    def test_positive_funnel_counts(self):
        for r in self.rows:self.assertGreaterEqual(r['impressions'],r['clicks']);self.assertGreaterEqual(r['clicks'],r['leads']);self.assertGreaterEqual(r['leads'],r['mqls']);self.assertGreaterEqual(r['mqls'],r['customers'])
    def test_totals_and_metrics(self):
        t=totals(self.rows);self.assertAlmostEqual(t['ctr'],t['clicks']/t['impressions']);self.assertAlmostEqual(t['cpa'],t['spend_usd']/t['customers'])
    def test_cvr_definition(self):
        t=totals(self.rows);self.assertAlmostEqual(t['customer_cvr'],t['customers']/t['clicks'])
    def test_zero_denominators_are_none(self):
        self.assertIsNone(ratio(0,0));self.assertIsNone(totals([])['cpa'])
    def test_market_group_totals_equal_global(self):
        m=groups(self.rows,'market');self.assertEqual(sum(x['customers'] for x in m),totals(self.rows)['customers'])
    def test_date_series_14_days(self):self.assertEqual(len(dateseries(self.rows)),14)
    def test_exp101_better_cpa(self):self.assertLess(compare(self.rows,'EXP-101')['cpa_change'],-.1)
    def test_exp102_better_cpa(self):self.assertLess(compare(self.rows,'EXP-102')['cpa_change'],-.1)
    def test_exp103_ctr_trap(self):
        c=compare(self.rows,'EXP-103');self.assertGreater(c['ctr_lift'],.15);self.assertGreater(c['cpa_change'],.15)
    def test_statistics_have_probability_range(self):
        c=compare(self.rows,'EXP-101');self.assertTrue(0<=c['cvr_test']['p_value']<=1)
    def test_wilson_limits(self):self.assertEqual(wilson_interval(0,0),None);self.assertTrue(0<=wilson_interval(7,20)[0]<wilson_interval(7,20)[1]<=1)
    def test_identical_rate_z_test(self):self.assertAlmostEqual(two_prop_test(50,1000,100,2000)['p_value'],1.0)
    def test_small_count_ineligible(self):self.assertFalse(two_prop_test(0,4,1,4)['eligible'])
    def test_dashboard_has_provenance(self):self.assertIn('SYNTHETIC',derive_dashboard('ALL')['meta']['data_label'])
    def test_dashboard_filters_market(self):self.assertTrue(all(x['key']=='ES-MX' for x in derive_dashboard('ES-MX')['markets']))
    def test_all_markets_have_localization(self):
        copy=derive_dashboard()['copy'];self.assertEqual(set(copy),{'ES-MX','ES-CO','PT-BR'})
    def test_rules_engine_not_claimed_ai(self):self.assertEqual(draft_creative({'market':'PT-BR','variant':'A'})['mode'],'rules_engine')
    def test_optional_ai_is_off_by_default(self):
        old=os.environ.pop('ENABLE_OPENAI',None)
        try:self.assertEqual(ai_brief({'market':'ES-MX'})['mode'],'rules_engine')
        finally:
            if old is not None:os.environ['ENABLE_OPENAI']=old
    def test_recommendations_identify_cpa_increase(self):
        signals=recommendations(self.rows)
        self.assertTrue(any(x['experiment_id']=='EXP-103' and x['severity']=='warning' for x in signals))
    def test_alert_preview_is_not_sent(self):self.assertTrue(alert_preview()['never_sent_automatically'])

class CsvValidationTests(unittest.TestCase):
    def setUp(self):self.base=create_rows()[:1]
    def get(self,mod=None):
        x=[dict(self.base[0])]
        if mod:x[0].update(mod)
        return make_csv(x)
    def test_valid(self):self.assertEqual(len(parse_csv(self.get())),1)
    def test_bom(self):self.assertEqual(len(parse_csv('\ufeff'+self.get())),1)
    def test_missing_column(self):
        cols=[c for c in HEADERS if c!='customers']
        with self.assertRaises(DataError):parse_csv(make_csv([{k:v for k,v in self.base[0].items() if k in cols}],cols))
    def test_negative_spend(self):
        with self.assertRaises(DataError):parse_csv(self.get({'spend_usd':-1}))
    def test_non_numeric_clicks(self):
        with self.assertRaises(DataError):parse_csv(self.get({'clicks':'not a number'}))
    def test_clicks_exceed_impressions(self):
        with self.assertRaises(DataError):parse_csv(self.get({'clicks':99999999}))
    def test_mqls_exceed_leads(self):
        with self.assertRaises(DataError):parse_csv(self.get({'mqls':1000000}))
    def test_customers_exceed_mqls(self):
        with self.assertRaises(DataError):parse_csv(self.get({'customers':1000000}))
    def test_reject_wrong_market(self):
        with self.assertRaises(DataError):parse_csv(self.get({'market':'US-NY'}))
    def test_reject_variant_c(self):
        with self.assertRaises(DataError):parse_csv(self.get({'variant':'C'}))
    def test_reject_empty_csv(self):
        with self.assertRaises(DataError):parse_csv('')
    def test_reject_invalid_date(self):
        with self.assertRaises(DataError):parse_csv(self.get({'date':'2026-11-46'}))
    def test_reject_infinite_spend(self):
        with self.assertRaises(DataError):parse_csv(self.get({'spend_usd':'inf'}))
    def test_csv_quoted_valid(self):
        row=dict(self.base[0]);row['channel']='Meta, stories';self.assertEqual(parse_csv(make_csv([row]))[0]['channel'],'Meta, stories')
    def test_reject_extra_field(self):
        with self.assertRaises(DataError):parse_csv(self.get()+'not,a,valid,row,of,columns\n')
    def test_reject_oversize(self):
        with self.assertRaises(DataError):parse_csv(self.get()+' '*2_000_500)

if __name__=='__main__':unittest.main()
