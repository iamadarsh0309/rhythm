import { useEffect, useState } from 'react'
import { Building2, ChartPie, LogOut, Menu, RefreshCw, UsersRound, X } from 'lucide-react'
import { Avatar, Brand, capitalize, Dialog, Problem } from '../components/ui'
import { Leads } from '../features/Leads'
import { Plan } from '../features/Plan'
import { useResource } from '../hooks/useResource'
import { api, errorMessage, statuses, type Account, type LeadQuery } from '../services/api'

export type LeadAction = 'view' | 'edit' | 'call'
type Route = { usage: boolean; id?: string; action: LeadAction }

function readRoute(): Route {
  const params = new URLSearchParams(window.location.search)
  const id = params.get('lead')
  if (id && /^[\da-f]{8}-(?:[\da-f]{4}-){3}[\da-f]{12}$/i.test(id)) {
    return { usage: false, id, action: 'view' }
  }
  return { usage: params.get('view') === 'usage', action: 'view' }
}

const initialQuery: LeadQuery = { q: '', status: '', sort: '-created_at', page: 1 }

export function Workspace({ account, onLogout }: { account: Account; onLogout: () => void }) {
  const [route, setRoute] = useState(readRoute)
  const [query, setQuery] = useState(initialQuery)
  const [menuOpen, setMenuOpen] = useState(false)
  const [signingOut, setSigningOut] = useState(false)
  const [error, setError] = useState('')
  const [offline, setOffline] = useState(!navigator.onLine)
  const health = useResource(api.health)
  const usage = useResource(api.usage)
  const connected = health.data?.status === 'ok' && health.data.database === 'ok'

  useEffect(() => {
    function onPop() { setRoute(readRoute()); setMenuOpen(false) }
    function onOffline() { setOffline(true) }
    function onOnline() { setOffline(false); health.retry() }
    window.addEventListener('popstate', onPop)
    window.addEventListener('offline', onOffline)
    window.addEventListener('online', onOnline)
    return () => {
      window.removeEventListener('popstate', onPop)
      window.removeEventListener('offline', onOffline)
      window.removeEventListener('online', onOnline)
    }
  }, [health.retry])

  useEffect(() => {
    document.title = `${route.usage ? 'Plan & usage' : 'Leads'} · CRM2`
    return () => { document.title = 'CRM2' }
  }, [route.usage])

  function navigate(search: string, action: LeadAction = 'view') {
    setMenuOpen(false)
    if (search === window.location.search) return
    window.history.pushState({ fromWorkspace: true }, '', window.location.pathname + search)
    setRoute({ ...readRoute(), action })
  }

  function closeDetail() {
    if (window.history.state?.fromWorkspace) {
      window.history.back()
    } else {
      window.history.replaceState(null, '', window.location.pathname)
      setRoute(readRoute())
    }
  }

  function showLeads(status: LeadQuery['status']) {
    setQuery(current => current.status === status && current.page === 1 ? current : { ...current, status, page: 1 })
    navigate('')
  }

  async function logout() {
    if (signingOut) return
    setSigningOut(true)
    setError('')
    try {
      await api.logout()
      onLogout()
    } catch (reason) {
      setError(errorMessage(reason))
      setSigningOut(false)
    }
  }

  const showPlan = () => navigate('?view=usage')
  const { workspace, user } = account
  const sidebar = (
    <div className="sidebar-inner">
      <div className="sidebar-top">
        <Brand />
        {menuOpen && <button className="icon-button" onClick={() => setMenuOpen(false)} aria-label="Close menu"><X size={20} /></button>}
      </div>
      <div className="workspace-card">
        <Building2 size={17} aria-hidden="true" />
        <strong className="truncate">{workspace.name}</strong>
        <span className="plan-tag">{capitalize(usage.data?.plan ?? workspace.plan)}</span>
      </div>
      <nav aria-label="Workspace">
        <h2>Workspace</h2>
        <button onClick={() => showLeads('')} aria-current={!route.usage && !query.status ? 'page' : undefined}>
          <UsersRound size={18} /> Leads
        </button>
        <button onClick={showPlan} aria-current={route.usage ? 'page' : undefined}>
          <ChartPie size={18} /> Plan &amp; usage
        </button>
        <h2>Quick views</h2>
        {statuses.map(status => (
          <button key={status} onClick={() => showLeads(status)}
            aria-current={!route.usage && query.status === status ? 'page' : undefined}>
            <span className={`view-dot ${status}`}><span className="dot" /></span>
            {capitalize(status)}
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        {error && <Problem message={error} />}
        <div className={`connection ${offline || (!connected && !health.loading) ? 'down' : ''}`} role="status">
          <span className="dot" />
          {offline ? 'Offline' : health.loading ? 'Connecting…' : connected ? 'Connected' : 'Service unavailable'}
          {!offline && !health.loading && !connected &&
            <button className="icon-button" aria-label="Check connection" onClick={health.retry}><RefreshCw size={14} /></button>}
        </div>
        <div className="profile">
          <Avatar name={user.name} />
          <div className="profile-name">
            <strong className="truncate">{user.name}</strong>
            <span className="truncate">@{user.username}</span>
            <span className="truncate">{capitalize(user.role)}</span>
          </div>
          <button className="icon-button" aria-label="Sign out" title="Sign out" disabled={signingOut} onClick={logout}>
            <LogOut size={17} />
          </button>
        </div>
      </div>
    </div>
  )

  return (
    <div className="workspace">
      <aside className="sidebar">{sidebar}</aside>
      <div className="mobile-bar">
        <button className="icon-button" onClick={() => setMenuOpen(true)} aria-label="Open menu"><Menu size={21} /></button>
        <Brand />
      </div>
      {menuOpen && <Dialog kind="menu" label="Navigation" close={() => setMenuOpen(false)}>{sidebar}</Dialog>}
      <main className="canvas">
        {route.usage
          ? <Plan usage={usage} workspace={workspace.name} />
          : <Leads
              query={query}
              setQuery={setQuery}
              resetQuery={() => setQuery({ ...initialQuery })}
              usage={usage.data}
              refreshUsage={usage.retry}
              showPlan={showPlan}
              selectedId={route.id}
              action={route.action}
              open={(id, action) => navigate(`?lead=${encodeURIComponent(id)}`, action)}
              close={closeDetail}
            />}
      </main>
    </div>
  )
}
