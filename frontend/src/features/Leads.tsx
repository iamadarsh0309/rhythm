import { useCallback, useEffect, useRef, useState, type Dispatch, type SetStateAction } from 'react'
import {
  ArrowDown, ArrowUp, ArrowUpDown, ChevronDown, ChevronLeft, ChevronRight, CircleCheck, Ellipsis,
  Eye, ListFilter, Pencil, Phone, Plus, Search, UsersRound, X,
} from 'lucide-react'
import { Avatar, capitalize, DateStamp, Loading, Problem, Source, StatusPill } from '../components/ui'
import { useResource } from '../hooks/useResource'
import type { LeadAction } from '../layouts/Workspace'
import { api, statuses, type Lead, type LeadQuery, type Sort, type Usage } from '../services/api'
import { LeadDialog } from './LeadDialog'
import { LeadLimit } from './Plan'

const sortLabels: Record<Sort, string> = {
  '-created_at': 'Newest first',
  created_at: 'Oldest first',
  '-updated_at': 'Recently updated',
  updated_at: 'Least recently updated',
  name: 'Name A–Z',
  '-name': 'Name Z–A',
}

type OpenLead = (id: string, action: LeadAction) => void
type LeadsProps = {
  query: LeadQuery
  setQuery: Dispatch<SetStateAction<LeadQuery>>
  resetQuery: () => void
  usage: Usage | undefined
  refreshUsage: () => void
  showPlan: () => void
  selectedId: string | undefined
  action: LeadAction
  open: OpenLead
  close: () => void
}

export function Leads({
  query, setQuery, resetQuery, usage, refreshUsage, showPlan, selectedId, action, open, close,
}: LeadsProps) {
  const [search, setSearch] = useState(query.q)
  const [creating, setCreating] = useState(false)
  const [created, setCreated] = useState(false)
  const searchField = useRef<HTMLInputElement>(null)
  const load = useCallback((signal: AbortSignal) => api.leads(query, signal), [query])
  const { data: page, loading: pending, error, retry } = useResource(load)
  const full = !!usage && usage.used.leads >= usage.limits.leads
  const lastPage = page ? Math.max(1, Math.ceil(page.count / page.page_size)) : 1
  const outOfRange = page?.results.length === 0 && query.page > lastPage
  const data = outOfRange ? undefined : page
  const loading = pending || outOfRange

  useEffect(() => {
    if (outOfRange) {
      setQuery(current => current === query ? { ...current, page: lastPage } : current)
    }
  }, [outOfRange, lastPage, query, setQuery])

  useEffect(() => {
    const q = search.trim()
    if (query.q === q) return
    const timer = window.setTimeout(() => {
      setQuery(previous => ({ ...previous, q, page: 1 }))
    }, 350)
    return () => window.clearTimeout(timer)
  }, [search, query.q, setQuery])

  useEffect(() => {
    function shortcut(event: KeyboardEvent) {
      if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey || document.querySelector('dialog[open]')) return
      if (event.target instanceof HTMLElement && event.target.closest('input, textarea, select, [contenteditable]')) return
      event.preventDefault()
      searchField.current?.focus()
    }
    window.addEventListener('keydown', shortcut)
    return () => window.removeEventListener('keydown', shortcut)
  }, [])

  useEffect(() => {
    if (!created) return
    const timer = window.setTimeout(() => setCreated(false), 3000)
    return () => window.clearTimeout(timer)
  }, [created])

  function filter(fields: Partial<LeadQuery>) {
    setQuery({ ...query, page: 1, q: search.trim(), ...fields })
  }

  function onCreate() {
    setCreating(false)
    setSearch('')
    resetQuery()
    refreshUsage()
    setCreated(true)
  }

  function sortable(key: 'name' | 'created_at', label: string) {
    const active = query.sort === key || query.sort === `-${key}`
    const ascending = query.sort === key
    const Icon = !active ? ArrowUpDown : ascending ? ArrowUp : ArrowDown
    return (
      <th scope="col" className={key} aria-sort={active ? (ascending ? 'ascending' : 'descending') : undefined}>
        <button className="sort-header" onClick={() => filter({ sort: ascending ? `-${key}` : key })}>
          {label} <Icon size={13} aria-hidden="true" />
        </button>
      </th>
    )
  }

  const filtered = query.q || query.status
  return (
    <>
      <header className="page-header">
        <div className="page-title">
          <h1>Leads</h1>
          {data && <span className="count" aria-live="polite">{data.count.toLocaleString()}</span>}
        </div>
        <button className="button primary" disabled={full} onClick={() => setCreating(true)}>
          <Plus size={18} aria-hidden="true" />Add lead
        </button>
      </header>
      {usage && <LeadLimit usage={usage} showPlan={showPlan} />}
      <div className="toolbar">
        <div className="search-box">
          <Search size={17} aria-hidden="true" />
          <input
            ref={searchField}
            type="search"
            maxLength={200}
            aria-label="Search leads"
            placeholder="Search leads…"
            value={search}
            onChange={event => setSearch(event.target.value)}
            autoComplete="off"
          />
          {search
            ? <button className="icon-button" aria-label="Clear search" onClick={() => {
                setSearch('')
                searchField.current?.focus()
              }}><X size={15} /></button>
            : <kbd aria-hidden="true">/</kbd>}
        </div>
        <div className="filters">
          <label className={`button select-button ${query.status ? 'active' : ''}`}>
            <ListFilter size={16} aria-hidden="true" />
            {query.status ? capitalize(query.status) : 'All statuses'}
            <ChevronDown size={14} aria-hidden="true" />
            <select aria-label="Filter by status" value={query.status}
              onChange={event => filter({ status: event.target.value as LeadQuery['status'] })}>
              <option value="">All statuses</option>
              {statuses.map(status => <option key={status} value={status}>{capitalize(status)}</option>)}
            </select>
          </label>
          <label className="button select-button">
            <ArrowUpDown size={15} aria-hidden="true" />
            {sortLabels[query.sort]}
            <ChevronDown size={14} aria-hidden="true" />
            <select aria-label="Sort leads" value={query.sort}
              onChange={event => filter({ sort: event.target.value as Sort })}>
              {Object.entries(sortLabels).map(([value, title]) => <option value={value} key={value}>{title}</option>)}
            </select>
          </label>
        </div>
      </div>
      <div className="table-frame" aria-busy={loading}>
        <table aria-label="Leads">
          <thead>
            <tr>
              {sortable('name', 'Name')}
              <th scope="col" className="company">Company</th>
              <th scope="col" className="status">Status</th>
              <th scope="col" className="origin">Source</th>
              {sortable('created_at', 'Added')}
              <th scope="col" className="actions" aria-label="Actions" />
            </tr>
          </thead>
          <tbody>
            {data?.results.map(lead => (
              <tr key={lead.id} onClick={() => open(lead.id, 'view')}>
                <td className="name">
                  <div className="contact">
                    <Avatar name={lead.name} />
                    <div className="contact-text">
                      <button type="button" title={lead.name} className="lead-name truncate">{lead.name}</button>
                      {lead.email && <span className="truncate" title={lead.email}>{lead.email}</span>}
                    </div>
                  </div>
                </td>
                <td className="company"><span className="truncate" title={lead.company}>{lead.company || '—'}</span></td>
                <td className="status"><StatusPill status={lead.status} /></td>
                <td className="origin"><Source source={lead.source} /></td>
                <td className="created_at"><DateStamp value={lead.created_at} /></td>
                <td className="actions" onClick={event => event.stopPropagation()}>
                  <RowActions lead={lead} open={open} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {loading && <Loading label="Loading leads…" />}
        {error && <Problem message={error} retry={retry} />}
        {data && !data.results.length && (
          <div className="empty">
            <UsersRound size={26} />
            <h2>{filtered ? 'No matching leads' : 'No leads yet'}</h2>
            {filtered
              ? <button className="text-button" onClick={() => { setSearch(''); filter({ q: '', status: '' }) }}>Clear search and filters</button>
              : <p>Add your first lead to get started.</p>}
          </div>
        )}
        {data && data.count > data.page_size && (
          <div className="pagination">
            <span>{(data.page - 1) * data.page_size + 1}–{Math.min(data.page * data.page_size, data.count)} of {data.count}</span>
            <button className="button" aria-label="Previous page" disabled={data.page <= 1}
              onClick={() => filter({ page: data.page - 1 })}><ChevronLeft size={16} /></button>
            <button className="button" aria-label="Next page" disabled={data.page * data.page_size >= data.count}
              onClick={() => filter({ page: data.page + 1 })}><ChevronRight size={16} /></button>
          </div>
        )}
      </div>
      {(creating || selectedId) && (
        <LeadDialog
          key={selectedId ?? 'create'}
          id={selectedId}
          initialAction={action}
          close={selectedId ? close : () => setCreating(false)}
          onCreate={onCreate}
          onEdit={retry}
          onLimit={refreshUsage}
        />
      )}
      {created && <div className="toast" role="status"><CircleCheck size={17} />Lead created</div>}
    </>
  )
}

function RowActions({ lead, open }: { lead: Lead; open: OpenLead }) {
  const [position, setPosition] = useState<'above' | 'below'>()
  const trigger = useRef<HTMLButtonElement>(null)
  const group = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!position) return
    function outside(event: PointerEvent) {
      if (!group.current?.contains(event.target as Node)) setPosition(undefined)
    }
    document.addEventListener('pointerdown', outside)
    return () => document.removeEventListener('pointerdown', outside)
  }, [position])

  function choose(action: LeadAction) {
    setPosition(undefined)
    trigger.current?.focus()
    open(lead.id, action)
  }

  return (
    <div className="row-actions" ref={group}
      onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget)) setPosition(undefined) }}
      onKeyDown={event => {
        if (event.key === 'Escape') { setPosition(undefined); trigger.current?.focus() }
      }}>
      <button ref={trigger} className="icon-button" aria-label={`Actions for ${lead.name}`} aria-expanded={!!position}
        onClick={event => {
          const room = window.innerHeight - event.currentTarget.getBoundingClientRect().bottom
          setPosition(position ? undefined : room < 145 ? 'above' : 'below')
        }}>
        <Ellipsis size={19} />
      </button>
      {position && (
        <div className={`row-popover ${position}`}>
          <button onClick={() => choose('view')}><Eye size={15} />View details</button>
          <button onClick={() => choose('edit')}><Pencil size={15} />Edit lead</button>
          <button onClick={() => choose('call')}><Phone size={15} />Log call</button>
        </div>
      )}
    </div>
  )
}
