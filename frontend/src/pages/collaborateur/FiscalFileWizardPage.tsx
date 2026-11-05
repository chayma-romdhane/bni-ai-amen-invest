import { useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Progress } from '@/components/ui/progress'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import { buildFiscalReport, buildRecommendations, emptyClientFile, simulateTax } from '@/services/taxDemo'
import type { ClientFile } from '@/types'
import { formatCurrency } from '@/utils/format'

const STEPS = [
  'Identification',
  'Revenus',
  'Patrimoine',
  'Contrôle',
  'Base imposable',
  'Simulation',
  'Rapport',
]

export function FiscalFileWizardPage() {
  const { id } = useParams()
  const isNew = !id || id === 'nouveau'
  const { state, currentUser, saveClientFile } = useAppStore()
  const existing = state.clientFiles.find((c) => c.id === id)
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [file, setFile] = useState<ClientFile>(
    () => existing ?? emptyClientFile(currentUser?.id ?? 'u-col-1'),
  )

  const issues = useMemo(() => {
    const list: string[] = []
    if (!file.firstName || !file.lastName) list.push('Nom et prénom à renseigner')
    if (file.incomeDeclared < 0 || file.mobileIncome < 0 || file.capitalGains < 0)
      list.push('Les montants de revenus ne peuvent pas être négatifs')
    if (file.wealthTotal < 0) list.push('Le patrimoine déclaré est incohérent')
    if (!file.investments) list.push('Placements à confirmer')
    if (!file.personalSituation) list.push('Situation personnelle à confirmer')
    return list
  }, [file])

  const sim = useMemo(() => simulateTax(file, state.fiscalParams), [file, state.fiscalParams])

  function patch(partial: Partial<ClientFile>) {
    setFile((f) => ({ ...f, ...partial, updatedAt: new Date().toISOString() }))
  }

  function saveDraft(status?: ClientFile['status']) {
    const next = { ...file, status: status ?? file.status, updatedAt: new Date().toISOString() }
    saveClientFile(next)
    setFile(next)
    toast.success('Dossier enregistré')
    if (isNew) navigate(`/collaborateur/fiscal/dossier/${next.id}`, { replace: true })
  }

  function generate() {
    const recs = buildRecommendations(file, state.fiscalParams)
    const report = buildFiscalReport(file, sim, recs)
    const next: ClientFile = {
      ...file,
      simulation: sim,
      report,
      status: 'rapport_genere',
      updatedAt: new Date().toISOString(),
    }
    saveClientFile(next)
    toast.success('Rapport de démonstration généré')
    navigate(`/collaborateur/fiscal/rapport/${next.id}`)
  }

  return (
    <div>
      <PageHeader
        title={isNew ? 'Nouveau dossier fiscal' : `Dossier ${file.internalId}`}
        description="Parcours guidé de démonstration. Les dossiers ne correspondent pas à de vrais clients. Aucun calcul n’est certifié."
        breadcrumbs={[
          { label: 'Conseil fiscal', href: '/collaborateur/fiscal' },
          { label: isNew ? 'Nouveau' : file.internalId },
        ]}
      />
      <Progress value={(step / 7) * 100} className="mb-2" />
      <p className="mb-6 text-xs text-amen-muted">
        Étape {step} / 7 — {STEPS[step - 1]}
      </p>

      {step === 1 && (
        <section className="max-w-2xl space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <Label>Prénom</Label>
              <Input className="mt-1" value={file.firstName} onChange={(e) => patch({ firstName: e.target.value })} />
            </div>
            <div>
              <Label>Nom</Label>
              <Input className="mt-1" value={file.lastName} onChange={(e) => patch({ lastName: e.target.value })} />
            </div>
            <div>
              <Label>Identifiant interne fictif</Label>
              <Input className="mt-1" value={file.internalId} onChange={(e) => patch({ internalId: e.target.value })} />
            </div>
            <div>
              <Label>Année fiscale</Label>
              <Input
                className="mt-1"
                type="number"
                value={file.fiscalYear}
                onChange={(e) => patch({ fiscalYear: Number(e.target.value) })}
              />
            </div>
            <div>
              <Label>Résidence fiscale</Label>
              <Input className="mt-1" value={file.taxResidence} onChange={(e) => patch({ taxResidence: e.target.value })} />
            </div>
            <div>
              <Label>Statut</Label>
              <Select
                className="mt-1"
                value={file.residencyStatus}
                onChange={(e) => patch({ residencyStatus: e.target.value as ClientFile['residencyStatus'] })}
              >
                <option value="resident">Résident</option>
                <option value="non_resident">Non-résident</option>
              </Select>
            </div>
            <div className="sm:col-span-2">
              <Label>Situation personnelle</Label>
              <Input
                className="mt-1"
                value={file.personalSituation}
                onChange={(e) => patch({ personalSituation: e.target.value })}
              />
            </div>
          </div>
        </section>
      )}

      {step === 2 && (
        <section className="max-w-2xl space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <p className="text-sm text-amen-muted">Saisissez les montants en TND. Tableaux dynamiques de démonstration.</p>
          <div className="overflow-hidden rounded-md border border-amen-border">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left text-xs uppercase text-amen-muted">
                <tr>
                  <th className="px-3 py-2">Type de revenu</th>
                  <th className="px-3 py-2">Montant</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-t">
                  <td className="px-3 py-2">Revenus déclarés</td>
                  <td className="px-3 py-2">
                    <Input type="number" value={file.incomeDeclared} onChange={(e) => patch({ incomeDeclared: Number(e.target.value) })} />
                  </td>
                </tr>
                <tr className="border-t">
                  <td className="px-3 py-2">Revenus mobiliers</td>
                  <td className="px-3 py-2">
                    <Input type="number" value={file.mobileIncome} onChange={(e) => patch({ mobileIncome: Number(e.target.value) })} />
                  </td>
                </tr>
                <tr className="border-t">
                  <td className="px-3 py-2">Plus-values</td>
                  <td className="px-3 py-2">
                    <Input type="number" value={file.capitalGains} onChange={(e) => patch({ capitalGains: Number(e.target.value) })} />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      )}

      {step === 3 && (
        <section className="max-w-2xl space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div>
            <Label>Patrimoine déclaré (TND)</Label>
            <Input className="mt-1" type="number" value={file.wealthTotal} onChange={(e) => patch({ wealthTotal: Number(e.target.value) })} />
          </div>
          <div>
            <Label>Placements</Label>
            <Textarea className="mt-1" value={file.investments} onChange={(e) => patch({ investments: e.target.value })} />
          </div>
          <div>
            <Label>Versements CEA (TND)</Label>
            <Input
              className="mt-1"
              type="number"
              value={file.ceaContributions ?? 0}
              onChange={(e) => patch({ ceaContributions: Number(e.target.value) })}
            />
          </div>
          <div>
            <Label>Notes</Label>
            <Textarea className="mt-1" value={file.notes ?? ''} onChange={(e) => patch({ notes: e.target.value })} />
          </div>
        </section>
      )}

      {step === 4 && (
        <section className="max-w-2xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <h3 className="font-semibold text-amen-navy">Contrôle de cohérence</h3>
          {issues.length === 0 ? (
            <p className="text-sm text-amen-green">Aucun écart bloquant détecté dans ce scénario de démonstration.</p>
          ) : (
            <ul className="list-disc space-y-1 pl-5 text-sm text-amen-warn">
              {issues.map((i) => (
                <li key={i}>{i}</li>
              ))}
            </ul>
          )}
          <p className="text-xs text-amen-muted">
            Justificatifs attendus (indicatif) : avis d’opéré, relevés de compte-titres, justificatifs CEA, pièces d’identité.
          </p>
        </section>
      )}

      {step === 5 && (
        <section className="max-w-2xl space-y-3 rounded-lg border border-amen-border bg-white p-5 text-sm">
          <p>
            Revenus pris en compte : <strong>{formatCurrency(sim.incomes)}</strong>
          </p>
          <p>
            Déductions retenues (paramètre démo) : <strong>{formatCurrency(sim.deductions)}</strong>
          </p>
          <p>
            Base imposable estimée : <strong>{formatCurrency(sim.taxableBase)}</strong>
          </p>
          <p className="text-xs text-amen-muted">{state.fiscalParams.disclaimer}</p>
        </section>
      )}

      {step === 6 && (
        <section className="max-w-2xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <p className="text-2xl font-semibold text-amen-navy">{formatCurrency(sim.estimatedTax)}</p>
          <p className="text-sm text-amen-muted">Impôt estimé — simulation de démonstration</p>
          <ul className="space-y-1 text-sm">
            {sim.brackets.map((b) => (
              <li key={b.label} className="flex justify-between border-b border-amen-border py-1">
                <span>{b.label}</span>
                <span>{formatCurrency(b.amount)}</span>
              </li>
            ))}
          </ul>
          <ul className="list-disc pl-5 text-xs text-amen-muted">
            {sim.hypotheses.map((h) => (
              <li key={h}>{h}</li>
            ))}
          </ul>
          <Button
            variant="outline"
            onClick={() => {
              saveClientFile({ ...file, simulation: sim, status: 'simulation_effectuee' })
              toast.success('Simulation enregistrée')
            }}
          >
            Enregistrer la simulation
          </Button>
        </section>
      )}

      {step === 7 && (
        <section className="max-w-2xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <p className="text-sm text-amen-muted">
            Le rapport comprendra une synthèse, le détail des calculs, des recommandations à examiner et les réserves
            de démonstration.
          </p>
          <div className="flex flex-wrap gap-2">
            <Button onClick={generate}>Générer le rapport</Button>
            <Button asChild variant="secondary">
              <Link to="/collaborateur/fiscal">Retour aux dossiers</Link>
            </Button>
          </div>
        </section>
      )}

      <div className="mt-6 flex flex-wrap gap-2">
        {step > 1 && (
          <Button variant="secondary" onClick={() => setStep((s) => s - 1)}>
            Précédent
          </Button>
        )}
        <Button variant="outline" onClick={() => saveDraft('en_preparation')}>
          Enregistrer le brouillon
        </Button>
        {step < 7 && (
          <Button
            onClick={() => {
              if (step === 1 && (!file.firstName || !file.lastName)) {
                toast.error('Identité requise')
                return
              }
              setStep((s) => s + 1)
            }}
          >
            Continuer
          </Button>
        )}
      </div>
    </div>
  )
}
