"""Cortex: prospective, immutable forecast records and auditable model selection."""
import os
import math
import json
import hashlib
import sqlite3
import statistics
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, date, timedelta, timezone

MODELS=("lstm","bilstm","gru","cnn_lstm")
MIN_CASES=20
SHADOW_MODEL='cortex_ensemble_v1'
IST=timezone(timedelta(hours=5,minutes=30))
ROOT=Path(__file__).resolve().parents[3]

def today():
    return datetime.now(IST).date().isoformat()

def engine_version():
    files=[ROOT/"config.py",ROOT/"utils/preprocessor.py",ROOT/"utils/data_fetcher.py"]
    files+=sorted((ROOT/"models").rglob("*.py"))
    digest=hashlib.sha256()
    for p in files:
        if p.is_file():
            digest.update(p.relative_to(ROOT).as_posix().encode())
            digest.update(p.read_bytes())
    if os.getenv("FINSIGHT_INFERENCE_ONLY","").lower() in ("1","true","yes") or os.getenv("RENDER"):
        digest.update(b"onnx-serving-v1")
        for p in (ROOT/"src/backend/services/onnx_inference.py",ROOT/"src/backend/services/indicator_features.py"):
            digest.update(p.read_bytes())
    return digest.hexdigest()[:16]

def number(x):
    try:
        x=float(str(x).replace(",",""))
        return x if math.isfinite(x) and x>0 else None
    except (ValueError,TypeError):
        return None

def iso(x):
    try:
        return date.fromisoformat(str(x)[:10]).isoformat()
    except (ValueError,TypeError):
        return None

SCHEMA="""CREATE TABLE IF NOT EXISTS finsight_cortex_forecasts (
    symbol TEXT NOT NULL, model TEXT NOT NULL, engine_version TEXT NOT NULL,
    origin_date TEXT NOT NULL, target_date TEXT NOT NULL, horizon INTEGER NOT NULL,
    regime TEXT NOT NULL, issued_at TEXT NOT NULL, forecast_job TEXT NOT NULL,
    origin_close DOUBLE PRECISION NOT NULL, predicted_close DOUBLE PRECISION NOT NULL,
    predicted_high DOUBLE PRECISION, predicted_low DOUBLE PRECISION,
    actual_close DOUBLE PRECISION, evaluated_at TEXT,
    PRIMARY KEY(symbol,model,engine_version,origin_date,target_date,horizon)
)"""
POLICY_SCHEMA="""CREATE TABLE IF NOT EXISTS finsight_cortex_policies (
    symbol TEXT NOT NULL, engine_version TEXT NOT NULL, origin_date TEXT NOT NULL,
    target_date TEXT NOT NULL, horizon INTEGER NOT NULL, policy_json TEXT NOT NULL,
    PRIMARY KEY(symbol,engine_version,origin_date,target_date,horizon)
)"""
COLS=("symbol","model","engine_version","origin_date","target_date","horizon","regime","issued_at","forecast_job","origin_close","predicted_close","predicted_high","predicted_low","actual_close","evaluated_at")

class Store:
    def __init__(self,path=None,dsn=None):
        self.dsn=os.getenv("CORTEX_DATABASE_URL","").strip() if dsn is None else dsn
        self.path=Path(path or os.getenv("CORTEX_SQLITE_PATH",str(ROOT/"data"/"cortex.sqlite3")))
    @property
    def storage(self):
        return "postgres" if self.dsn else "sqlite"
    @contextmanager
    def connection(self):
        if self.dsn:
            import psycopg
            conn=psycopg.connect(self.dsn,connect_timeout=8)
        else:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            conn=sqlite3.connect(self.path,timeout=15)
        try:
            conn.execute(SCHEMA)
            conn.execute(POLICY_SCHEMA)
            if self.dsn:
                conn.execute('ALTER TABLE finsight_cortex_forecasts ENABLE ROW LEVEL SECURITY')
                conn.execute('ALTER TABLE finsight_cortex_policies ENABLE ROW LEVEL SECURITY')
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    def query(self,conn,sql,params=()):
        return conn.execute(sql.replace("?","%s") if self.dsn else sql,params)
    def record(self,result,job_id,issued=None,version=None,allow_shadow=False,policy=None):
        issued=issued or datetime.now(timezone.utc)
        issue_day=issued.astimezone(IST).date().isoformat()
        version=version or engine_version()
        symbol=str(result.get("symbol","")).strip().upper()
        if not symbol:
            return 0
        hist=[(iso(r.get("date")),number(r.get("close"))) for r in result.get("historical") or []]
        if any(d and d>issue_day for d,_ in hist):
            return 0
        hist=sorted((d,c) for d,c in hist if d and c and d<=issue_day)
        if not hist:
            return 0
        origin,base=hist[-1]
        # Reject stale history rather than pretending a partial horizon is a new forecast.
        if (date.fromisoformat(issue_day)-date.fromisoformat(origin)).days>7:
            return 0
        regime=str((result.get("regime") or {}).get("regime","UNKNOWN")).upper()
        algo=result.get("algorithm")
        models=result.get("algo_forecasts") if algo=="all" else {algo:result.get("forecast")}
        rows=[]
        for name,days in (models or {}).items():
            if name not in MODELS and not (allow_shadow and name==SHADOW_MODEL):
                continue
            for h,d in enumerate(days or [],1):
                target=iso(d.get("date"))
                close=number(d.get("close"))
                if not target or target<=issue_day or target<=origin or not close or h>5:
                    continue
                rows.append((symbol,name,version,origin,target,h,regime,issued.isoformat(),str(job_id),base,close,number(d.get("high")),number(d.get("low"))))
        inserted=0
        if rows:
            with self.connection() as conn:
                for row in rows:
                    cursor=self.query(conn,"INSERT INTO finsight_cortex_forecasts ("+",".join(COLS[:13])+") VALUES ("+",".join(["?"]*13)+") ON CONFLICT DO NOTHING",row)
                    if cursor.rowcount>0 and row[1]==SHADOW_MODEL and policy is not None:
                        self.query(conn,'INSERT INTO finsight_cortex_policies (symbol,engine_version,origin_date,target_date,horizon,policy_json) VALUES (?,?,?,?,?,?) ON CONFLICT DO NOTHING',(row[0],row[2],row[3],row[4],row[5],json.dumps(policy,allow_nan=False)))
                    inserted+=max(0,cursor.rowcount)
        return inserted
    def settle(self,symbol,actuals,as_of=None):
        cutoff=as_of or today()
        updated=0
        with self.connection() as conn:
            for target,price in actuals.items():
                target=iso(target)
                price=number(price)
                if not target or target>=cutoff or not price:
                    continue
                c=self.query(conn,"UPDATE finsight_cortex_forecasts SET actual_close=?,evaluated_at=? WHERE symbol=? AND target_date=? AND actual_close IS NULL",(price,datetime.now(timezone.utc).isoformat(),symbol,target))
                updated+=max(0,c.rowcount)
        return updated
    def pending(self,symbol,as_of=None):
        with self.connection() as conn:
            return [r[0] for r in self.query(conn,"SELECT DISTINCT target_date FROM finsight_cortex_forecasts WHERE symbol=? AND actual_close IS NULL AND target_date<? ORDER BY target_date DESC LIMIT 90",(symbol,as_of or today())).fetchall()]
    def symbols(self):
        with self.connection() as conn:
            return [r[0] for r in self.query(conn,"SELECT DISTINCT symbol FROM finsight_cortex_forecasts ORDER BY symbol LIMIT 500").fetchall()]
    def overview(self,symbol=None,regime=None,horizon=5,version=None,before=None):
        version=version or engine_version()
        where="engine_version=?"
        params=[version]
        if symbol:
            where+=" AND symbol=?";params.append(symbol)
        if regime:
            where+=" AND regime=?";params.append(regime)
        where+=" AND horizon=?";params.append(horizon)
        if before:
            where+=" AND target_date<?";params.append(before)
        with self.connection() as conn:
            counts=self.query(conn,"SELECT COUNT(*),COUNT(actual_close) FROM finsight_cortex_forecasts WHERE "+where,params).fetchone()
            raw=self.query(conn,"SELECT "+",".join(COLS)+" FROM finsight_cortex_forecasts WHERE "+where+" ORDER BY target_date DESC,issued_at DESC LIMIT 20000",params).fetchall()
            rows=[dict(zip(COLS,r)) for r in raw]
            for r in rows[:40]:
                if r["model"]==SHADOW_MODEL:
                    policy=self.query(conn,"SELECT policy_json FROM finsight_cortex_policies WHERE symbol=? AND engine_version=? AND origin_date=? AND target_date=? AND horizon=?",(r["symbol"],r["engine_version"],r["origin_date"],r["target_date"],r["horizon"])).fetchone()
                    r["policy"]=json.loads(policy[0]) if policy else None
        return {"storage":self.storage,"engine_version":version,"symbol":symbol,"regime":regime,"horizon":horizon,
                "total":counts[0],"evaluated":counts[1],"pending":counts[0]-counts[1],
                "performance":rank(rows),"recent":rows[:40],"as_of":today()}

def rank(rows):
    """Same stock, origin, target, regime and horizon for every model; no repeated-day inflation."""
    groups={}
    for r in rows:
        if r["actual_close"] is not None and r["model"] in MODELS:
            key=(r["symbol"],r["origin_date"],r["target_date"],r["horizon"],r["regime"])
            groups.setdefault(key,{})[r["model"]]=r
    common=[g for g in groups.values() if all(m in g for m in MODELS)
            and len({g[m]["origin_close"] for m in MODELS})==1
            and len({g[m]["actual_close"] for m in MODELS})==1]
    # One case per symbol/target date (earliest origin), then require distinct target dates.
    unique={}
    for g in sorted(common,key=lambda g:g[MODELS[0]]["origin_date"]):
        r=g[MODELS[0]]
        unique.setdefault((r["symbol"],r["target_date"]),g)
    common=list(unique.values())
    dates=len({g[MODELS[0]]["target_date"] for g in common})
    scores=[]
    for m in MODELS:
        errors=[];baseline=[];direction=[]
        for g in common:
            r=g[m];a=r["actual_close"];p=r["predicted_close"];b=r["origin_close"]
            errors.append(abs(p-a)/b*100)
            baseline.append(abs(b-a)/b*100)
            direction.append(int((p>b)-(p<b)==(a>b)-(a<b)))
        if errors:
            mae=statistics.mean(errors);base=statistics.mean(baseline)
            scores.append({"model":m,"cases":len(errors),"distinct_dates":dates,"normalized_mae_pct":round(mae,5),
                "baseline_mae_pct":round(base,5),"directional_accuracy_pct":round(statistics.mean(direction)*100,2),
                "skill_vs_naive_pct":round((1-mae/base)*100,2) if base>0 else None,
                "empirical_p90_abs_error_pct":round(sorted(errors)[max(0,math.ceil(.9*len(errors))-1)],5) if dates>=MIN_CASES else None})
    scores.sort(key=lambda r:r["normalized_mae_pct"])
    best=scores[0] if scores else None
    eligible=dates>=MIN_CASES and best is not None and best["skill_vs_naive_pct"] is not None and best["skill_vs_naive_pct"]>0
    # An advisory selection, not a claim of validated future improvement or automatic retraining.
    positive=[s for s in scores if s["skill_vs_naive_pct"] is not None and s["skill_vs_naive_pct"]>0]
    inverse={s["model"]:1/max(s["normalized_mae_pct"],.05) for s in positive} if eligible else {}
    denom=sum(inverse.values())
    weights={m:round(v/denom,8) for m,v in inverse.items()} if denom else {}
    shadow=[r for r in rows if r["model"]==SHADOW_MODEL and r["actual_close"] is not None]
    shadow_mae=[abs(r["predicted_close"]-r["actual_close"])/r["origin_close"]*100 for r in shadow]
    shadow_base=[abs(r["origin_close"]-r["actual_close"])/r["origin_close"]*100 for r in shadow]
    return {"scores":scores,"paired_cases":len(common),"distinct_dates":dates,"minimum_dates":MIN_CASES,
            "shadow_weights":weights,"shadow_performance":{"cases":len(shadow),"normalized_mae_pct":round(statistics.mean(shadow_mae),5) if shadow_mae else None,"baseline_mae_pct":round(statistics.mean(shadow_base),5) if shadow_base else None},
            "preferred_model":best["model"] if eligible else None,
            "reason":"Lowest paired normalized error and positive skill versus last-close baseline; advisory only." if eligible else
                     "Insufficient distinct paired dates or no positive skill versus the last-close baseline.",
            "scope":"Prospective exact-date forecasts, current engine version, selected filters; no confidence calibration."}

def store():
    return Store()

def shadow_forecast(s,result,job_id,issued,version):
    """Generate a separately tracked closing-price blend from only settled historical evidence."""
    if result.get("algorithm")!="all":
        return []
    symbol=str(result.get("symbol","")).upper()
    regime=str((result.get("regime") or {}).get("regime","UNKNOWN")).upper()
    if regime not in ("BULL","BEAR","SIDEWAYS"):
        return []
    models=result.get("algo_forecasts") or {}
    if not all(m in models for m in MODELS):
        return []
    output=[]
    for index in range(min(5,min(len(models[m]) for m in MODELS))):
        horizon=index+1
        p=s.overview(symbol,regime,horizon,version,before=issued.astimezone(IST).date().isoformat())["performance"]
        weights=p["shadow_weights"]
        if not weights:
            continue
        days=[models[m][index] for m in MODELS]
        targets={iso(d.get("date")) for d in days}
        if len(targets)!=1 or None in targets:
            continue
        target=next(iter(targets))
        if target<=issued.astimezone(IST).date().isoformat():
            continue
        values={m:number(models[m][index].get("close")) for m in weights}
        if any(v is None for v in values.values()):
            continue
        close=round(sum(values[m]*w for m,w in weights.items())/sum(weights.values()),2)
        # Preserve the original horizon index when recording sparse eligible horizons.
        synthetic={**result,"algorithm":SHADOW_MODEL,"forecast":[{}]*index+[{"date":target,"close":close}]}
        policy={"weights":weights,"distinct_paired_dates":p["distinct_dates"],"policy_version":SHADOW_MODEL,"selection_scope":{"symbol":symbol,"regime":regime,"horizon":horizon},"historical_scores":p["scores"]}
        inserted=s.record(synthetic,job_id,issued,version,allow_shadow=True,policy=policy)
        if inserted:
            output.append({"horizon":horizon,"target_date":target,"close":close,"weights":weights,
                           "distinct_paired_dates":p["distinct_dates"],"recorded":True})
    return output

def capture(result,job_id):
    """Persistence must never prevent the original forecast from being returned."""
    try:
        s=store()
        issued=datetime.now(timezone.utc)
        version=engine_version()
        inserted=s.record(result,job_id,issued,version)
        # Newly returned historical data can settle earlier predictions on matching completed dates.
        symbol=str(result.get("symbol","")).upper()
        settled=s.settle(symbol,{r.get("date"):r.get("close") for r in result.get("historical") or []})
        try:
            shadow=shadow_forecast(s,result,job_id,issued,version)
        except Exception:
            shadow=[]
        return {"status":"recorded" if inserted else "no_new_eligible_targets","inserted":inserted,"settled":settled,"storage":s.storage,"shadow_forecasts":shadow}
    except Exception:
        return {"status":"unavailable","inserted":0,"settled":0}
