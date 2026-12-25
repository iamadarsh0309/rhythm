import { CircleAlert, Gauge, RefreshCw, UserRound, UsersRound } from 'lucide-react'
import { capitalize, Loading, Problem } from '../components/ui'
import type { Usage } from '../services/api'

function capacity(used: number, limit: number) {
  if (used >= limit) return 'full'
  if (used >= limit * 0.95) return 'critical'
  return used >= limit * 0.8 ? 'near' : ''
}

export function LeadLimit({ usage, showPlan }: { usage: Usage; showPlan: () => void }) {
  const remaining = usage.limits.leads - usage.used.leads
  const state = capacity(usage.used.leads, usage.limits.leads)
  if (!state) return null
  return (
    <div className={`warning ${state}`} role="status">
      <CircleAlert size={17} />
      <span>{remaining <= 0
        ? 'Lead limit reached. You can still edit leads and log calls.'
        : `${state === 'critical' ? 'Almost full. ' : ''}${remaining} more ${remaining === 1 ? 'lead' : 'leads'} available on this plan.`}</span>
      <button className="text-button" onClick={showPlan}>Plan &amp; usage</button>
    </div>
  )
}

type UsageResult = { loading: boolean; data: Usage | undefined; error: string | undefined; retry: () => void }

export function Plan({ usage, workspace }: { usage: UsageResult; workspace: string }) {
  const { data, error, retry, loading } = usage
  return (
    <section className="plan-page">
      <header className="page-header">
        <h1>Plan &amp; usage</h1>
        <button className="button" disabled={loading} onClick={retry}><RefreshCw size={16} />Refresh</button>
      </header>
      {loading && <Loading label="Loading usage…" />}
      {error && <Problem message={error} retry={retry} />}
      {data && (
        <div className="plan-card">
          <div className="plan-title">
            <h2>{workspace}</h2><span className="plan-tag">{capitalize(data.plan)} plan</span>
          </div>
          {(['leads', 'users'] as const).map(key => {
            const used = data.used[key]
            const limit = data.limits[key]
            const state = capacity(used, limit)
            const Icon = key === 'leads' ? UsersRound : UserRound
            return (
              <div key={key} className={`metric ${state}`}>
                <div className="metric-row">
                  <Icon size={18} /><strong>{capitalize(key)}</strong>
                  <span>{used.toLocaleString()} of {limit.toLocaleString()}</span>
                </div>
                <progress aria-label={`${key} used`} max={limit || 1} value={used} />
                {state && <p>{state === 'full'
                  ? `No more ${key} can be added. Ask your workspace administrator for more capacity.`
                  : state === 'critical'
                    ? `At least 95% of the ${key} limit is in use. Ask your workspace administrator for more capacity.`
                    : `Approaching the ${key} limit. Ask your workspace administrator about capacity.`}</p>}
              </div>
            )
          })}
          <div className="metric">
            <div className="metric-row">
              <Gauge size={18} /><strong>Request limit</strong>
              <span>{data.limits.requests_per_minute.toLocaleString()} per minute</span>
            </div>
            <p>If you reach this limit, wait a minute before trying again.</p>
          </div>
        </div>
      )}
    </section>
  )
}
