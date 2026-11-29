import tempfile
import unittest
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from src.backend.services.cortex import Store, MODELS, shadow_forecast, SHADOW_MODEL

class CortexTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=Store(Path(self.tmp.name)/"test.sqlite3",dsn="")
    def tearDown(self):
        self.tmp.cleanup()
    def fixture(self,origin="2025-01-01",target="2025-01-02",model="all"):
        days={m:[{"date":target,"close":101+i,"high":105,"low":99}] for i,m in enumerate(MODELS)}
        r={"symbol":"TEST","algorithm":model,"historical":[{"date":origin,"close":100}],"regime":{"regime":"BULL"}}
        if model=="all":r["algo_forecasts"]=days
        else:r["forecast"]=days[model]
        return r
    def issued(self,day="2025-01-01"):
        return datetime.fromisoformat(day+"T10:00:00+00:00")
    def test_record_and_deduplicate(self):
        r=self.fixture()
        self.assertEqual(self.s.record(r,"one",self.issued(),"v1"),4)
        r["algo_forecasts"]["lstm"][0]["close"]=900
        self.assertEqual(self.s.record(r,"two",self.issued(),"v1"),0)
        v=self.s.overview(horizon=1,version="v1")
        self.assertEqual(v["total"],4)
        self.assertEqual(next(r for r in v["recent"] if r["model"]=="lstm")["predicted_close"],101)
    def test_no_known_outcomes(self):
        self.assertEqual(self.s.record(self.fixture(),"late",self.issued("2025-01-02"),"v1"),0)
    def test_stale_origin(self):
        self.assertEqual(self.s.record(self.fixture(target="2025-02-02"),"stale",self.issued("2025-02-01"),"v1"),0)
    def test_settle_exact_past_only(self):
        self.s.record(self.fixture(),"one",self.issued(),"v1")
        self.assertEqual(self.s.settle("TEST",{"2025-01-02":102},"2025-01-02"),0)
        self.assertEqual(self.s.settle("TEST",{"2025-01-03":102},"2025-01-04"),0)
        self.assertEqual(self.s.settle("TEST",{"2025-01-02":102},"2025-01-04"),4)
        self.assertEqual(self.s.settle("TEST",{"2025-01-02":900},"2025-01-04"),0)
        v=self.s.overview(horizon=1,version="v1")
        self.assertEqual(v["evaluated"],4)
        self.assertEqual(v["performance"]["paired_cases"],1)
        self.assertIsNone(v["performance"]["preferred_model"])
    def test_single_model_not_paired(self):
        self.s.record(self.fixture(model="lstm"),"one",self.issued(),"v1")
        self.s.settle("TEST",{"2025-01-02":102},"2025-01-04")
        self.assertEqual(self.s.overview(horizon=1,version="v1")["performance"]["paired_cases"],0)
    def test_version_scope(self):
        self.s.record(self.fixture(),"one",self.issued(),"v1")
        self.assertEqual(self.s.overview(horizon=1,version="v2")["total"],0)
    def test_adaptive_preference_requires_distinct_dates_and_skill(self):
        for i in range(20):
            origin=(date(2025,1,1)+timedelta(days=i)).isoformat()
            target=(date.fromisoformat(origin)+timedelta(days=1)).isoformat()
            self.s.record(self.fixture(origin,target),str(i),self.issued(origin),"v1")
            self.s.settle("TEST",{target:102},"2025-03-01")
        p=self.s.overview(symbol="TEST",regime="BULL",horizon=1,version="v1")["performance"]
        self.assertEqual(p["distinct_dates"],20)
        self.assertEqual(p["preferred_model"],"bilstm")
        self.assertEqual(p["scores"][0]["normalized_mae_pct"],0)
        self.assertEqual(p["scores"][0]["skill_vs_naive_pct"],100)
    def test_shadow_policy_and_no_lookahead(self):
        for i in range(20):
            origin=(date(2025,1,1)+timedelta(days=i)).isoformat()
            target=(date.fromisoformat(origin)+timedelta(days=1)).isoformat()
            self.s.record(self.fixture(origin,target),str(i),self.issued(origin),"v1")
            self.s.settle("TEST",{target:102},"2025-03-01")
        future=self.fixture("2025-02-01","2025-02-02")
        self.assertEqual(shadow_forecast(self.s,future,"early",self.issued("2025-01-02"),"v1"),[])
        shadow=shadow_forecast(self.s,future,"shadow",self.issued("2025-02-01"),"v1")
        self.assertEqual(len(shadow),1)
        self.assertAlmostEqual(sum(shadow[0]["weights"].values()),1)
        self.assertEqual(shadow_forecast(self.s,future,"duplicate",self.issued("2025-02-01"),"v1"),[])
        row=next(r for r in self.s.overview(horizon=1,version="v1")["recent"] if r["model"]==SHADOW_MODEL)
        self.assertEqual(row["policy"]["policy_version"],SHADOW_MODEL)
        self.s.settle("TEST",{"2025-02-02":102},"2025-02-03")
        self.assertEqual(self.s.overview(horizon=1,version="v1")["performance"]["shadow_performance"]["cases"],1)
    def test_filter_and_persistence(self):
        self.s.record(self.fixture(),"one",self.issued(),"v1")
        other=Store(self.s.path,dsn="")
        self.assertEqual(other.symbols(),["TEST"])
        self.assertEqual(other.overview(regime="BEAR",horizon=1,version="v1")["total"],0)

if __name__=="__main__": unittest.main()
