import ThemeToggle from './ThemeToggle'
import type { Theme } from '../hooks/useTheme'
import { Database, LineChart, BrainCircuit } from 'lucide-react'
export type Page = 'home' | 'cache' | 'cortex'
interface Props { theme: Theme; onToggleTheme: () => void; page: Page; onNavigate: (page: Page) => void }
export default function Navbar({ theme, onToggleTheme, page, onNavigate }: Props) {
  return <header className="fs-nav">
    <div className="fs-nav-inner">
      <button className="fs-brand" onClick={() => onNavigate('home')} aria-label="FinSight AI home">
        <span className="fs-logo"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 18V6h18M3 12h11M10 18l5-5 3 3 4-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg></span>
        <span>FinSight<span className="fs-accent"> AI</span><small>MARKET INTELLIGENCE</small></span>
      </button>
      <nav className="fs-nav-links" aria-label="Workspace">
        <button aria-current={page === 'home' ? 'page' : undefined} className={page === 'home' ? 'active' : ''} onClick={() => onNavigate('home')}><LineChart size={16}/> <span>Research terminal</span></button>
        <button aria-current={page === 'cortex' ? 'page' : undefined} className={page === 'cortex' ? 'active' : ''} onClick={() => onNavigate('cortex')}><BrainCircuit size={16}/> <span>Cortex</span></button>
        <button aria-current={page === 'cache' ? 'page' : undefined} className={page === 'cache' ? 'active' : ''} onClick={() => onNavigate('cache')}><Database size={16}/> <span>Model vault</span></button>
      </nav>
      <div className="fs-nav-end"><span className="fs-market-tag"><span className="fs-dot"/> NSE / INDIA</span><ThemeToggle theme={theme} onToggle={onToggleTheme}/></div>
    </div>
  </header>
}
