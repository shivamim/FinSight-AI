-- Optional pre-provisioning for Cortex. Run in the Supabase SQL editor as database owner.
CREATE TABLE IF NOT EXISTS public.finsight_cortex_forecasts (
    symbol TEXT NOT NULL, model TEXT NOT NULL, engine_version TEXT NOT NULL,
    origin_date TEXT NOT NULL, target_date TEXT NOT NULL, horizon INTEGER NOT NULL,
    regime TEXT NOT NULL, issued_at TEXT NOT NULL, forecast_job TEXT NOT NULL,
    origin_close DOUBLE PRECISION NOT NULL, predicted_close DOUBLE PRECISION NOT NULL,
    predicted_high DOUBLE PRECISION, predicted_low DOUBLE PRECISION,
    actual_close DOUBLE PRECISION, evaluated_at TEXT,
    PRIMARY KEY(symbol,model,engine_version,origin_date,target_date,horizon)
);
ALTER TABLE public.finsight_cortex_forecasts ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.finsight_cortex_forecasts FROM anon, authenticated;

CREATE TABLE IF NOT EXISTS public.finsight_cortex_policies (
 symbol TEXT NOT NULL, engine_version TEXT NOT NULL, origin_date TEXT NOT NULL,
 target_date TEXT NOT NULL, horizon INTEGER NOT NULL, policy_json TEXT NOT NULL,
 PRIMARY KEY(symbol,engine_version,origin_date,target_date,horizon)
);
ALTER TABLE public.finsight_cortex_policies ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.finsight_cortex_policies FROM anon, authenticated;
