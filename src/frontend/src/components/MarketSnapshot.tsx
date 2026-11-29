import type { ForecastResult, AllForecastResult, SingleForecastResult, RegimeAnalysisResult } from '../types'
type Props = { result: ForecastResult | null; analysis: RegimeAnalysisResult | null }
const inr = (x: number | undefined) => x !== undefined && Number.isFinite(x) ? x.toLocaleString('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2}) : '—'
const pct = (x: number | undefined) => x !== undefined && Number.isFinite(x) ? (x>0?'+':'')+x.toFixed(2)+'%' : '—'
export default function MarketSnapshot({result,analysis}:Props) {
  const history = (result?.historical ?? analysis?.historical ?? []).filter(x=>Number.isFinite(x.close)).slice().sort((a,b)=>a.date.localeCompare(b.date))
  const last = history[history.length-1]
  const prev = history[history.length-2]
  const all = result?.algorithm === 'all' ? result as AllForecastResult : null
  const single = result && !all ? result as SingleForecastResult : null
  const days = all ? all.algo_forecasts[all.best_algo] ?? [] : single?.forecast ?? []
  const end = days[days.length-1]
  const change = last && prev && prev.close > 0 ? (last.close/prev.close-1)*100 : undefined
  const projected = end && last && last.close > 0 ? (end.close/last.close-1)*100 : undefined
  const regime = result?.regime ?? analysis?.regime
  return <div className="fs-overview mb-4" aria-label="Market snapshot">
    <div className="fs-stat"><span>Historical close</span><strong>{inr(last?.close)}</strong><small>{last?.date ?? 'No historical record'}</small></div>
    <div className="fs-stat"><span>Last session change</span><strong className={change===undefined?'':change>=0?'text-emerald-600 dark:text-emerald-400':'text-red-600 dark:text-red-400'}>{pct(change)}</strong><small>From previous historical close</small></div>
    <div className="fs-stat"><span>Forecast final close</span><strong>{inr(end?.close)}</strong><small>{end ? end.date+' · '+pct(projected)+' implied change' : 'Run a model to calculate'}</small></div>
    <div className="fs-stat"><span>Detected regime</span><strong>{regime?.regime ?? '—'}</strong><small>{all?'Selected by reported RMSE: '+all.best_algo.toUpperCase():single?.display_name ?? 'Market structure analysis'}</small></div>
  </div>
}
