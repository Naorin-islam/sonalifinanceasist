import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import type { Lang } from '../lib/i18n'
import { HOME } from './content'

type Kind = 'branches' | 'atms'
interface Place {
  id: string; name: string; district?: string | null; address?: string | null; phone?: string | null
  routing_number?: string | null; branch_code?: string | null; related_branch?: string | null; map_url?: string | null
}
type Result = { key: string; items: Place[]; total: number; failed?: boolean }
const PAGE = 6

/** Live search over the approved branch and ATM directory. */
export default function BranchFinder({ lang }: { lang: Lang }) {
  const x = HOME[lang]
  const [kind, setKind] = useState<Kind>('branches')
  const [query, setQuery] = useState('')
  const [size, setSize] = useState(PAGE)
  const [result, setResult] = useState<Result | null>(null)
  const key = `${kind}|${query.trim()}|${size}`

  useEffect(() => {
    const ctl = new AbortController()
    const id = window.setTimeout(() => {
      api.get(`/${kind}`, { params: { q: query.trim() || undefined, page_size: size }, signal: ctl.signal })
        .then(({ data }) => setResult({ key, items: data.items, total: data.total }))
        .catch(() => { if (!ctl.signal.aborted) setResult({ key, items: [], total: 0, failed: true }) })
    }, 250)
    return () => { window.clearTimeout(id); ctl.abort() }
  }, [key, kind, query, size])

  const busy = result?.key !== key
  return (
    <section id="finder" className="scroll-mt-20 border-t border-line bg-canvas">
      <div className="mx-auto grid max-w-6xl gap-x-16 gap-y-8 px-5 py-16 sm:px-8 lg:grid-cols-[320px_1fr] lg:py-20">
        <div>
          <h2 className="home-h2">{x.finderTitle}</h2>
          <p className="mt-3 text-[16px] leading-relaxed text-muted">{x.finderLead}</p>
          <div role="radiogroup" aria-label={x.finderTitle} className="mt-6 inline-flex rounded-md border border-line bg-white p-1">
            {(['branches', 'atms'] as Kind[]).map((k) => (
              <button key={k} role="radio" aria-checked={kind === k} onClick={() => { setKind(k); setSize(PAGE) }}
                className={`h-10 cursor-pointer rounded px-4 text-[15px] font-semibold transition-colors ${kind === k ? 'bg-brand text-white' : 'text-body hover:bg-field'}`}>
                {k === 'branches' ? x.branch : x.atm}
              </button>))}
          </div>
          <label htmlFor="finder-q" className="sr-only">{x.finderTitle}</label>
          <input id="finder-q" type="search" value={query} maxLength={100} placeholder={x.finderPlaceholder}
            onChange={(e) => { setQuery(e.target.value); setSize(PAGE) }}
            className="mt-3 h-12 w-full rounded-md border border-line bg-white px-4 text-[16px] text-ink placeholder:text-muted" />
        </div>

        <div className="min-h-[420px]" aria-live="polite" aria-busy={busy}>
          {!result ? <p className="py-4 text-[15px] text-muted">{x.loading}</p>
            : result.failed ? <p className="py-4 text-[15px] text-danger">{x.failed}</p>
              : result.items.length === 0 ? <p className="py-4 text-[15px] text-muted">{x.none}</p> : (
                <div className={`transition-opacity ${busy ? 'opacity-50' : ''}`}>
                  <ul className="divide-y divide-line border-y border-line">
                    {result.items.map((p) => <PlaceRow key={p.id} p={p} lang={lang} />)}
                  </ul>
                  <div className="mt-4 flex items-center justify-between text-[14px] text-muted">
                    <span className="tabular-nums">{x.showing(result.items.length, result.total)}</span>
                    {result.items.length < result.total && size < 60 && (
                      <button onClick={() => setSize(size + 12)} className="h-10 cursor-pointer rounded-md px-3 font-semibold text-brand hover:bg-brand-soft">{x.more}</button>)}
                  </div>
                </div>)}
        </div>
      </div>
    </section>
  )
}

function PlaceRow({ p, lang }: { p: Place; lang: Lang }) {
  const x = HOME[lang]
  const facts = [[x.routing, p.routing_number], [x.code, p.branch_code], [x.related, p.related_branch]].filter(([, v]) => v)
  return (
    <li className="grid gap-x-8 gap-y-1 py-4 sm:grid-cols-[1fr_auto]">
      <div className="min-w-0">
        <p className="text-[16px] font-semibold text-ink">{p.name}</p>
        <p className="mt-0.5 text-[14px] leading-relaxed text-muted">
          {[p.address, p.address?.toLowerCase().includes((p.district ?? '').toLowerCase()) ? null : p.district].filter(Boolean).join(', ')}
        </p>
        {p.phone && <p className="text-[14px] leading-relaxed text-muted">{p.phone}</p>}
      </div>
      <div className="text-[14px] sm:text-right">
        {facts.map(([k, v]) => <p key={k} className="text-muted">{k} <span className="font-semibold text-ink tabular-nums">{v}</span></p>)}
        {p.map_url?.startsWith('https://') && (
          <a href={p.map_url} target="_blank" rel="noopener noreferrer" className="inline-block py-1 font-semibold text-brand underline underline-offset-4">{x.map}</a>)}
      </div>
    </li>)
}
