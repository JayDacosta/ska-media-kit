import unittest,json,copy
from pathlib import Path
from refresh import combined,today,datetime,timedelta,timezone,platforms
from build import render

class TestReport(unittest.TestCase):
    def setUp(self):
        start=today-timedelta(days=30)
        t=int(datetime.fromisoformat(str(start)).replace(tzinfo=timezone.utc).timestamp())
        def row(a,b,views):
            return {'from':t+a,'to':t+b,**dict(zip(platforms,views))}
        self.feed=dict(creator='skavstheworld',start=str(start),end=str(today-timedelta(days=1)),intervals=[
            row(0,60,[100,50,20,10]),row(60,240,[60,30,10,0]),row(240,300,[60,30,10,'offline']),row(300,30*86400,['offline']*4)])
    def test_duration_weighted_and_tiktok(self):
        result=combined(self.feed)
        self.assertEqual(result['average'],120)
        self.assertEqual(result['byPlatform']['TikTok'],2.5)
        self.assertEqual(result['seconds'],240)
    def test_invalid(self):
        for v in [-1,None,'0',False,float('nan')]:
            self.feed['intervals'][0]['TikTok']=v
            with self.assertRaises(ValueError):combined(self.feed)
    def test_gap(self):
        self.feed['intervals'][1]['from']+=1
        with self.assertRaises(ValueError):combined(self.feed)
    def test_missing(self):
        del self.feed['intervals'][0]['Kick']
        with self.assertRaises(KeyError):combined(self.feed)
    def test_render(self):
        s=json.loads(Path('summary.json').read_text())
        s['combined']=None
        self.assertNotIn('Combined average',render(s))
        s['combined']=combined(self.feed)
        page=render(s)
        self.assertIn('Combined average',page)
        self.assertIn('2.5 average viewers',page)
        self.assertEqual(page.count('aria-expanded="false"'),4)
        self.assertNotIn('REPORT_TOKEN',page)
