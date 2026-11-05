import { ArrowRight, Database, ExternalLink, Globe, Newspaper, ShieldCheck, UserRound, Wallet } from 'lucide-react'
import { useMemo, useState, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { AskBox } from '@/components/shared/AskBox'
import { DashboardHero } from '@/components/shared/DashboardHero'
import { DataTable, DataTableEmpty } from '@/components/shared/DataTable'
import { KpiStrip } from '@/components/shared/KpiStrip'
import { QuickLinks } from '@/components/shared/QuickLinks'
import { ReliabilityMark } from '@/components/shared/ReliabilityMark'
import { SectionHeader } from '@/components/shared/SectionHeader'
import { ExpertiseStatusBadge } from '@/components/shared/StatusBadge'
import { UnderlineTabs } from '@/components/shared/UnderlineTabs'
import { useAppStore } from '@/hooks/useAppStore'
import { CORPUS_UPDATED } from '@/services/aiSimulator'
import { cn } from '@/utils/cn'
import { formatDate } from '@/utils/format'
import { documentTypeLabel, domainLabel } from '@/utils/labels'
import type { ExpertiseStatus } from '@/types'

const PENDING: ExpertiseStatus[] = ['en_attente_comite', 'assignee', 'en_cours', 'complements_demandes']
const EXAMPLES = [
  'Quels textes encadrent la fiscalité des plus-values de cession de titres cotés ?',
  'Quelles sont les obligations réglementaires applicables aux intermédiaires en Bourse ?',
  'Existe-t-il une consultation validée sur ce sujet ?',
]
const TABS = [
  { value: 'all', label: 'Tout' },
  { value: 'question', label: 'Questions' },
  { value: 'answer', label: 'Réponses reçues' },
  { value: 'request', label: 'Demandes en cours' },
] as const

type Activity = {
  key: string
  type: 'question' | 'answer' | 'request'
  kind: string
  title: string
  date: string
  to: string
  status: ReactNode
}

const stripDemo = (t: string) => t.replace(/^\[Démo\]\s*/, '')
const host = (url: string) => url.replace(/^https?:\/\/(www\.)?/, '').replace(/\/.*$/, '')
const isArabic = (t: string) => /[؀-ۿ]/.test(t)
const short = (t: string, n = 60) => (t.length > n ? t.slice(0, n).replace(/\s+\S*$/, '') + '…' : t)
const rise = (i: number) => ({ animationDelay: `${i * 70}ms` })

function EmptyIllustration() {
  return (
    <svg viewBox="0 0 96 72" className="mx-auto mb-3 h-16 w-24" aria-hidden="true">
      <rect x="22" y="8" width="44" height="56" rx="6" fill="#FBFAF7" stroke="#E4DFD5" strokeWidth="2" />
      <path d="M32 24h24M32 33h24M32 42h14" stroke="#E4DFD5" strokeWidth="3" strokeLinecap="round" />
      <circle cx="66" cy="52" r="12" fill="#E7F1E8" stroke="#229538" strokeWidth="2" />
      <path d="m60.5 52.5 4 4 7-8" fill="none" stroke="#15771F" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export function DashboardPage() {
  const { currentUser, state, askAssistant } = useAppStore()
  const navigate = useNavigate()
  const [question, setQuestion] = useState('')
  const [asking, setAsking] = useState(false)
  const [tab, setTab] = useState<(typeof TABS)[number]['value']>('all')

  const data = useMemo(() => {
    const me = currentUser?.id
    const convs = state.conversations.filter((c) => c.userId === me)
    const questions = convs.flatMap((c) => c.messages.filter((m) => m.role === 'user'))
    const answers = convs.flatMap((c) => c.messages.filter((m) => m.role === 'assistant' && m.answer))
    const weekAgo = Date.now() - 7 * 864e5
    const exp = state.expertiseRequests.filter((e) => e.collaboratorId === me)
    const pending = exp.filter((e) => PENDING.includes(e.status))
    const answered = exp
      .filter((e) => e.status === 'reponse_apportee')
      .sort((a, b) => (b.answeredAt ?? b.updatedAt).localeCompare(a.answeredAt ?? a.updatedAt))
    const sixMonthsAgo = new Date()
    sixMonthsAgo.setMonth(sixMonthsAgo.getMonth() - 6)
    const published = state.novelties
      .filter((n) => n.status === 'valide' || n.status === 'integre')
      .sort((a, b) => b.publicationDate.localeCompare(a.publicationDate))
    const recent = published.filter((n) => new Date(n.publicationDate) >= sixMonthsAgo)

    const activities: Activity[] = [
      ...convs.map((c) => {
        const last = [...c.messages].reverse().find((m) => m.answer)?.answer
        return {
          key: c.id,
          type: 'question' as const,
          kind: `Question${c.domain ? ' · ' + domainLabel[c.domain] : ''}`,
          title: c.title,
          date: c.updatedAt,
          to: `/collaborateur/assistant?conv=${c.id}`,
          status: last ? <ReliabilityMark category={last.category} score={last.reliabilityScore} /> : (
            <span className="text-caption text-amen-muted">Sans réponse</span>
          ),
        }
      }),
      ...exp.map((e) => ({
        key: e.id,
        type: e.status === 'reponse_apportee' ? ('answer' as const) : ('request' as const),
        kind: e.status === 'reponse_apportee' ? 'Réponse d’expert' : 'Demande d’expertise',
        title: e.question,
        date: e.answeredAt ?? e.updatedAt,
        to: '/collaborateur/expertise',
        status: <ExpertiseStatusBadge status={e.status} />,
      })),
    ]
      .filter((a) => a.type !== 'request' || pending.some((p) => p.id === a.key))
      .sort((a, b) => b.date.localeCompare(a.date))

    const notes: { text: ReactNode; to?: string; tone: 'warn' | 'info' | 'neutral' }[] = []
    const complement = pending.find((e) => e.status === 'complements_demandes')
    if (complement)
      notes.push({
        tone: 'warn',
        text: <>Un expert attend un complément sur « {short(complement.question)} ».</>,
        to: '/collaborateur/expertise',
      })
    const fresh = answered.filter((e) => new Date(e.answeredAt ?? e.updatedAt).getTime() >= weekAgo)
    if (fresh.length)
      notes.push({
        tone: 'info',
        text: (
          <>
            {fresh.length} réponse{fresh.length > 1 ? 's' : ''} d’expert vous attend{fresh.length > 1 ? 'ent' : ''}.
          </>
        ),
        to: '/collaborateur/expertise',
      })
    const studied = pending.find((e) => ['assignee', 'en_cours'].includes(e.status))
    const studiedBy = studied && state.users.find((u) => u.id === studied.expertId)
    if (studied && studiedBy)
      notes.push({
        tone: 'info',
        text: (
          <>
            {studiedBy.firstName} {studiedBy.lastName} étudie votre question « {short(studied.question)} ».
          </>
        ),
        to: '/collaborateur/expertise',
      })
    const atComite = pending.filter((e) => e.status === 'en_attente_comite').length
    if (atComite)
      notes.push({
        tone: 'neutral',
        text: <>Le comité des risques examine {atComite > 1 ? `${atComite} de vos demandes` : 'une de vos demandes'}.</>,
        to: '/collaborateur/expertise',
      })

    return {
      questions: questions.length,
      lastWeek: questions.filter((m) => new Date(m.createdAt).getTime() >= weekAgo).length,
      answers: answers.length,
      confirmed: answers.filter((m) => m.answer?.category === 1).length,
      pending,
      atComite,
      answered,
      published,
      recent,
      activities,
      notes: notes.slice(0, 2),
    }
  }, [state, currentUser])

  const ask = async (text: string) => {
    const q = text.trim()
    if (!q || asking) return
    setAsking(true)
    const convId = await askAssistant(null, q)
    navigate(`/collaborateur/assistant?conv=${convId}`)
  }

  const today = new Date().toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
  const kpis = [
    {
      label: 'Questions posées',
      value: data.questions,
      hint: (
        <>
          dont {data.lastWeek} ces 7 derniers jours ·{' '}
          <Link className="text-amen-blue hover:underline" to="/collaborateur/historique">
            historique
          </Link>
        </>
      ),
    },
    { label: 'Réponses confirmées', value: data.confirmed, sub: `sur ${data.answers}`, hint: <>fiabilité ≥ 80 % (catégorie 1)</> },
    {
      label: 'Questions en attente d’expertise',
      value: data.pending.length,
      attention: data.pending.some((e) => e.status === 'complements_demandes'),
      hint: (
        <>
          {data.atComite} au comité · {data.pending.length - data.atComite} chez un expert
        </>
      ),
    },
    { label: 'Nouveautés réglementaires récentes', value: data.recent.length, hint: <>validées, publiées ces 6 derniers mois</> },
    {
      label: 'Réponses validées par les experts',
      value: data.answered.length,
      hint: data.answered[0] ? (
        <>dernière reçue le {formatDate(data.answered[0].answeredAt ?? data.answered[0].updatedAt, 'd MMM')}</>
      ) : (
        <>aucune pour le moment</>
      ),
    },
  ]
  const quick = [
    {
      to: '/collaborateur/actualites',
      icon: Newspaper,
      label: 'Consulter les nouveautés réglementaires',
      sub: `${data.recent.length} nouveauté${data.recent.length > 1 ? 's' : ''} publiée${data.recent.length > 1 ? 's' : ''} ces 6 derniers mois`,
      module: false,
    },
    {
      to: '/collaborateur/expertise',
      icon: UserRound,
      label: 'Suivre mes demandes d’expertise',
      sub: `${data.pending.length} demande${data.pending.length > 1 ? 's' : ''} en cours`,
      module: false,
    },
    {
      to: '/collaborateur/fiscal/dossier/nouveau',
      icon: Wallet,
      label: 'Créer un rapport personnalisé',
      sub: 'Module Conseil patrimonial et fiscal',
      module: true,
    },
  ]
  const rows = data.activities.filter((a) => tab === 'all' || a.type === tab).slice(0, 8)
  const newest = data.published[0]?.id
  const isFreshNews = (pub: string) => Date.now() - new Date(pub).getTime() < 60 * 864e5
  const noteDot = { warn: 'bg-[#E9C27A]', info: 'bg-[#9FB4E0]', neutral: 'bg-white/50' } as const

  return (
    <div className="space-y-7 lg:space-y-8">
      <DashboardHero
        className="animate-rise"
        style={rise(0)}
        overline={today}
        title={`Bonjour ${currentUser?.firstName ?? ''},`}
        lead="retrouvez rapidement les informations réglementaires, juridiques et fiscales dont vous avez besoin."
        aside={
          <section aria-labelledby="brief-title">
            <h2 id="brief-title" className="ds-hero-overline">
              Le point du jour
            </h2>
            {data.notes.length ? (
              <ul className="mt-4 space-y-4">
                {data.notes.map((n, i) => (
                  <li key={i} className="flex gap-3 text-[13.5px] leading-snug text-white/90">
                    <i className={cn('mt-[7px] h-1.5 w-1.5 shrink-0 rounded-full', noteDot[n.tone])} aria-hidden="true" />
                    {n.to ? (
                      <Link to={n.to} className="underline decoration-white/25 underline-offset-4 transition-colors hover:text-white hover:decoration-white">
                        {n.text}
                      </Link>
                    ) : (
                      <span>{n.text}</span>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-4 text-[13.5px] text-white/80">Rien ne vous attend pour l’instant : bonne consultation.</p>
            )}
            <dl className="mt-6 space-y-2 border-t border-white/10 pt-4 text-caption text-white/60">
              <div className="flex items-center gap-2">
                <Database className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                <dt className="sr-only">Corpus</dt>
                <dd>Corpus de démonstration mis à jour le {formatDate(CORPUS_UPDATED)}</dd>
              </div>
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                <dt className="sr-only">Fiabilité</dt>
                <dd>Scores de fiabilité simulés</dd>
              </div>
            </dl>
          </section>
        }
        footer={<QuickLinks items={quick} layout="rail" />}
      >
        <div className="mt-7 max-w-3xl">
          <h2 className="mb-2.5 flex items-baseline justify-between gap-3 font-sans text-[15px] font-medium text-white">
            Poser une question à l’assistant IA
            <span className="hidden text-caption font-normal text-white/55 xl:inline">Entrée pour envoyer · Maj + Entrée pour aller à la ligne</span>
          </h2>
          <AskBox
            id="dash-q"
            label="Votre question"
            value={question}
            onChange={setQuestion}
            onSubmit={(q) => void ask(q)}
            busy={asking}
            meta={
              <span className="inline-flex items-center gap-1.5">
                <Globe className="h-3.5 w-3.5" aria-hidden="true" />
                Français · <span lang="ar">العربية</span>
              </span>
            }
          />
          <p className="mt-2 text-caption text-white/55">L’assistant interroge le corpus de démonstration. Les scores de fiabilité sont simulés.</p>
          <div className="mt-5">
            <p className="ds-hero-overline">Exemples de questions</p>
            <ul className="mt-2 grid gap-px">
              {EXAMPLES.map((q) => (
                <li key={q}>
                  <button
                    type="button"
                    disabled={asking}
                    onClick={() => void ask(q)}
                    className="group -mx-2 flex w-[calc(100%+1rem)] items-baseline gap-2.5 rounded-md px-2 py-1.5 text-left text-[13.5px] text-white/85 transition-colors duration-150 hover:bg-white/[0.07] hover:text-white disabled:opacity-60"
                  >
                    <ArrowRight
                      className="relative top-[3px] h-3.5 w-3.5 shrink-0 text-amen-green-light transition-transform duration-200 group-hover:translate-x-0.5"
                      aria-hidden="true"
                    />
                    {q.replace(/ \?$/, ' ?')}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </DashboardHero>

      <div className="animate-rise" style={rise(1)}>
        <KpiStrip items={kpis} />
      </div>

      <div className="grid grid-cols-1 items-start gap-7 lg:gap-8 xl:grid-cols-[minmax(0,1fr)_22rem]">
        <div className="grid min-w-0 grid-cols-1 gap-7 lg:gap-8">
          <div className="animate-rise ds-panel" style={rise(2)}>
            <SectionHeader title="Actualités récentes" href="/collaborateur/actualites" linkLabel="Toutes les actualités" />
            <ul className="px-5 pb-2 sm:px-6">
              {data.published.slice(0, 3).map((n) => {
                const title = stripDemo(n.title)
                return (
                  <li key={n.id} className="group/news grid grid-cols-[3.5rem_minmax(0,1fr)] border-b border-amen-border-soft py-5 last:border-0 sm:grid-cols-[4.5rem_minmax(0,1fr)]">
                    <div className="pt-0.5">
                      <b className="ds-num block text-[1.75rem] leading-none transition-colors duration-200 group-hover/news:text-amen-blue sm:text-[2rem]">
                        {formatDate(n.publicationDate, 'dd')}
                      </b>
                      <span className="mt-1.5 block text-[10.5px] font-medium uppercase tracking-[0.07em] text-amen-muted">
                        {formatDate(n.publicationDate, 'MMM yyyy')}
                      </span>
                    </div>
                    <div className="min-w-0 border-l border-amen-border-soft pl-4 sm:pl-5">
                      <p className="flex flex-wrap items-center gap-x-2.5 gap-y-1 text-caption text-amen-muted">
                        <span className="font-medium text-amen-text-2">{n.authority}</span>
                        <span aria-hidden="true">·</span>
                        <span>{documentTypeLabel[n.type]}</span>
                        <span aria-hidden="true">·</span>
                        <span>{domainLabel[n.domain]}</span>
                        {n.language === 'ar' && (
                          <>
                            <span aria-hidden="true">·</span>
                            <span>Arabe</span>
                          </>
                        )}
                        {n.id === newest && isFreshNews(n.publicationDate) && (
                          <span className="inline-flex items-center gap-1.5 font-medium text-amen-green">
                            <i className="h-1.5 w-1.5 animate-halo rounded-full bg-amen-green-light" aria-hidden="true" />
                            Nouveau
                          </span>
                        )}
                      </p>
                      <h3 className="ds-h3 mt-1.5" lang={isArabic(title) ? 'ar' : undefined} dir={isArabic(title) ? 'rtl' : undefined}>
                        <Link
                          to={`/collaborateur/actualites/${n.id}`}
                          className="underline decoration-transparent decoration-1 underline-offset-4 transition-[color,text-decoration-color] duration-200 hover:text-amen-blue hover:decoration-amen-blue/40"
                        >
                          {title}
                        </Link>
                      </h3>
                      <p className="mt-1 text-ui text-amen-text-2" lang={n.language === 'ar' ? 'ar' : undefined} dir={n.language === 'ar' ? 'rtl' : undefined}>
                        {n.summary}
                      </p>
                      <p className="mt-2.5 flex flex-wrap items-center gap-x-4 gap-y-1 text-caption">
                        <span className="rounded border border-amen-border bg-amen-bg px-1.5 py-px text-[10.5px] font-medium uppercase tracking-[0.05em] text-amen-muted">
                          Document fictif
                        </span>
                        <a
                          href={n.authorityUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="group/src inline-flex items-center gap-1 font-medium text-amen-blue hover:underline"
                        >
                          Source officielle : {host(n.authorityUrl)}
                          <ExternalLink className="h-3 w-3 transition-transform duration-200 group-hover/src:-translate-y-px group-hover/src:translate-x-px" aria-hidden="true" />
                          <span className="sr-only">(nouvel onglet)</span>
                        </a>
                      </p>
                    </div>
                  </li>
                )
              })}
              {data.published.length === 0 && <li className="py-8 text-center text-sm text-amen-muted">Aucune nouveauté validée pour le moment.</li>}
            </ul>
          </div>

          <div className="animate-rise ds-panel" style={rise(3)}>
            <SectionHeader title="Mes activités récentes" href="/collaborateur/historique" linkLabel="Historique complet" />
            <div className="mt-2">
              <UnderlineTabs tabs={TABS} value={tab} onChange={setTab} ariaLabel="Filtrer les activités" />
            </div>
            <DataTable
              columns={[
                { label: 'Activité' },
                { label: 'Statut', className: 'hidden sm:table-cell' },
                { label: 'Date', className: 'hidden sm:table-cell' },
              ]}
              caption="Activités récentes"
            >
              {rows.map((a) => (
                <tr key={a.key}>
                  <td>
                    <span className="block text-caption text-amen-muted">{a.kind}</span>
                    <Link to={a.to} className="mt-0.5 block font-medium leading-snug text-amen-text hover:text-amen-blue" dir="auto">
                      {a.title}
                    </Link>
                    <span className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 sm:hidden">
                      {a.status}
                      <span className="text-caption text-amen-muted">{formatDate(a.date, 'd MMM')}</span>
                    </span>
                  </td>
                  <td className="hidden whitespace-nowrap sm:table-cell">{a.status}</td>
                  <td className="hidden whitespace-nowrap text-amen-muted sm:table-cell">{formatDate(a.date, 'd MMM')}</td>
                </tr>
              ))}
              {rows.length === 0 && <DataTableEmpty colSpan={3}>Aucune activité dans cette catégorie.</DataTableEmpty>}
            </DataTable>
          </div>
        </div>

        <aside className="animate-rise xl:sticky xl:top-24" style={rise(3)}>
          <div className="ds-panel">
            <SectionHeader title="Dernières réponses validées par les experts" count={data.answered.length} />
            <ul className="px-5 pb-1 sm:px-6">
              {data.answered.slice(0, 3).map((e) => {
                const expert = state.users.find((u) => u.id === e.expertId)
                return (
                  <li key={e.id} className="border-b border-amen-border-soft py-4 last:border-0">
                    <p className="flex items-center gap-2.5 text-caption text-amen-muted">
                      <span className="grid h-[26px] w-[26px] place-items-center rounded-full bg-amen-blue-50 text-[10.5px] font-semibold text-amen-navy">
                        {expert?.avatarInitials ?? '—'}
                      </span>
                      <span>
                        <b className="font-medium text-amen-text-2">{expert ? `${expert.firstName} ${expert.lastName}` : 'Expert'}</b>
                        {expert && ` · ${expert.role === 'expert_fiscal' ? 'expert fiscal' : 'expert juridique'}`}
                      </span>
                    </p>
                    <Link to="/collaborateur/expertise" className="mt-2 block font-medium leading-snug text-amen-text hover:text-amen-blue">
                      {e.question}
                    </Link>
                    {e.expertAnswer && <p className="mt-1 line-clamp-2 text-ui text-amen-text-2">{e.expertAnswer}</p>}
                    <p className="mt-2 text-caption text-amen-muted">{formatDate(e.answeredAt ?? e.updatedAt)}</p>
                  </li>
                )
              })}
              {data.answered.length === 0 && (
                <li className="py-8 text-center">
                  <EmptyIllustration />
                  <p className="font-serif text-base text-amen-navy">Pas encore de réponse d’expert</p>
                  <p className="mx-auto mt-1 max-w-[260px] text-ui text-amen-muted">
                    {data.pending.length
                      ? `Vos ${data.pending.length > 1 ? data.pending.length + ' demandes' : 'demande'} en cours apparaîtront ici dès qu’un expert aura répondu.`
                      : 'Lorsqu’une réponse de l’assistant nécessite un avis, vous pourrez la transmettre à un expert.'}
                  </p>
                </li>
              )}
            </ul>
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-amen-border-soft px-6 py-3">
              <span className="text-caption text-amen-muted">Réponses capitalisées et réutilisables</span>
              <Link to="/collaborateur/expertise" className="ds-link">
                Mes expertises
              </Link>
            </div>
          </div>
        </aside>
      </div>

      <footer className="flex flex-wrap justify-between gap-4 border-t border-amen-border pt-4 text-caption text-amen-muted">
        <span>
          Prototype BNI-AI — textes, références et scores sont des données de démonstration. Les liens « source officielle » mènent aux
          sites des autorités, pas aux documents affichés.
        </span>
        <span>Amen Invest · usage interne</span>
      </footer>
    </div>
  )
}