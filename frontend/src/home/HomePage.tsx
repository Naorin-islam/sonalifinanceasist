import { useState } from 'react'
import { t, type Lang } from '../lib/i18n'
import BranchFinder from './BranchFinder'
import { HOME } from './content'

const Arrow = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden className="shrink-0">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>)

/** Front page behind the chat launcher. `onAsk` opens the chat and sends the question. */
export default function HomePage({ lang, setLang, onAsk }: { lang: Lang; setLang: (l: Lang) => void; onAsk: (q: string) => void }) {
  const x = HOME[lang]
  const [q, setQ] = useState('')
  return (
    <div lang={lang} className="home">
      <header className="sticky top-0 z-30 border-b border-line bg-white">
        <p role="note" className="bg-warn-soft px-5 py-1.5 text-center text-[14px] leading-snug font-medium text-warn">
          {t(lang, 'unofficial')}{' '}
          <a href="https://www.sonalibank.com.bd" target="_blank" rel="noopener noreferrer" className="whitespace-nowrap underline underline-offset-2">{x.official}</a>
        </p>
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-5 sm:px-8">
          <a href="#top" className="text-[19px] font-bold whitespace-nowrap text-brand">{x.brand}</a>
          <div className="flex items-center gap-1 text-[15px] font-medium text-body">
            <nav className="hidden items-center md:flex">
              <a href="#topics" className="rounded-md px-3 py-2 hover:bg-field">{x.navTopics}</a>
              <a href="#finder" className="rounded-md px-3 py-2 hover:bg-field">{x.navFinder}</a>
            </nav>
            <button onClick={() => setLang(lang === 'en' ? 'bn' : 'en')} lang={lang === 'en' ? 'bn' : 'en'}
              className="ml-1 h-10 cursor-pointer rounded-md border border-line px-3.5 whitespace-nowrap font-semibold text-brand hover:bg-brand-soft">
              {lang === 'en' ? 'বাংলা' : 'English'}
            </button>
          </div>
        </div>
      </header>

      <main id="top">
        <section className="bg-brand text-white">
          <div className="mx-auto grid max-w-6xl items-center gap-x-16 gap-y-12 px-5 py-14 sm:px-8 lg:grid-cols-[1fr_380px] lg:py-24">
            <div className="min-w-0">
              <h1 className="home-h1">{x.title}</h1>
              <p className="mt-5 max-w-[34em] text-[17px] leading-relaxed text-white/85">{x.lead}</p>
              <form className="mt-8 flex max-w-[620px] gap-2 rounded-lg bg-white p-2" onSubmit={(e) => { e.preventDefault(); if (q.trim()) { onAsk(q); setQ('') } }}>
                <label htmlFor="home-ask" className="sr-only">{x.ask}</label>
                <input id="home-ask" value={q} onChange={(e) => setQ(e.target.value)} maxLength={1000} autoComplete="off" placeholder={x.ask}
                  className="h-12 min-w-0 flex-1 rounded-md px-3 text-[17px] text-ink placeholder:text-muted" />
                <button type="submit" className="flex h-12 cursor-pointer items-center gap-2 rounded-md bg-gold-bright px-5 text-[16px] font-bold whitespace-nowrap text-ink transition-colors hover:bg-[#E3B945]">
                  {x.askButton}<Arrow />
                </button>
              </form>
              <div className="mt-5 flex flex-wrap items-baseline gap-x-5 gap-y-1 text-[15px]">
                <span className="text-white/75">{x.tryLabel}</span>
                {x.tries.map((s) => (
                  <button key={s} onClick={() => onAsk(s)} className="cursor-pointer py-1 text-left underline decoration-white/40 underline-offset-4 hover:decoration-white">{s}</button>))}
              </div>
            </div>

            <figure className="home-slip min-w-0 bg-white text-ink">
              <figcaption className="px-6 pt-5 text-[14px] text-muted">{x.slipLabel}</figcaption>
              <p className="px-6 pt-1 pb-5 text-[17px] leading-snug font-semibold">{x.slipQuestion}</p>
              <div className="home-perf" aria-hidden />
              <div className="px-6 pt-5 pb-6">
                <p className="text-[15px] font-semibold text-brand">{x.slipTitle}</p>
                <dl className="mt-1">
                  {x.slipRows.map(([k, v], i) => (
                    <div key={k} className="flex items-baseline justify-between gap-4 border-b border-line py-2.5 text-[15px]">
                      <dt className="text-muted">{k}</dt>
                      <dd className={`text-right font-semibold ${i === 0 ? 'text-[20px] whitespace-nowrap tabular-nums' : ''}`}>{v}</dd>
                    </div>))}
                </dl>
                <p className="mt-4 text-[14px] text-muted">{x.slipSource}</p>
              </div>
            </figure>
          </div>
        </section>

        <section id="topics" className="mx-auto max-w-6xl scroll-mt-28 px-5 py-16 sm:px-8 lg:py-20">
          <h2 className="home-h2">{x.topicsTitle}</h2>
          <div className="mt-8 grid gap-x-16 gap-y-10 md:grid-cols-2">
            {x.topics.map((tp) => (
              <div key={tp.title}>
                <h3 className="text-[18px] font-bold text-brand">{tp.title}</h3>
                <ul className="mt-2 divide-y divide-line border-y border-line">
                  {tp.questions.map((s) => (
                    <li key={s}>
                      <button onClick={() => onAsk(s)} className="group flex w-full cursor-pointer items-center justify-between gap-4 py-3.5 text-left text-[16px] leading-snug text-ink hover:text-brand">
                        {s}<span className="text-muted transition-transform group-hover:translate-x-1 group-hover:text-brand"><Arrow /></span>
                      </button>
                    </li>))}
                </ul>
              </div>))}
          </div>
        </section>

        <BranchFinder lang={lang} />

        <section className="border-t border-line">
          <div className="mx-auto max-w-6xl px-5 py-16 sm:px-8 lg:py-20">
            <h2 className="home-h2">{x.trustTitle}</h2>
            <dl className="mt-8 grid gap-x-12 gap-y-8 md:grid-cols-3">
              {x.trust.map(([k, v]) => (
                <div key={k}>
                  <dt className="text-[17px] font-semibold text-ink">{k}</dt>
                  <dd className="mt-2 text-[16px] leading-relaxed text-muted">{v}</dd>
                </div>))}
            </dl>
          </div>
        </section>
      </main>

      <footer className="bg-brand-hover text-white">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-5 pt-10 pb-28 text-[15px] sm:px-8 md:flex-row md:items-start md:justify-between md:pb-10 md:pr-32">
          <p className="max-w-[38em] leading-relaxed text-white/85">{x.notice}</p>
          <div className="flex flex-wrap gap-x-6 gap-y-2 whitespace-nowrap">
            <a href="tel:16639" className="underline underline-offset-4">{x.hotline}</a>
            <a href="https://www.sonalibank.com.bd" target="_blank" rel="noopener noreferrer" className="underline underline-offset-4">{x.official}</a>
          </div>
        </div>
      </footer>
    </div>
  )
}
