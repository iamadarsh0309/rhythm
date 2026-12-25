import { useEffect, useState, type FormEvent } from 'react'
import { Brand, Loading, Problem } from './components/ui'
import { Workspace } from './layouts/Workspace'
import { api, errorMessage, type Account } from './services/api'

const signInToDemo = () => api.login('alex', 'demo-local')
const signedOutKey = 'crm2.signedOut'

function canAutoLogin() {
  try {
    return sessionStorage.getItem(signedOutKey) === null
  } catch {
    return false
  }
}

function rememberSignOut(signedOut: boolean) {
  try {
    if (signedOut) sessionStorage.setItem(signedOutKey, '1')
    else sessionStorage.removeItem(signedOutKey)
  } catch {
    // Storage is unavailable; canAutoLogin defaults to manual sign-in.
  }
}

export function App() {
  const [account, setAccount] = useState<Account>()
  const [demo, setDemo] = useState(false)
  const [ready, setReady] = useState(false)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    async function bootstrap() {
      const session = await api.session(signal)
      if (signal.aborted) return
      setDemo(session.demo)
      if (session.user !== null) {
        setAccount(session)
      } else if (session.demo && canAutoLogin()) {
        try {
          const signedIn = await signInToDemo()
          if (!signal.aborted) setAccount(signedIn)
        } catch (reason) {
          if (!signal.aborted) setError(errorMessage(reason))
        }
      }
      if (!signal.aborted) setReady(true)
    }
    bootstrap().catch(reason => { if (!signal.aborted) setError(errorMessage(reason)) })
    return () => controller.abort()
  }, [attempt])

  if (account) {
    return <Workspace account={account} onLogout={() => {
      rememberSignOut(true)
      window.history.replaceState(null, '', window.location.pathname)
      setError('')
      setAccount(undefined)
    }} />
  }

  return (
    <main className="auth-page">
      <section className="auth-card">
        <Brand />
        {ready
          ? <SignIn demo={demo} initialError={error} signedIn={user => {
              rememberSignOut(false)
              setAccount(user)
            }} />
          : error
            ? <Problem message={error} retry={() => { setError(''); setAttempt(value => value + 1) }} />
            : <Loading label="Opening your workspace…" />}
      </section>
    </main>
  )
}

function SignIn({ demo, initialError, signedIn }: {
  demo: boolean
  initialError: string
  signedIn: (account: Account) => void
}) {
  const [error, setError] = useState(initialError)
  const [busy, setBusy] = useState(false)

  async function login(event?: FormEvent<HTMLFormElement>) {
    event?.preventDefault()
    if (busy) return
    const data = event ? new FormData(event.currentTarget) : null
    setBusy(true)
    setError('')
    try {
      signedIn(data
        ? await api.login(String(data.get('username')).trim(), String(data.get('password')))
        : await signInToDemo())
    } catch (reason) {
      setError(errorMessage(reason))
      setBusy(false)
    }
  }

  return (
    <form className="form-grid" onSubmit={login}>
      <h1>Sign in</h1>
      <label>Username<input name="username" required autoComplete="username" /></label>
      <label>Password<input name="password" type="password" required autoComplete="current-password" /></label>
      {error && <Problem message={error} />}
      <button className="button primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
      {demo && <button className="button" disabled={busy} type="button" onClick={() => login()}>Sign in to demo</button>}
    </form>
  )
}
