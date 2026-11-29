import { useState, useEffect } from 'react'
import { pollJob } from '../api/client'
import type { JobResponse } from '../types'
export function useJob(jobId: string | null) {
  const [job, setJob] = useState<JobResponse | null>(null)
  useEffect(() => {
    setJob(null)
    if (!jobId) return
    let cancelled = false
    let timer: ReturnType<typeof setTimeout>
    let failures = 0
    const tick = async () => {
      try {
        const res = await pollJob(jobId)
        if (cancelled) return
        failures = 0
        setJob(res)
        if (res.status === 'done' || res.status === 'error') return
      } catch (e: any) {
        if (cancelled) return
        if (e?.response?.status === 404 || ++failures >= 10) {
          setJob({ job_id:jobId, status:'error', progress:'Polling stopped', description:'Forecast job unavailable', result:null, error:'The job could not be retrieved. It may have expired or the backend is unavailable. Please try again.', created_at:new Date().toISOString() })
          return
        }
      }
      timer = setTimeout(tick, 3000)
    }
    void tick()
    return () => { cancelled = true; clearTimeout(timer) }
  }, [jobId])
  return job?.job_id === jobId ? job : null
}
