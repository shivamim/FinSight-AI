import type { ForecastResult, AllForecastResult, SingleForecastResult, RegimeAnalysisResult } from '../types'
type Props = { result: ForecastResult | null; analysis: RegimeAnalysisResult | null }
const money = (value: number) => Number.isFinite(value) ? value.toLocaleString('en-IN', {style:'currency',currency:'INR',maximumFractionDigits:2}) : 'Unavailable'
const percent = (value: number) => Number.isFinite(value) ? (value > 0 ? '+' : '') + value.toFixed(2) + '%' : 'Unavailable'
export default function ResearchBrief({ result, analysis }: Props) {
  const all = result?.algorithm === 'all' ? result as AllForecastResult : null
  const single = result && !all ? result as SingleForecastResult : null
  const days = all ? all.algo_forecasts[all.best_algo] ?? [] : single?.forecast ?? []
  const history = result?.historical ?? analysis?.historical ?? []
  const sorted = history.filter(x=>Number.isFinite(x.close)).slice().sort((a,b)=>a.date.localeCompare(b.date))
  const last = sorted[sorted.length - 1]
  const final = days[days.length-1]
  const change = last && final && last.close > 0 ? (final.close / last.close - 1) * 100 : NaN
  const regime = result?.regime ?? analysis?.regime
  const errors = all ? Object.entries(all.all_rmse).filter(([,v])=>Number.isFinite(v)).sort((a,b)=>a[1]-b[1]) : []
  const rmse = single?.rmse ?? errors[0]?.[1]
  const range = days.length ? Math.max(...days.map(x=>x.high))-Math.min(...days.map(x=>x.low)) : NaN
  const signals = days.map(x=>x.signal?.label).filter(Boolean)
  const counts = ['BUY','HOLD','SELL'].map(label=>label+' '+signals.filter(x=>x===label).length).join(' · ')
  const cards = [
    { id:'01 / FORECAST ANALYST', title:'Expected price path', metric: final ? money(final.close) : 'No forecast', detail: final && last ? 'Model-estimated final close for '+final.date+' versus historical close '+money(last.close)+' ('+last.date+'). Implied change: '+percent(change)+'.' : 'Run a forecast to estimate the final-session price and change.' },
    { id:'02 / MARKET STRUCTURE', title:'Regime analysis', metric: regime?.regime ?? 'Unavailable', detail: regime ? regime.description+' Recommended model: '+regime.recommended_model.toUpperCase()+'.' : 'No market regime returned.' },
    { id:'03 / MODEL ANALYST', title:'Model error', metric: rmse !== undefined && Number.isFinite(rmse) ? rmse.toPrecision(5) : 'Unavailable', detail: all ? 'Reported RMSE ranking: '+(errors.map(([k,v])=>k.toUpperCase()+' '+v.toPrecision(5)).join(' · ') || 'Unavailable') : 'RMSE is the model-reported error metric. Run all models to compare them; lower RMSE does not imply a profitable strategy.' },
    { id:'04 / RISK REVIEW', title:'Forecast range', metric: money(range), detail: days.length ? 'Difference between the maximum forecast high and minimum forecast low across returned sessions. This is not a confidence interval. Signals: '+(signals.length ? counts : 'Unavailable')+'.' : 'No forecast range or signals available. No calibrated probability or risk interval has been estimated.' }
  ]
  return <section className="space-y-4 animate-fadein"><div className="fs-result-header"><div className="fs-eyebrow">EVIDENCE-BASED RESEARCH / FOUR SPECIALISTS</div><h2 className="text-xl font-semibold mt-2">Research brief</h2><p className="fs-muted text-sm mt-1">Deterministic analysis of returned model and market data. No LLM-generated prices, news or trading recommendations.</p></div><div className="fs-research-grid">{cards.map(c=><article className="fs-research-card" key={c.id}><div className="fs-eyebrow">{c.id}</div><h3>{c.title}</h3><strong>{c.metric}</strong><p>{c.detail}</p></article>)}</div><div className="fs-research-note">Sources: historical OHLC records, forecast response, regime detector and reported error metrics. These modules do not independently validate the models, fetch news, or estimate calibrated uncertainty.</div></section>
}
