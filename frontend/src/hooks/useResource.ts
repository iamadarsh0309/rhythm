import { useCallback, useEffect, useState } from 'react'
import { errorMessage } from '../services/api'

type Loader<T> = (signal: AbortSignal) => Promise<T>
type Result<T> = { load: Loader<T>; data?: T; error?: string }

// One response per mounted resource; never show a previous query's results.
export function useResource<T>(load: Loader<T>) {
  const [result, setResult] = useState<Result<T>>()
  const [revision, setRevision] = useState(0)
  const retry = useCallback(() => setRevision(value => value + 1), [])

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    setResult(undefined)
    load(signal).then(
      data => { if (!signal.aborted) setResult({ load, data }) },
      error => { if (!signal.aborted) setResult({ load, error: errorMessage(error) }) },
    )
    return () => controller.abort()
  }, [load, revision])

  const current = result?.load === load ? result : undefined
  return { data: current?.data, error: current?.error, loading: !current, retry }
}
