import { useMemo, useState } from 'react'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'
import { simulateWealthTax } from '@/services/taxDemo'
import { formatCurrency } from '@/utils/format'

export function WealthTaxPage() {
  const { state, updateFiscalParams } = useAppStore()
  const [fileId, setFileId] = useState(state.clientFiles[0]?.id ?? '')
  const file = state.clientFiles.find((c) => c.id === fileId)
  const [wealth, setWealth] = useState(file?.wealthTotal ?? 0)
  const [rate, setRate] = useState(state.fiscalParams.wealthTaxRate)

  const result = useMemo(() => simulateWealthTax(wealth, rate), [wealth, rate])

  return (
    <div className="space-y-6">
      <PageHeader
        title="Impôt sur la fortune — évaluation indicative"
        description="Module de démonstration. Le taux et les exclusions sont des paramètres configurables, et non un barème tunisien officiel vérifié."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div>
            <Label>Dossier fictif</Label>
            <Select
              className="mt-1"
              value={fileId}
              onChange={(e) => {
                setFileId(e.target.value)
                const next = state.clientFiles.find((c) => c.id === e.target.value)
                if (next) setWealth(next.wealthTotal)
              }}
            >
              {state.clientFiles.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.firstName} {c.lastName}
                </option>
              ))}
            </Select>
          </div>
          <div>
            <Label>Patrimoine déclaré (TND)</Label>
            <Input className="mt-1" type="number" value={wealth} onChange={(e) => setWealth(Number(e.target.value))} />
          </div>
          <div>
            <Label>Taux de démonstration (%)</Label>
            <Input
              className="mt-1"
              type="number"
              step="0.1"
              value={rate}
              onChange={(e) => setRate(Number(e.target.value))}
            />
          </div>
          <Button
            variant="outline"
            onClick={() => {
              updateFiscalParams({ wealthTaxRate: rate })
            }}
          >
            Enregistrer le paramètre (démo)
          </Button>
        </div>
        <div className="rounded-lg border border-amen-border bg-white p-5 text-sm">
          <p>Patrimoine déclaré : {formatCurrency(result.declared)}</p>
          <p className="mt-2">Éléments exclus : {formatCurrency(result.excluded)}</p>
          <p className="text-xs text-amen-muted">{result.exclusionReason}</p>
          <p className="mt-3">Base imposable estimée : {formatCurrency(result.base)}</p>
          <p className="mt-1 text-xl font-semibold text-amen-navy">Impôt indicatif : {formatCurrency(result.tax)}</p>
          <p className="mt-4 text-xs text-amen-warn">
            Points à vérifier par un expert fiscal. Ce calcul n’est pas une règle tunisienne actuelle certifiée.
          </p>
        </div>
      </div>
    </div>
  )
}
