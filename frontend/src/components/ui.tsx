import { useEffect, useRef, type ReactNode } from 'react'
import { CircleAlert, CalendarDays, Globe, LoaderCircle, Tag, Users, X } from 'lucide-react'
import type { Lead, Status } from '../services/api'

export function Brand() {
  return (
    <span className="brand">
      <svg viewBox="0 0 32 32" width="31" height="31" aria-hidden="true">
        <path fill="#6559ef" d="M16 0 30 8 16 16 2 8z" />
        <path fill="#473bce" d="m2 11 12.5 7.2V32L2 24.8z" />
        <path fill="#8278ff" d="M17.5 18.2 30 11v8l-12.5 7.2z" />
      </svg>
      CRM2
    </span>
  )
}

export function Avatar({ name }: { name: string }) {
  const parts = name.trim().split(/\s+/)
  const initials = name.trim().slice(0, 1) + (parts.length > 1 ? parts.at(-1)!.slice(0, 1) : '')
  let hash = 0
  for (const letter of name) hash = (hash * 31 + letter.charCodeAt(0)) >>> 0
  return <span aria-hidden="true" className={`avatar tone-${hash % 8}`}>{initials.toUpperCase()}</span>
}

export function capitalize(text: string) {
  return text.slice(0, 1).toUpperCase() + text.slice(1)
}

export function StatusPill({ status }: { status: Status }) {
  return <span className={`pill ${status}`}><span className="dot" />{capitalize(status)}</span>
}

export function Source({ source }: { source: Lead['source'] }) {
  const Icon = { Website: Globe, Referral: Users, Event: CalendarDays, Other: Tag, LinkedIn: null }[source]
  return (
    <span className="source">
      {Icon
        ? <Icon size={15} aria-hidden="true" />
        : <span className="in-icon" aria-hidden="true">in</span>}
      {source}
    </span>
  )
}

const shortDate = new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
const time = new Intl.DateTimeFormat('en-US', { hour: 'numeric', minute: '2-digit' })

export function DateStamp({ value, withTime = false }: { value: string; withTime?: boolean }) {
  const date = new Date(value)
  return (
    <time dateTime={value} title={date.toLocaleString()}>
      {shortDate.format(date)}{withTime && ` · ${time.format(date)}`}
    </time>
  )
}

export function Loading({ label = 'Loading…' }: { label?: string }) {
  return <div className="loading" role="status"><LoaderCircle size={18} className="spinner" />{label}</div>
}

export function Problem({ message, retry }: { message: string; retry?: () => void }) {
  return (
    <div className="problem" role="alert">
      <CircleAlert size={17} aria-hidden="true" />
      <span>{message}</span>
      {retry && <button type="button" onClick={retry} className="text-button">Retry</button>}
    </div>
  )
}

type DialogProps = {
  kind: 'modal' | 'drawer' | 'menu'
  label: string
  close: () => void
  busy?: boolean
  children: ReactNode
}

export function Dialog({ kind, label, busy, close, children }: DialogProps) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current!
    dialog.showModal()
    dialog.querySelector<HTMLElement>('[data-initial]')?.focus()
    return () => dialog.close()
  }, [])

  return (
    <dialog
      className={kind}
      ref={ref}
      aria-label={label}
      onCancel={event => { event.preventDefault(); if (!busy) close() }}
      onClick={event => { if (event.target === event.currentTarget && !busy) close() }}
    >
      <div className="dialog-inner">
        {kind !== 'menu' && (
          <header className="dialog-header">
            <h2>{label}</h2>
            <button type="button" className="icon-button" aria-label="Close" disabled={busy} onClick={close}>
              <X size={20} />
            </button>
          </header>
        )}
        {children}
      </div>
    </dialog>
  )
}
