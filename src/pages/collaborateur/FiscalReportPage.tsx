import { Link, useParams } from 'react-router-dom'
import { toast } from 'sonner'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { PageHeader } from '@/components/shared/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { useAppStore } from '@/hooks/useAppStore'
import { formatCurrency, formatDate } from '@/utils/format'

export function FiscalReportPage() {
  const { id } = useParams()
  const { state, currentUser, saveClientFile } = useAppStore()
  const file = state.clientFiles.find((c) => c.id === id)

  if (!file || !file.report) {
    return (
      <div>
        <p>Rapport introuvable. Générez-le depuis le parcours dossier.</p>
        <Button asChild className="mt-4">
          <Link to="/collaborateur/fiscal">Retour</Link>
        </Button>
      </div>
    )
  }

  const sim = file.simulation
  const canValidate = currentUser?.role === 'expert_fiscal' || currentUser?.role === 'comite_risques'

  return (
    <div>
      <div className="no-print mb-4 flex flex-wrap items-start justify-between gap-3">
        <PageHeader
          title="Rapport patrimonial et fiscal"
          breadcrumbs={[
            { label: 'Conseil fiscal', href: '/collaborateur/fiscal' },
            { label: 'Rapport' },
          ]}
        />
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => window.print()}>
            Imprimer / PDF
          </Button>
          {canValidate && (
            <Button
              onClick={() => {
                saveClientFile({
                  ...file,
                  status: 'valide',
                  report: {
                    ...file.report!,
                    validatedBy: currentUser.id,
                    validatedAt: new Date().toISOString(),
                  },
                })
                toast.success('Rapport validé (démonstration)')
              }}
            >
              Valider le rapport
            </Button>
          )}
          {file.status !== 'en_attente_validation' && file.status !== 'valide' && (
            <Button
              variant="secondary"
              onClick={() => {
                saveClientFile({ ...file, status: 'en_attente_validation' })
                toast.message('Rapport soumis à validation')
              }}
            >
              Soumettre à validation
            </Button>
          )}
        </div>
      </div>

      <article className="print-area mx-auto max-w-3xl space-y-8 rounded-lg border border-amen-border bg-white p-8 shadow-card">
        <header className="border-b-2 border-amen-navy pb-4">
          <BrandLogo className="h-10" />
          <p className="mt-3 text-xs uppercase tracking-widest text-amen-muted">
            BNI-AI · Rapport personnalisé — Conseil patrimonial et fiscal
          </p>
          <h1 className="mt-2 text-2xl font-semibold text-amen-navy">
            {file.firstName} {file.lastName}
          </h1>
          <p className="text-sm text-amen-muted">
            {file.internalId} · Année {file.fiscalYear} · {formatDate(file.report.generatedAt)}
          </p>
          <Badge className="mt-2" variant="muted">
            Document de démonstration
          </Badge>
        </header>

        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">1. Page de garde</h2>
          <p className="mt-2 text-sm">Prototype Amen Invest — aucun client réel.</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">2. Résumé exécutif</h2>
          <p className="mt-2 text-sm leading-relaxed">{file.report.executiveSummary}</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">3. Situation fiscale</h2>
          <p className="mt-2 text-sm">{file.report.situation}</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">4. Données prises en compte</h2>
          <p className="mt-2 text-sm">{file.report.dataUsed}</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">5. Détail des calculs</h2>
          <pre className="mt-2 whitespace-pre-wrap text-sm">{file.report.calculationDetail}</pre>
        </section>
        {sim && (
          <>
            <section>
              <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">6. Base imposable estimée</h2>
              <p className="mt-2 text-sm">{formatCurrency(sim.taxableBase)}</p>
            </section>
            <section>
              <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">7. Impôt simulé</h2>
              <p className="mt-2 text-xl font-semibold text-amen-navy">{formatCurrency(sim.estimatedTax)}</p>
            </section>
            <section>
              <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">8. Comparaison des scénarios</h2>
              <div className="mt-4 h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={[
                      { name: 'Revenus', montant: sim.incomes },
                      { name: 'Déductions', montant: sim.deductions },
                      { name: 'Base', montant: sim.taxableBase },
                      { name: 'Impôt', montant: sim.estimatedTax },
                    ]}
                  >
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis unit=" TND" width={72} />
                    <Tooltip formatter={(value: number) => [`${value} TND`, 'Montant']} />
                    <Bar dataKey="montant" fill="#082D59" name="Montant (TND)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          </>
        )}
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">9. Informations manquantes</h2>
          {file.report.missingInformation?.length ? (
            <ul className="mt-2 list-disc pl-5 text-sm text-amen-warn">
              {file.report.missingInformation.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-sm text-amen-muted">Aucun écart bloquant identifié dans ce scénario de démonstration.</p>
          )}
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">10. Recommandations (distinctes des obligations légales)</h2>
          <p className="mt-2 text-xs text-amen-warn">
            Les éléments ci-dessous sont des pistes de travail. Ils ne constituent pas des obligations légales tunisiennes et ne remplacent pas un avis d’expert fiscal.
          </p>
          <div className="mt-3 space-y-3">
            {file.report.recommendations.map((r) => (
              <div key={r.id} className="rounded-md border border-amen-border p-3 text-sm">
                <p className="font-medium text-amen-navy">{r.objective}</p>
                <p className="mt-1 text-amen-muted">Données : {r.dataUsed}</p>
                <p>Règle à vérifier : {r.ruleToVerify}</p>
                {r.potentialBenefit && <p>Bénéfice potentiel estimé : {r.potentialBenefit}</p>}
                <p>Éligibilité : {r.eligibility}</p>
                <p className="text-amen-warn">Risques : {r.risks}</p>
                <p className="text-xs">Sources : {r.sources} · Statut : {r.validationStatus}</p>
              </div>
            ))}
          </div>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">11. Sources et références</h2>
          <p className="mt-2 text-sm">{file.report.sources}</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">12. Hypothèses et réserves</h2>
          <p className="mt-2 whitespace-pre-wrap text-sm">{file.report.hypotheses}</p>
        </section>
        <section>
          <h2 className="border-l-4 border-amen-green pl-3 text-lg font-semibold">13. Validation de l’expert</h2>
          <p className="mt-2 text-sm">
            {file.report.validatedAt
              ? `Validé le ${formatDate(file.report.validatedAt)}`
              : 'En attente de validation par un expert fiscal.'}
          </p>
        </section>
      </article>
    </div>
  )
}
