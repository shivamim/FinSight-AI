import { useEffect, useState } from 'react'
import api, {setBetaToken} from '../api/client'
export default function BetaGate({children}:{children:React.ReactNode}){
  const [status,setStatus]=useState<{required:boolean;configured:boolean}|null>(null)
  const [unlocked,setUnlocked]=useState(false)
  const [token,setToken]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function check(){
    setError('');setBusy(true)
    try{const {data}=await api.get('/access/status');setStatus(data);setUnlocked(!data.required&&data.configured)}
    catch{setError('The backend is unavailable. It may be starting up. Retry shortly.')}
    finally{setBusy(false)}
  }
  useEffect(()=>{void check()},[])
  async function unlock(){
    setError('');setBusy(true);setBetaToken(token.trim())
    try{await api.get('/access/check');setUnlocked(true);setToken('')}
    catch{setBetaToken('');setError('Access denied or backend unavailable. Check your token and retry.')}
    finally{setBusy(false)}
  }
  if(unlocked)return <>{children}{status?.required&&<div className="fs-workspace !pt-0"><button className="fs-agent-secondary" onClick={()=>{setBetaToken('');setToken('');setUnlocked(false)}}>Lock workspace</button></div>}</>
  return <main className="fs-app min-h-screen flex items-center justify-center p-5"><section className="fs-research-card w-full max-w-lg space-y-4"><div className="fs-eyebrow"><span className="fs-dot"/> FINSIGHT AI / PRIVATE BETA</div><h1 className="text-3xl font-semibold tracking-tight">Research terminal<span className="fs-accent">.</span></h1><p>Controlled access to neural forecasts, AI Council and Cortex prediction memory.</p>{status?.configured&&status.required?<form className="space-y-3" onSubmit={e=>{e.preventDefault();void unlock()}}><label className="block text-sm">Beta access token<input className="fs-agent-input mt-2" type="password" value={token} onChange={e=>setToken(e.target.value)} autoComplete="off" required /></label><button className="fs-agent-run" disabled={busy||!token.trim()}>{busy?'Verifying…':'Unlock workspace'}</button></form>:<><p>{status&&!status.configured?'The backend must be configured with a beta access token.':'Checking backend connection.'}</p><button className="fs-agent-secondary" onClick={()=>void check()} disabled={busy}>{busy?'Connecting…':'Retry connection'}</button></>}{error&&<p role="alert" className="text-red-600 dark:text-red-400">{error}</p>}<p className="text-xs fs-muted">Research only. No guaranteed returns or trade execution.</p></section></main>
}
