import { useState, useRef, useEffect } from 'react'
import { searchSymbols } from '../api/client'
import type { SymbolResult } from '../types'

interface Props {
  value:    string
  onChange: (symbol: string, name: string) => void
  onEnter?: () => void
  disabled?: boolean
}

export default function SymbolSearch({ value, onChange, onEnter, disabled }: Props) {
  const [query,    setQuery]    = useState(value)
  const [results,  setResults]  = useState<SymbolResult[]>([])
  const [open,     setOpen]     = useState(false)
  const [loading,  setLoading]  = useState(false)
  const timerRef                 = useRef<ReturnType<typeof setTimeout> | null>(null)
  const wrapRef                  = useRef<HTMLDivElement>(null)

  const request = useRef(0)
  useEffect(() => { setQuery(value); setOpen(false) }, [value])
  useEffect(() => () => { request.current++; if (timerRef.current) clearTimeout(timerRef.current) }, [])
  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const handleInput = (v: string) => {
    const id = ++request.current
    setQuery(v)
    setResults([])
    setLoading(false)
    if (timerRef.current) clearTimeout(timerRef.current)
    if (v.trim().length < 1) { setResults([]); setOpen(false); return }
    timerRef.current = setTimeout(async () => {
      setLoading(true)
      try {
        const res = await searchSymbols(v)
        if (id === request.current) { setResults(res); setOpen(true) }
      } catch { if (id === request.current) setOpen(false) } finally { if (id === request.current) setLoading(false) }
    }, 350)
  }

  const pick = (sym: SymbolResult) => {
    if (disabled) return
    request.current++
    if (timerRef.current) clearTimeout(timerRef.current)
    setLoading(false)
    setQuery(sym.symbol)
    setOpen(false)
    onChange(sym.symbol, sym.name)
  }

  return (
    <div ref={wrapRef} className="relative">
      <label className="block text-xs font-medium text-slate-500 dark:text-slate-400 mb-1.5">
        NSE Symbol
      </label>
      <div className="relative">
        <input
          type="text"
          disabled={disabled}
          value={query}
          onChange={e => handleInput(e.target.value)}
          onFocus={() => results.length > 0 && setOpen(true)}
          onKeyDown={e => {
            if (e.key === 'Enter') {
              setOpen(false)
              if (results.length > 0) pick(results[0])
              else if (query === value) onEnter?.()
            } else if (e.key === 'Escape') {
              setOpen(false)
            }
          }}
          placeholder="e.g. INFY, TCS, SBIN…"
          className="w-full bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-3 py-2.5
                     text-sm text-slate-900 dark:text-white placeholder-slate-400 dark:placeholder-slate-500 outline-none
                     focus:border-teal-500 focus:ring-1 focus:ring-teal-500/40 transition"
        />
        {loading && (
          <span className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 animate-spin text-base">
            ⟳
          </span>
        )}
      </div>

      {open && results.length > 0 && (
        <ul className="absolute z-50 w-full mt-1 max-h-56 overflow-y-auto
                        bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg shadow-xl">
          {results.map(sym => (
            <li
              key={sym.symbol}
              onMouseDown={() => pick(sym)}
              className="px-3 py-2 cursor-pointer hover:bg-slate-100 dark:hover:bg-slate-700 flex items-baseline gap-2"
            >
              <span className="font-mono text-sm font-semibold text-teal-500 dark:text-teal-400">{sym.symbol}</span>
              <span className="text-xs text-slate-500 dark:text-slate-400 truncate">{sym.name}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

