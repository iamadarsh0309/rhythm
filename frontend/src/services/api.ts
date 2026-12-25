export const statuses = ['new', 'contacted', 'qualified', 'lost'] as const
export const sources = ['Website', 'Referral', 'LinkedIn', 'Event', 'Other'] as const
export const outcomes = ['Connected', 'No answer', 'Voicemail'] as const
export type Status = typeof statuses[number]
export type Sort = 'name' | '-name' | 'created_at' | '-created_at' | 'updated_at' | '-updated_at'
export type LeadQuery = { q: string; status: Status | ''; sort: Sort; page: number }
export type LeadFields = {
  name: string
  email: string
  company: string
  phone: string
  source: typeof sources[number]
  status: Status
}
export type Lead = LeadFields & {
  id: string
  version: number
  owner: string
  created_at: string
  updated_at: string
}
export type NewCall = { outcome: typeof outcomes[number]; note: string }
export type Call = NewCall & { id: string; created_at: string; actor: string }
export type LeadDetail = Lead & { calls: Call[] }
type LeadPage = { results: Lead[]; count: number; page: number; page_size: number }
export type Account = {
  demo: boolean
  user: { name: string; username: string; role: 'salesperson' | 'manager' }
  workspace: { name: string; plan: string }
}
export type Usage = {
  plan: string
  limits: { users: number; leads: number; requests_per_minute: number }
  used: { users: number; leads: number }
}

export class ApiError extends Error {
  readonly code: string

  constructor(code: string, message: string) {
    super(message)
    this.code = code
  }
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return 'Could not reach CRM2. Check your connection and try again.'
}

function csrfToken() {
  const cookie = document.cookie.split(';').find(item => item.trim().startsWith('csrftoken='))
  return cookie ? decodeURIComponent(cookie.trim().slice('csrftoken='.length)) : ''
}

type Options = {
  method?: 'POST' | 'PATCH' | 'DELETE'
  body?: object
  idempotencyKey?: string
  signal?: AbortSignal
}

async function request<T>(path: string, { method, body, idempotencyKey, signal }: Options = {}): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' })
  if (method) headers.set('X-CSRFToken', csrfToken())
  if (body) headers.set('Content-Type', 'application/json')
  if (idempotencyKey) headers.set('Idempotency-Key', idempotencyKey)
  const response = await fetch(`/api/v1/${path}`, {
    method: method ?? 'GET',
    credentials: 'same-origin',
    cache: 'no-store',
    headers,
    body: body ? JSON.stringify(body) : null,
    signal: signal ?? null,
  })
  if (response.status === 204) return undefined as T
  if (!response.ok) {
    const problem = await response.json().catch(() => null) as { code?: string; message?: string } | null
    if (response.status === 429) {
      throw new ApiError('rate_limited', `${problem?.message || 'Request limit reached.'} Wait a minute, then try again.`)
    }
    if (response.status === 409 && problem?.code === 'plan_limit') {
      throw new ApiError('plan_limit', `${problem.message || 'Lead limit reached.'} Ask your workspace administrator for more capacity, then retry.`)
    }
    if (response.status === 401) {
      throw new ApiError('unauthorized', method === 'POST' && path === 'session/'
        ? 'Check your username and password and try again.'
        : 'Your session has expired. Reload to sign in again.')
    }
    if (response.status >= 500) {
      throw new ApiError('unavailable', 'CRM2 is temporarily unavailable. Try again in a moment.')
    }
    throw new ApiError(problem?.code ?? 'request_failed', problem?.message ?? 'Request failed. Please try again.')
  }
  return response.json() as Promise<T>
}

type Session = Account | { demo: boolean; user: null }
const leadPath = (id: string) => `leads/${encodeURIComponent(id)}/`

export const api = {
  session: (signal: AbortSignal) => request<Session>('session/', { signal }),
  login: (username: string, password: string) =>
    request<Account>('session/', { method: 'POST', body: { username, password } }),
  logout: () => request<void>('session/', { method: 'DELETE' }),
  health: (signal: AbortSignal) => request<{ status: string; database: string }>('health/', { signal }),
  usage: (signal: AbortSignal) => request<Usage>('usage/', { signal }),
  leads({ q, status, sort, page }: LeadQuery, signal: AbortSignal) {
    const params = new URLSearchParams({ q, status, sort, page: String(page), page_size: '25' })
    return request<LeadPage>(`leads/?${params}`, { signal })
  },
  lead: (id: string, signal: AbortSignal) => request<LeadDetail>(leadPath(id), { signal }),
  createLead: (body: LeadFields, idempotencyKey: string) =>
    request<Lead>('leads/', { method: 'POST', body, idempotencyKey }),
  editLead: ({ id, version }: Lead, changes: Partial<LeadFields>) =>
    request<Lead>(leadPath(id), { method: 'PATCH', body: { ...changes, version } }),
  logCall: (id: string, body: NewCall, idempotencyKey: string) =>
    request<Call>(`${leadPath(id)}calls/`, { method: 'POST', body, idempotencyKey }),
}
