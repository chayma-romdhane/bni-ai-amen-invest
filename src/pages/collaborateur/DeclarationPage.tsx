import { useMemo, useState } from 'react'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import { simulateTax } from '@/services/taxDemo'
import { formatCurrency } from '@/utils/format'

export function DeclarationPage() {
  const { state, saveClientFile } = useAppStore()
  const [fileId, setFileId] = useState(state.clientFiles[0]?.id ?? '')
  const [declarationType, setDeclarationType] = useState('annuelle_revenus')
  const file = state.clientFiles.find((c) => c.id === fileId)
  const [income, setIncome] = useState(file?.incomeDeclared ?? 0)
  const [mobile, setMobile] = useState(file?.mobileIncome ?? 0)
  const [gains, setGains] = useState(file?.capitalGains ?? 0)
  const [notes, setNotes] = useState('')

  const draft = useMemo(() => {
    if (!file) return null
    return simulateTax(
      { ...file, incomeDeclared: income, mobileIncome: mobile, capitalGains: gains },
      state.fiscalParams,
    )
  }, [file, income, mobile, gains, state.fiscalParams])

  return (
    <div className="space-y-6">
      <PageHeader
        title="Déclaration annuelle de revenus"
        description="Préparez une déclaration préremplie de démonstration, modifiable et vérifiable. Aucun dépôt réel n’est effectué."
      />
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div>
            <Label>Dossier client fictif</Label>
            <Select
              className="mt-1"
              value={fileId}
              onChange={(e) => {
                setFileId(e.target.value)
                const next = state.clientFiles.find((c) => c.id === e.target.value)
                if (next) {
                  setIncome(next.incomeDeclared)
                  setMobile(next.mobileIncome)
                  setGains(next.capitalGains)
                }
              }}
            >
              {state.clientFiles.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.firstName} {c.lastName} ({c.internalId})
                </option>
              ))}
            </Select>
          </div>
          <div>
            <Label>Année fiscale</Label>
            <Input className="mt-1" readOnly value={file?.fiscalYear ?? ''} />
          </div>
          <div>
            <Label>Type de déclaration</Label>
            <Select className="mt-1" value={declarationType} onChange={(e) => setDeclarationType(e.target.value)}>
              <option value="annuelle_revenus">Déclaration annuelle des revenus</option>
              <option value="plus_values">Focus plus-values (démo)</option>
              <option value="non_resident">Non-résident (démo)</option>
            </Select>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <Label>Revenus</Label>
              <Input className="mt-1" type="number" value={income} onChange={(e) => setIncome(Number(e.target.value))} />
            </div>
            <div>
              <Label>Mobiliers</Label>
              <Input className="mt-1" type="number" value={mobile} onChange={(e) => setMobile(Number(e.target.value))} />
            </div>
            <div>
              <Label>Plus-values</Label>
              <Input className="mt-1" type="number" value={gains} onChange={(e) => setGains(Number(e.target.value))} />
            </div>
          </div>
          <div>
            <Label>Observations</Label>
            <Textarea className="mt-1" value={notes} onChange={(e) => setNotes(e.target.value)} />
          </div>
          <Button
            onClick={() => {
              if (!file || !draft) {
                toast.error('Sélectionnez un dossier fictif')
                return
              }
              saveClientFile({
                ...file,
                incomeDeclared: income,
                mobileIncome: mobile,
                capitalGains: gains,
                notes: notes || file.notes,
                declarationDraft: {
                  type: declarationType,
                  income,
                  mobileIncome: mobile,
                  capitalGains: gains,
                  notes,
                  preparedAt: new Date().toISOString(),
                  estimatedTax: draft.estimatedTax,
                  taxableBase: draft.taxableBase,
                  isDemo: true,
                },
                updatedAt: new Date().toISOString(),
              })
              toast.success('Déclaration préremplie enregistrée localement (démonstration — non officielle)')
            }}
          >
            Préparer la déclaration préremplie
          </Button>
        </div>
        <div className="rounded-lg border border-amen-border bg-white p-5">
          <h3 className="font-semibold text-amen-navy">Récapitulatif</h3>
          {!draft || !file ? (
            <p className="mt-2 text-sm text-amen-muted">Sélectionnez un dossier.</p>
          ) : (
            <div className="mt-4 space-y-2 text-sm">
              <p>Type : {declarationType}</p>
              <p>Base imposable estimée : {formatCurrency(draft.taxableBase)}</p>
              <p>Impôt simulé : {formatCurrency(draft.estimatedTax)}</p>
              {file.declarationDraft && (
                <p className="text-xs text-amen-green">
                  Dernière préparation locale : {file.declarationDraft.preparedAt}
                </p>
              )}
              <p className="text-xs text-amen-muted">{draft.disclaimer}</p>
              <p className="text-xs text-amen-warn">
                Document de travail uniquement. Ce n’est pas une déclaration officielle validée.
              </p>
              <Button className="mt-4" variant="outline" onClick={() => window.print()}>
                Imprimer le document de démonstration
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
