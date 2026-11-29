import unittest
from src.backend.services.agentic_research import evidence, run_research

class ResearchTests(unittest.TestCase):
    def fixture(self):
        return {"symbol":"TEST","algorithm":"all","historical":[{"date":"2025-01-01","close":100},{"date":"2025-01-02","close":110}],
                "algo_forecasts":{"lstm":[{"date":"2025-01-03","high":120,"low":100,"close":115}],
                                  "gru":[{"date":"2025-01-03","high":116,"low":100,"close":112}]},
                "all_rmse":{"lstm":2,"gru":3},"best_algo":"lstm"}
    def test_grounded_metrics(self):
        result=evidence(self.fixture())
        self.assertEqual(result["E1"]["one_session_change_pct"],10)
        self.assertEqual(result["E3"]["terminal_model_spread_inr"],3)
        self.assertIsNone(result["E1"]["simple_rsi_14"])
        self.assertIsNone(result["E3"]["historical_annualized_volatility_pct"])
    def test_specialists_and_supervisor(self):
        report=run_research(self.fixture(),complete=lambda role,payload:"Evidence [E1].")
        self.assertEqual(report["status"],"complete")
        self.assertEqual(len(report["reports"]),4)
        self.assertEqual(report["summary"],"Evidence [E1].")
    def test_total_failure(self):
        def fail(*args): raise RuntimeError("Provider unavailable")
        report=run_research(self.fixture(),complete=fail)
        self.assertEqual(report["status"],"unavailable")
        self.assertIsNone(report["summary"])
    def test_partial_failure(self):
        def partial(role,payload):
            if role.startswith("Challenge"): raise RuntimeError("Provider unavailable")
            return "Evidence [E2]."
        report=run_research(self.fixture(),complete=partial)
        self.assertEqual(report["status"],"partial")
        self.assertIsNotNone(report["summary"])
    def test_empty_data(self):
        result=evidence({"algorithm":"lstm"})
        self.assertIsNone(result["E1"]["historical_close_inr"])
        self.assertIsNone(result["E3"]["historical_max_drawdown_pct"])
    def test_rsi(self):
        result=evidence({"historical":[{"date":str(i).zfill(2),"close":100+i} for i in range(15)]})
        self.assertEqual(result["E1"]["simple_rsi_14"],100)
if __name__=="__main__": unittest.main()
