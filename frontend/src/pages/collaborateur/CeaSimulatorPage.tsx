import { useMemo, useState } from 'react'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'
import { simulateCea } from '@/services/taxDemo'
import { formatCurrency } from '@/utils/format'

export function CeaSimulatorPage() {
  const { state, updateFiscalParams } = useAppStore()
  const [fileId, setFileId] = useState(state.clientFiles[0]?.id ?? '')
  const file = state.clientFiles.find((c) => c.id === fileId)
  const [year, setYear] = useState(file?.fiscalYear ?? 2025)
  const [contributions, setContributions] = useState(file?.ceaContributions ?? 0)
  const [income, setIncome] = useState(file?.incomeDeclared ?? 0)
  const [maxC, setMaxC] = useState(state.fiscalParams.ceaMaxContribution)

  const result = useMemo(
    () => simulateCea(contributions, maxC, income),
    [contributions, maxC, income],
  )

  return (
    <div className="space-y-6">
      <PageHeader
        title="Simulateur CEA"
        description="Compte Épargne en Actions — simulation de démonstration fondée sur des paramètres configurables, à valider par un expert fiscal."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div>
            <Label>Dossier fictif</Label>
            <Select
              className="mt-1"
              value={fileId}
              onChange={(e) => {
                const id = e.target.value
                setFileId(id)
                const next = state.clientFiles.find((c) => c.id === id)
                if (next) {
                  setYear(next.fiscalYear)
                  setContributions(next.ceaContributions ?? 0)
                  setIncome(next.incomeDeclared)
                }
              }}
            >
              {state.clientFiles.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.firstName} {c.lastName}
                </option>
              ))}
            </Select>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label>Année fiscale</Label>
              <Input className="mt-1" type="number" value={year} onChange={(e) => setYear(Number(e.target.value))} />
            </div>
            <div>
              <Label>Versements (TND)</Label>
              <Input
                className="mt-1"
                type="number"
                value={contributions}
                onChange={(e) => setContributions(Number(e.target.value))}
              />
            </div>
            <div>
              <Label>Revenus concernés (TND)</Label>
              <Input className="mt-1" type="number" value={income} onChange={(e) => setIncome(Number(e.target.value))} />
            </div>
            <div>
              <Label>Plafond configurable (TND)</Label>
              <Input className="mt-1" type="number" value={maxC} onChange={(e) => setMaxC(Number(e.target.value))} />
            </div>
          </div>
          <Button
            variant="outline"
            onClick={() => {
              updateFiscalParams({ ceaMaxContribution: maxC })
              toast.success('Paramètre CEA enregistré (démonstration)')
            }}
          >
            Enregistrer le plafond de démonstration
          </Button>
        </div>
        <div className="rounded-lg border border-amen-border bg-white p-5 text-sm">
          <p>Montant retenu : {formatCurrency(result.eligibleAmount)}</p>
          <p className="mt-2">Avantage potentiel estimé : {formatCurrency(result.estimatedAdvantage)}</p>
          <p className="mt-1 text-xs text-amen-muted">Hypothèse pédagogique (10 % du montant retenu) — non officielle.</p>
          <h3 className="mt-4 font-semibold text-amen-navy">Conditions à vérifier</h3>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            {result.checks.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
          <p className="mt-4 text-xs text-amen-warn">{result.disclaimer}</p>
        </div>
      </div>
    </div>
  )
}
