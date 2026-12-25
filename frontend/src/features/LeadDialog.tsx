import { useEffect, useState, type FormEvent } from 'react'
import { Building2, CalendarDays, Mail, Pencil, Phone, PhoneCall, Tag, UserRound } from 'lucide-react'
import { Avatar, capitalize, DateStamp, Dialog, Loading, Problem, Source, StatusPill } from '../components/ui'
import type { LeadAction } from '../layouts/Workspace'
import {
  api, ApiError, errorMessage, outcomes, sources, statuses,
  type LeadDetail, type LeadFields, type NewCall,
} from '../services/api'

type Props = {
  id: string | undefined
  initialAction: LeadAction
  close: () => void
  onCreate: () => void
  onEdit: () => void
  onCall: () => void
  onLimit: () => void
}

const historyLimit = 25

export function LeadDialog({ id, initialAction, close, onCreate, onEdit, onCall, onLimit }: Props) {
  const [lead, setLead] = useState<LeadDetail>()
  const [action, setAction] = useState(initialAction)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!id) return
    const controller = new AbortController()
    const { signal } = controller
    api.lead(id, signal).then(detail => {
      if (!signal.aborted) setLead(detail)
    }, reason => {
      if (!signal.aborted) setError(errorMessage(reason))
    })
    return () => controller.abort()
  }, [id, attempt])

  function changeAction(next: LeadAction) {
    setError('')
    setAction(next)
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) ?? '').trim()
    setBusy(true)
    setError('')
    try {
      if (lead && action === 'call') {
        const call = await api.logCall(lead.id, { outcome: value('outcome') as NewCall['outcome'], note: value('note') })
        setLead({ ...lead, calls: [call, ...lead.calls].slice(0, historyLimit) })
        changeAction('view')
        onCall()
      } else {
        const fields: LeadFields = {
          name: value('name'), email: value('email'), company: value('company'), phone: value('phone'),
          source: value('source') as LeadFields['source'], status: value('status') as LeadFields['status'],
        }
        if (!fields.name) {
          setError('Enter a name for this lead.')
          return
        }
        if (lead) {
          const changes = Object.fromEntries(Object.entries(fields).filter(([key, next]) => lead[key as keyof LeadFields] !== next))
          if (Object.keys(changes).length > 0) {
            const updated = await api.editLead(lead.id, changes)
            setLead({ ...updated, calls: lead.calls })
            onEdit()
          }
          changeAction('view')
        } else {
          await api.createLead(fields)
          onCreate()
        }
      }
    } catch (reason) {
      setError(errorMessage(reason))
      if (reason instanceof ApiError && reason.code === 'plan_limit') onLimit()
    } finally {
      setBusy(false)
    }
  }

  function footer(label: string) {
    return (
      <>
        {error && <Problem message={error} />}
        <footer className="form-actions">
          <button className="button" type="button" disabled={busy}
            onClick={lead ? () => changeAction('view') : close}>Cancel</button>
          <button className="button primary" type="submit" disabled={busy}>{busy ? 'Saving…' : label}</button>
        </footer>
      </>
    )
  }

  const title = !id ? 'Create lead' : action === 'edit' ? 'Edit lead' : 'Lead details'
  return (
    <Dialog kind={id ? 'drawer' : 'modal'} label={title} close={close} busy={busy}>
      {id && !lead
        ? error
          ? <Problem message={error} retry={() => { setError(''); setAttempt(value => value + 1) }} />
          : <Loading label="Loading lead…" />
        : !lead || action === 'edit'
          ? (
            <form className="lead-form form-grid" autoComplete="off" onSubmit={submit}>
              <fieldset className="form-grid" disabled={busy}>
                <label>Name<input name="name" maxLength={200} required data-initial autoFocus defaultValue={lead?.name} placeholder="Full name" /></label>
                <label>Email<input name="email" type="email" maxLength={254} defaultValue={lead?.email} placeholder="name@company.com" /></label>
                <div className="field-pair">
                  <label>Company<input name="company" maxLength={200} defaultValue={lead?.company} placeholder="Company name" /></label>
                  <label>Phone<input name="phone" type="tel" maxLength={40} defaultValue={lead?.phone} placeholder="Phone number" /></label>
                </div>
                <div className="field-pair">
                  <label>Status
                    <select name="status" defaultValue={lead?.status ?? 'new'}>
                      {statuses.map(status => <option value={status} key={status}>{capitalize(status)}</option>)}
                    </select>
                  </label>
                  <label>Source
                    <select name="source" defaultValue={lead?.source ?? 'Website'}>
                      {sources.map(source => <option key={source}>{source}</option>)}
                    </select>
                  </label>
                </div>
              </fieldset>
              {footer(lead ? 'Save changes' : 'Create lead')}
            </form>
          )
          : (
            <div className="lead-details">
              <div className="identity">
                <Avatar name={lead.name} />
                <div>
                  <h3>{lead.name}</h3>
                  <StatusPill status={lead.status} />
                </div>
                {action === 'view' && (
                  <button className="button small" onClick={() => changeAction('edit')}><Pencil size={14} />Edit</button>
                )}
              </div>
              <dl className="properties">
                <dt><Mail />Email</dt>
                <dd>{lead.email ? <a href={`mailto:${lead.email}`}>{lead.email}</a> : '—'}</dd>
                <dt><Phone />Phone</dt>
                <dd>{lead.phone ? <a href={`tel:${lead.phone}`}>{lead.phone}</a> : '—'}</dd>
                <dt><Building2 />Company</dt><dd>{lead.company || '—'}</dd>
                <dt><Tag />Source</dt><dd><Source source={lead.source} /></dd>
                <dt><UserRound />Owner</dt><dd>{lead.owner}</dd>
                <dt><CalendarDays />Added</dt><dd><DateStamp value={lead.created_at} /></dd>
              </dl>
              <section className="history">
                <header>
                  <h3>Call history</h3>
                  {action === 'view' &&
                    <button className="button primary small" onClick={() => changeAction('call')}><Phone size={14} />Log call</button>}
                </header>
                {action === 'call' && (
                  <form className="call-form form-grid" onSubmit={submit} autoComplete="off">
                    <label>Outcome
                      <select name="outcome" autoFocus disabled={busy}>
                        {outcomes.map(outcome => <option key={outcome}>{outcome}</option>)}
                      </select>
                    </label>
                    <label>Notes<textarea name="note" rows={3} maxLength={2000} disabled={busy} placeholder="Add call notes…" /></label>
                    {footer('Save call')}
                  </form>
                )}
                {lead.calls.length === 0 && action === 'view' && <p className="no-calls">No calls logged yet.</p>}
                {lead.calls.length === historyLimit && <p className="no-calls">Showing the latest {historyLimit} calls.</p>}
                <ol className="calls" aria-live="polite">
                  {lead.calls.map(call => (
                    <li key={call.id}>
                      <span className="call-icon"><PhoneCall size={15} /></span>
                      <div>
                        <strong>{call.outcome}</strong>
                        <div className="call-meta">{call.actor} · <DateStamp value={call.created_at} withTime /></div>
                        {call.note && <p>{call.note}</p>}
                      </div>
                    </li>
                  ))}
                </ol>
              </section>
            </div>
          )}
    </Dialog>
  )
}
