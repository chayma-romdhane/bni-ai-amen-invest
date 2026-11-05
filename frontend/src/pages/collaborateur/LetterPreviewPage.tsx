import { Link, useParams } from 'react-router-dom'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'

export function LetterPreviewPage() {
  const { id } = useParams()
  const { state } = useAppStore()
  const letter = state.letters.find((l) => l.id === id)

  if (!letter) return <p>Lettre introuvable</p>

  return (
    <div>
      <div className="no-print mb-4 flex flex-wrap gap-2">
        <PageHeader title="Aperçu de la lettre" breadcrumbs={[{ label: 'Lettres', href: '/collaborateur/lettres' }, { label: 'Aperçu' }]} />
        <Button onClick={() => window.print()}>Imprimer / PDF</Button>
        <Button asChild variant="secondary"><Link to={`/collaborateur/lettres/${letter.id}`}>Modifier</Link></Button>
      </div>
      <article className="print-area mx-auto max-w-3xl rounded-lg border border-amen-border bg-white p-8 shadow-card">
        <header className="border-b-2 border-amen-navy pb-4">
          <BrandLogo className="h-10" />
          <p className="mt-3 text-xs uppercase tracking-widest text-amen-muted">BNI-AI · Lettre patrimoniale</p>
          <h1 className="mt-2 text-2xl font-semibold text-amen-navy">{letter.title}</h1>
          <p className="text-sm text-amen-muted">
            Période {formatDate(letter.startDate)} — {formatDate(letter.endDate)} · {letter.audience}
          </p>
        </header>
        {(
          [
            ['Éditorial', letter.content.editorial],
            ['Synthèse des actualités', letter.content.newsSummary],
            ['Changements réglementaires', letter.content.regulatoryChanges],
            ['Impacts potentiels pour les investisseurs', letter.content.investorImpacts],
            ['Rubrique patrimoniale', letter.content.patrimonialSection],
            ['Points d’attention', letter.content.attentionPoints],
            ['Sources et références', letter.content.sources],
          ] as const
        ).map(([title, body]) => (
          <section key={title} className="mt-6">
            <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold text-amen-navy">{title}</h2>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-amen-text">{body || '—'}</p>
          </section>
        ))}
        <footer className="mt-8 border-t border-amen-border pt-4 text-xs text-amen-muted">
          {letter.content.disclaimer}
          <br />
          Statut : {letter.status}
          {letter.validatedAt ? ` · Validée le ${formatDate(letter.validatedAt)}` : ''}
        </footer>
      </article>
    </div>
  )
}
