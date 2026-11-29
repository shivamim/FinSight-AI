import { useState } from 'react'
import BetaGate from './components/BetaGate'
import Navbar, { type Page } from './components/Navbar'
import Home    from './pages/Home'
import CacheDashboard from './pages/CacheDashboard'
import Cortex from './pages/Cortex'
import { Toaster } from 'react-hot-toast'
import { useTheme } from './hooks/useTheme'
import OfflineBanner from './components/OfflineBanner'
import ErrorBoundary  from './components/ErrorBoundary'

export default function App() {
  const { theme, toggleTheme } = useTheme()
  const [page, setPage] = useState<Page>('home')

  return (
    <BetaGate><div className="fs-app min-h-screen font-sans">
      <Toaster
        position="top-right"
        toastOptions={{
          style: theme === 'dark'
            ? { background: '#1e293b', color: '#f1f5f9', border: '1px solid #334155' }
            : { background: '#ffffff', color: '#0f172a', border: '1px solid #e2e8f0' },
        }}
      />
      <Navbar theme={theme} onToggleTheme={toggleTheme} page={page} onNavigate={setPage} />
      <OfflineBanner />
      <ErrorBoundary label="The application hit an unexpected error. Please refresh the page.">
        <div hidden={page !== 'home'}><Home /></div>
        {page === 'cache' && <CacheDashboard />}
        {page === 'cortex' && <Cortex />}
      </ErrorBoundary>
    </div></BetaGate>
  )
}





