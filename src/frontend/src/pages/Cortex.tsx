import { useEffect, useRef, useState } from 'react'
import api, {getBetaToken} from '../api/client'

type Score={model:string;cases:number;distinct_dates:number;normalized_mae_pct:number;baseline_mae_pct:number;directional_accuracy_pct:number;skill_vs_naive_pct:number|null;empirical_p90_abs_error_pct:number|null}
type Ledger={symbol:string;model:string;origin_date:string;target_date:string;issued_at:string;origin_close:number;predicted_close:number;actual_close:number|null;regime:string;horizon:number;forecast_job:string;policy?:{weights:Record<string,number>;distinct_paired_dates:number}|null}
type Overview={storage:string;engine_version:string;symbol:string|null;regime:string|null;horizon:number;total:number;evaluated:number;pending:number;as_of:string;symbols:string[];recent:Ledger[];performance:{scores:Score[];paired_cases:number;distinct_dates:number;minimum_dates:number;preferred_model:string|null;reason:string;scope:string;shadow_weights:Record<string,number>;shadow_performance:{cases:number;normalized_mae_pct:number|null;baseline_mae_pct:number|null}}}
type Config={enabled:boolean;requires_token:boolean;storage:string}
const models:Record<string,string>={lstm:'LSTM',bilstm:'BiLSTM',gru:'GRU',cnn_lstm:'CNN-LSTM',cortex_ensemble_v1:'Cortex shadow'}
const inr=(n:number|null)=>n===null?'—':n.toLocaleString('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2})
const pct=(n:number|null)=>n===null?'—':n.toFixed(2)+'%'
const errorMessage=(e:unknown)=>{const d=(e as {response?:{data?:{detail?:unknown}}})?.response?.data?.detail;return typeof d==='string'?d:'Cortex service unavailable. Check the backend and retry.'}
export default function Cortex(){
  const [config,setConfig]=useState<Config|null>(null)
  const [token,setToken]=useState(getBetaToken)
  const [symbol,setSymbol]=useState('')
  const [regime,setRegime]=useState('')
  const [horizon,setHorizon]=useState(5)
  const [data,setData]=useState<Overview|null>(null)
  const [loading,setLoading]=useState(false)
  const [refreshing,setRefreshing]=useState(false)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const request=useRef(0)
  const alive=useRef(true)
  useEffect(()=>{
    alive.current=true
    api.get<Config>('/cortex/status').then(({data})=>{if(alive.current)setConfig(data)}).catch(e=>{if(alive.current)setError(errorMessage(e))})
    return ()=>{alive.current=false;request.current++}
  },[])
  async function load(){
    if(!config?.enabled||(config.requires_token&&!token.trim()))return
    const id=++request.current
    setLoading(true);setError('')
    try{
      const r=await api.get<Overview>('/cortex/overview',{params:{symbol:symbol||undefined,regime:regime||undefined,horizon},headers:token?{'X-Research-Token':token}:{}})
      if(alive.current&&id===request.current)setData(r.data)
    }catch(e){if(alive.current&&id===request.current){setData(null);setError(errorMessage(e))}}
    finally{if(alive.current&&id===request.current)setLoading(false)}
  }
  useEffect(()=>{if(config?.enabled&&(!config.requires_token||getBetaToken()))void load()},[config,symbol,regime,horizon])
  async function refresh(){
    if(!symbol||refreshing)return
    setRefreshing(true);setError('');setNotice('')
    try{
      const r=await api.post<{settled:number;message:string}>('/cortex/refresh/'+encodeURIComponent(symbol),null,{headers:token?{'X-Research-Token':token}:{},timeout:120000})
      if(alive.current){setNotice(r.data.settled+' records evaluated. '+r.data.message);await load()}
    }catch(e){if(alive.current)setError(errorMessage(e))}
    finally{if(alive.current)setRefreshing(false)}
  }
  const exportLedger=()=>{
    if(!data)return
    const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
    const a=document.createElement('a');a.href=url;a.download='finsight-cortex-audit.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
  const p=data?.performance
  const selected=data?.symbol===symbol||(!data?.symbol&&!symbol)
  const fresh=!!data&&selected&&data.regime===(regime||null)&&data.horizon===horizon
  return <div className="fs-workspace space-y-5">
    <section className="fs-masthead">
      <div><div className="fs-eyebrow"><span className="fs-dot"/> FINSIGHT / PROSPECTIVE INTELLIGENCE</div><h1>FinSight Cortex<span className="fs-accent">.</span></h1><p>Every eligible forecast is remembered. Every observable outcome becomes evidence.</p></div>
      <div className="fs-session"><span className="fs-eyebrow">PREDICTION MEMORY</span><strong>{config?.storage==='postgres'?'PostgreSQL':config?.storage==='sqlite'?'SQLite':'Checking…'}</strong><small>{config?.storage==='sqlite'?'Local disk; ephemeral on free cloud hosts':'Persistent store when configured'}</small></div>
    </section>
    <div className="fs-research-card space-y-3">
      <div className="fs-eyebrow">01 / EVALUATION SCOPE</div>
      {config?.requires_token&&!getBetaToken()&&<label className="block text-sm">Research access token<input type="password" autoComplete="off" className="fs-agent-input mt-2" value={token} onChange={e=>{setToken(e.target.value);setData(null);request.current++;setLoading(false)}} placeholder="Server-issued token"/></label>}
      {config&&!config.enabled&&<p>Set RESEARCH_ACCESS_TOKEN on the backend before enabling Cortex on Render.</p>}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <label className="text-sm">Instrument<select className="fs-agent-input mt-1" value={symbol} disabled={loading||refreshing} onChange={e=>setSymbol(e.target.value)}><option value="">All instruments</option>{(data?.symbols||[]).map(s=><option key={s}>{s}</option>)}</select></label>
        <label className="text-sm">Market regime<select className="fs-agent-input mt-1" value={regime} disabled={loading||refreshing} onChange={e=>setRegime(e.target.value)}><option value="">All regimes</option>{['BULL','BEAR','SIDEWAYS','UNKNOWN'].map(s=><option key={s}>{s}</option>)}</select></label>
        <label className="text-sm">Forecast horizon<select className="fs-agent-input mt-1" value={horizon} disabled={loading||refreshing} onChange={e=>setHorizon(Number(e.target.value))}>{[1,2,3,4,5].map(n=><option key={n} value={n}>Session {n}</option>)}</select></label>
      </div>
      <div className="flex flex-wrap gap-2"><button className="fs-agent-run" disabled={loading||refreshing||!config?.enabled||(config.requires_token&&!token.trim())} onClick={()=>void load()}>{loading?'Loading…':'Load memory'}</button><button className="fs-agent-secondary disabled:opacity-40" disabled={!symbol||refreshing||loading||!fresh} onClick={()=>void refresh()}>{refreshing?'Checking NSE outcomes…':'Evaluate past outcomes'}</button><button className="fs-agent-secondary disabled:opacity-40" disabled={!fresh} onClick={exportLedger}>Export audit JSON</button></div>
      <p>Choose a stored symbol to refresh outcomes. Only completed dates with actual NSE closes are scored. The current session is excluded.</p>
      {error&&<p role="alert" className="text-red-600 dark:text-red-400">{error}</p>}{notice&&<p role="status">{notice}</p>}
    </div>
    {fresh&&data&&p?<><div className="fs-overview">
      {[['Forecast records',data.total,'Current engine and selected horizon'],['Evaluated',data.evaluated,'Exact-date observed closes'],['Unresolved',data.pending,'Future or missing trading dates'],['Paired dates',p.distinct_dates,p.minimum_dates+' required for selection']].map(([label,value,detail])=><div className="fs-stat" key={label}><span>{label}</span><strong>{value}</strong><small>{detail}</small></div>)}
    </div>
    <div className="fs-research-card">
      <div className="fs-eyebrow">02 / ADAPTIVE MODEL SELECTION</div>
      <h3>{p.preferred_model?models[p.preferred_model]+' · evidence-based preference':'Collecting evidence'}</h3>
      <p>{p.reason}</p>
      <div className="mt-3 h-2 rounded-full overflow-hidden" style={{background:'var(--line)'}}><div className="h-full" style={{width:Math.min(100,p.distinct_dates/p.minimum_dates*100)+'%',background:'var(--accent)'}}/></div>
      <p className="mt-2">{p.distinct_dates} distinct paired target dates · {p.paired_cases} paired stock/date cases · Engine {data.engine_version}</p>
      <p className="mt-2">This is a historical advisory ranking, not automatic retraining or a promise of future accuracy. All four models remain unchanged.</p>
      <div className="mt-4 border-t border-slate-200 dark:border-slate-700 pt-4"><div className="fs-eyebrow">SHADOW ENSEMBLE / EXPERIMENTAL</div><p className="mt-2">{Object.keys(p.shadow_weights||{}).length?Object.entries(p.shadow_weights).map(([m,w])=>models[m]+' '+(w*100).toFixed(1)+'%').join(' · '):'Waiting for sufficient paired outcomes and positive baseline skill.'}</p><p className="mt-2">Separately evaluated shadow records: {p.shadow_performance?.cases??0} · Normalized MAE {pct(p.shadow_performance?.normalized_mae_pct??null)} · Baseline MAE {pct(p.shadow_performance?.baseline_mae_pct??null)}. These scores use the shadow records, not necessarily the same cases as the four-model scorecard.</p></div>
    </div>
    <div className="fs-research-card overflow-hidden">
      <div className="fs-eyebrow">03 / VERIFIED MODEL SCORECARD</div><h3>Same-case comparison</h3>
      {p.scores.length?<div className="overflow-x-auto"><table className="w-full text-sm text-left whitespace-nowrap"><thead><tr>{['Model','Paired cases','Normalized MAE','Naive baseline MAE','Skill vs naive','Direction accuracy','Historical P90 error'].map(x=><th className="px-3 py-3 fs-muted" key={x}>{x}</th>)}</tr></thead><tbody>{p.scores.map(s=><tr key={s.model} className="border-t border-slate-200 dark:border-slate-700"><td className="px-3 py-3 font-semibold">{models[s.model]}</td><td className="px-3">{s.cases}</td><td className="px-3">{pct(s.normalized_mae_pct)}</td><td className="px-3">{pct(s.baseline_mae_pct)}</td><td className="px-3">{pct(s.skill_vs_naive_pct)}</td><td className="px-3">{pct(s.directional_accuracy_pct)}</td><td className="px-3">{pct(s.empirical_p90_abs_error_pct??null)}</td></tr>)}</tbody></table></div>:<p>No comparable realized forecasts yet. Generate All &amp; Compare forecasts and evaluate after their target dates pass.</p>}
      <p className="mt-3">Normalized MAE is absolute close error divided by the origin close. Baseline predicts the origin close. Direction compares the sign of each predicted and realized move. The comparison requires all four models on matching stock, origin, target, horizon and regime. Historical P90 absolute error is descriptive, not a calibrated prediction interval.</p>
    </div>
    <div className="fs-research-card overflow-hidden"><div className="fs-eyebrow">04 / AUDIT TRAIL</div><h3>Recent immutable predictions</h3>
      {data.recent.length?<div className="overflow-x-auto"><table className="w-full text-left text-sm whitespace-nowrap"><thead><tr>{['Symbol / Model','Issued','Target','Forecast close','Actual close','Absolute error','State'].map(s=><th key={s} className="px-3 py-3 fs-muted">{s}</th>)}</tr></thead><tbody>{data.recent.map((r,i)=><tr key={r.symbol+r.model+r.origin_date+r.target_date+i} className="border-t border-slate-200 dark:border-slate-700"><td className="px-3 py-3 font-medium">{r.symbol} / {models[r.model]||r.model}{r.policy&&<div className="fs-muted text-xs">{Object.entries(r.policy.weights).map(([m,w])=>models[m]+' '+(w*100).toFixed(1)+'%').join(' · ')}</div>}</td><td className="px-3">{new Date(r.issued_at).toLocaleDateString()}</td><td className="px-3">{r.target_date}</td><td className="px-3">{inr(r.predicted_close)}</td><td className="px-3">{inr(r.actual_close)}</td><td className="px-3">{inr(r.actual_close===null?null:Math.abs(r.actual_close-r.predicted_close))}</td><td className="px-3">{r.actual_close===null?'Unresolved':'Evaluated'}</td></tr>)}</tbody></table></div>:<p>No eligible stored predictions in this scope.</p>}
      <p className="mt-3">Shows up to 40 recent records. Outcomes are never fabricated or shifted to another trading date. Non-trading dates may remain unresolved.</p>
    </div></>:<div className="fs-empty"><h2>{loading?'Loading prediction memory…':'Your track record starts here.'}</h2><p>Generate forecasts from the research terminal, then load Cortex to see stored predictions. Real scores appear only after observed outcomes are available.</p></div>}
  </div>
}
