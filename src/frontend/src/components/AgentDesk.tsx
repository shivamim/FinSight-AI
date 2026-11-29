import { useEffect, useRef, useState } from 'react'
import api, {getBetaToken} from '../api/client'

type Report = {symbol:string;model:string;generated_at:string;question:string;status:'complete'|'partial'|'unavailable';reports:{id:string;name:string;status:string;text:string}[];summary:string|null;warning:string|null;evidence:Record<string,unknown>}
type Job = {status:'pending'|'running'|'done'|'error';progress:string;result:Report|null;error:string|null}
type Config = {configured:boolean;requires_token:boolean;model:string}
const roles=[['Forecast strategist','Price path & classifier signals'],['Technical analyst','Indicators & market structure'],['Quantitative reviewer','Model disagreement & error'],['Risk officer','Volatility, drawdown & limitations'],['Research supervisor','Consensus & conflicting evidence']]
const sources=[['E1','Historical market data and regime'],['E2','Neural forecast and classifier results'],['E3','Derived risk and model disagreement'],['E4','Data gaps and limitations'],['E5','Cortex prospective model reliability']]
function message(e:unknown){const detail=(e as {response?:{data?:{detail?:unknown}}})?.response?.data?.detail;return typeof detail==='string'?detail:'Research service unavailable. Check the backend and try again.'}

export default function AgentDesk({forecastId}:{forecastId:string|null}){
  const [config,setConfig]=useState<Config|null>(null)
  const [question,setQuestion]=useState('')
  const [token,setToken]=useState(getBetaToken)
  const [busy,setBusy]=useState(false)
  const [progress,setProgress]=useState('')
  const [report,setReport]=useState<Report|null>(null)
  const [error,setError]=useState('')
  const generation=useRef(0)
  const locked=useRef(false)
  const mounted=useRef(true)
  const timer=useRef<ReturnType<typeof setTimeout>|null>(null)
  useEffect(()=>{
    mounted.current=true
    let active=true
    api.get<Config>('/research/status').then(({data})=>{if(active)setConfig(data)}).catch(e=>{if(active)setError(message(e))})
    return ()=>{active=false;mounted.current=false;generation.current++;if(timer.current)clearTimeout(timer.current);locked.current=false}
  },[])
  const run=async()=>{
    if(!forecastId||locked.current||!config?.configured)return
    locked.current=true
    const id=++generation.current
    const alive=()=>mounted.current&&generation.current===id
    setBusy(true);setError('');setReport(null);setProgress('Connecting to research service')
    const headers=token?{'X-Research-Token':token}:{}
    const finish=()=>{if(alive()){setBusy(false);locked.current=false}}
    try{
      const {data}=await api.post<{job_id:string}>('/research/jobs',{forecast_job_id:forecastId,question:question.trim()},{headers})
      if(!alive())return
      let failures=0,polls=0
      const poll=async()=>{
        if(!alive())return
        try{
          const {data:job}=await api.get<Job>('/research/jobs/'+encodeURIComponent(data.job_id),{headers})
          if(!alive())return
          failures=0;setProgress(job.progress)
          if(job.status==='done'){setReport(job.result);finish();return}
          if(job.status==='error'){setError(job.error||'Research failed.');finish();return}
        }catch(e){
          if(!alive())return
          if(++failures>=3){setError(message(e));finish();return}
        }
        if(++polls>=120){setError('Research polling timed out. Repeat the same request to reconnect.');finish();return}
        if(alive())timer.current=setTimeout(poll,2500)
      }
      void poll()
    }catch(e){if(alive()){setError(message(e));finish()}}
  }
  const exportReport=()=>{
    if(!report)return
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}))
    const a=document.createElement('a');a.href=url;a.download='finsight-research-'+report.symbol+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
  return <section className="space-y-4">
    <div className="fs-agent-hero">
      <div className="fs-eyebrow"><span className="fs-dot"/> AGENTIC INTELLIGENCE / RESEARCH COUNCIL</div>
      <h2>Five minds. One research brief<span className="fs-accent">.</span></h2>
      <p>Four AI specialists examine quantitative evidence, then a supervisor reconciles their findings. The neural engine remains the source of every price forecast.</p>
      <div className="fs-agent-model">{config?.configured?'GROQ / '+config.model:config?'GROQ / NOT CONFIGURED':'CHECKING RESEARCH SERVICE'}</div>
      <div className="fs-agent-pipeline">{roles.map(([name,detail],i)=><div key={name}><span>0{i+1}</span><strong>{name}</strong><small>{detail}</small></div>)}</div>
    </div>
    <div className="fs-research-card space-y-3">
      <label className="fs-eyebrow" htmlFor="research-question">OPTIONAL RESEARCH QUESTION</label>
      <textarea id="research-question" maxLength={400} rows={2} value={question} disabled={busy} onChange={e=>setQuestion(e.target.value)} placeholder="What explains model disagreement? How risky is the projected move?" className="fs-agent-input"/>
      <div className="fs-muted text-xs">{question.length}/400 · Uses completed forecast evidence, not live news or fundamentals.</div>
      {config?.requires_token&&!getBetaToken()&&<label className="block text-sm">Research access token<input className="fs-agent-input mt-2" type="password" autoComplete="off" value={token} disabled={busy} onChange={e=>setToken(e.target.value)} placeholder="Server-issued access token"/></label>}
      {!forecastId&&<p>Generate a completed forecast first. Choose All &amp; Compare for cross-model research.</p>}
      {config&&!config.configured&&<p>Configure GROQ_API_KEY on the backend (and RESEARCH_ACCESS_TOKEN on Render). The quantitative dashboard remains available.</p>}
      <button className="fs-agent-run" disabled={busy||!forecastId||!config?.configured||(config.requires_token&&!token.trim())} onClick={()=>void run()}>{busy?'Research in progress…':'Generate agentic research'}</button>
      {busy&&<div role="status" aria-live="polite" className="fs-agent-progress"><span className="fs-agent-spinner"/>{progress}</div>}
      {error&&<p role="alert" className="text-red-600 dark:text-red-400">{error}</p>}
    </div>
    {report&&<div className="space-y-3" aria-live="polite">
      <div className="fs-research-card fs-agent-summary">
        <div className="fs-eyebrow">05 / SUPERVISOR REVIEW · {report.status.toUpperCase()}</div>
        <h3>{report.symbol} — research synthesis</h3>
        <small className="fs-muted">{new Date(report.generated_at).toLocaleString()} · {report.model}</small>
        {report.warning&&<p className="mt-3">{report.warning}</p>}
        {report.summary&&<p className="fs-agent-output mt-3">{report.summary}</p>}
        <button className="fs-agent-secondary mt-3" onClick={exportReport}>Export research &amp; evidence (JSON)</button>
      </div>
      <div className="fs-research-grid">{report.reports.map((r,i)=><article className="fs-research-card" key={r.id}><div className="fs-eyebrow">0{i+1} / {r.status.toUpperCase()}</div><h3>{r.name}</h3><p className="fs-agent-output">{r.text}</p></article>)}</div>
      <div className="fs-research-card"><h3>Evidence register</h3>{sources.map(([id,label])=><details key={id} className="fs-agent-source"><summary>[{id}] {label}</summary><pre>{JSON.stringify(report.evidence[id],null,2)}</pre></details>)}<p className="mt-3">AI commentary may contain errors. Verify claims against the evidence. No live trade execution or personalized investment advice.</p></div>
    </div>}
  </section>
}
