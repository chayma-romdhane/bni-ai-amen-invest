import { useState } from 'react'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Progress } from '@/components/ui/progress'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import type { Domain, DocumentType } from '@/types'

export function AddDocumentPage() {
  const { addNovelty } = useAppStore()
  const [step, setStep] = useState<'form' | 'analysis' | 'review'>('form')
  const [progress, setProgress] = useState(0)
  const [fileName, setFileName] = useState('')
  const [form, setForm] = useState({
    title: '',
    description: '',
    type: 'circulaire' as DocumentType,
    domain: 'juridique' as Domain,
    authority: 'Conseil du Marché Financier',
    language: 'fr' as 'fr' | 'ar',
    publicationDate: new Date().toISOString().slice(0, 10),
    effectiveDate: '',
    reference: '',
    authorityUrl: 'https://www.cmf.tn',
    comments: '',
  })

  function runAnalysis() {
    if (!form.title || !fileName) {
      toast.error('Fichier et titre requis')
      return
    }
    setStep('analysis')
    setProgress(0)
    let p = 0
    const t = setInterval(() => {
      p += 12
      setProgress(Math.min(p, 100))
      if (p >= 100) {
        clearInterval(t)
        setStep('review')
      }
    }, 180)
  }

  function confirm() {
    addNovelty({
      title: `[Démo] ${form.title}`,
      type: form.type,
      authority: form.authority,
      authorityUrl: form.authorityUrl,
      publicationDate: form.publicationDate,
      effectiveDate: form.effectiveDate || undefined,
      domain: form.domain,
      summary: form.description || 'Document ajouté manuellement dans le prototype.',
      impact: 'Impact à confirmer lors de la validation du comité.',
      language: form.language,
      references: form.reference ? [form.reference] : [],
      changes: ['Classification simulée', 'Aucun doublon critique détecté (simulation)'],
      status: 'en_attente_validation',
    })
    toast.success('Document déposé — en attente de validation du comité')
    setStep('form')
    setFileName('')
  }

  return (
    <div>
      <PageHeader
        title="Ajout manuel d’un document"
        description="Déposez un fichier et renseignez ses métadonnées. L’analyse (doublon, classification, résumé) est simulée — pas d’OCR ni d’ingestion RAG réelle."
      />
      {step === 'form' && (
        <div className="max-w-2xl space-y-4 rounded-lg border border-amen-border bg-white p-5">
          <div>
            <Label>Fichier (PDF, DOCX, image, texte)</Label>
            <Input
              className="mt-1"
              type="file"
              accept=".pdf,.docx,.png,.jpg,.jpeg,.txt,.eml"
              onChange={(e) => setFileName(e.target.files?.[0]?.name ?? '')}
            />
            {fileName && <p className="mt-1 text-xs text-amen-muted">Sélectionné : {fileName}</p>}
          </div>
          <div>
            <Label>Titre</Label>
            <Input className="mt-1" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          </div>
          <div>
            <Label>Description</Label>
            <Textarea className="mt-1" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label>Type</Label>
              <Select className="mt-1" value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value as DocumentType })}>
                {['loi','decret','circulaire','reglement','instruction','avis','procedure','autre'].map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </Select>
            </div>
            <div>
              <Label>Domaine</Label>
              <Select className="mt-1" value={form.domain} onChange={(e) => setForm({ ...form, domain: e.target.value as Domain })}>
                {['juridique','fiscalite','marche_financier','conformite','procedures_internes'].map((d) => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </Select>
            </div>
            <div>
              <Label>Autorité</Label>
              <Input className="mt-1" value={form.authority} onChange={(e) => setForm({ ...form, authority: e.target.value })} />
            </div>
            <div>
              <Label>Langue</Label>
              <Select className="mt-1" value={form.language} onChange={(e) => setForm({ ...form, language: e.target.value as 'fr' | 'ar' })}>
                <option value="fr">Français</option>
                <option value="ar">Arabe</option>
              </Select>
            </div>
            <div>
              <Label>Date de publication</Label>
              <Input className="mt-1" type="date" value={form.publicationDate} onChange={(e) => setForm({ ...form, publicationDate: e.target.value })} />
            </div>
            <div>
              <Label>Date d’effet</Label>
              <Input className="mt-1" type="date" value={form.effectiveDate} onChange={(e) => setForm({ ...form, effectiveDate: e.target.value })} />
            </div>
            <div>
              <Label>Référence</Label>
              <Input className="mt-1" value={form.reference} onChange={(e) => setForm({ ...form, reference: e.target.value })} />
            </div>
            <div>
              <Label>URL source</Label>
              <Input className="mt-1" value={form.authorityUrl} onChange={(e) => setForm({ ...form, authorityUrl: e.target.value })} />
            </div>
          </div>
          <div>
            <Label>Commentaires</Label>
            <Textarea className="mt-1" value={form.comments} onChange={(e) => setForm({ ...form, comments: e.target.value })} />
          </div>
          <Button onClick={runAnalysis}>Lancer l’analyse simulée</Button>
        </div>
      )}

      {step === 'analysis' && (
        <div className="max-w-lg rounded-lg border border-amen-border bg-white p-6">
          <p className="font-medium text-amen-navy">Analyse en cours (simulation)…</p>
          <Progress className="mt-4" value={progress} />
          <ul className="mt-4 space-y-1 text-sm text-amen-muted">
            <li>Détection de doublon…</li>
            <li>Identification de version antérieure…</li>
            <li>Classification du document…</li>
            <li>Résumé des modifications…</li>
          </ul>
        </div>
      )}

      {step === 'review' && (
        <div className="max-w-xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <p className="font-semibold text-amen-navy">Résultats simulés</p>
          <p className="text-sm text-amen-muted">Aucun doublon critique. Classification proposée : {form.domain} / {form.type}.</p>
          <p className="text-sm">Impact proposé : revue des procédures internes concernées.</p>
          <p className="text-xs text-amen-warn">Le document ne sera pas publié avant validation du comité.</p>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setStep('form')}>Corriger</Button>
            <Button onClick={confirm}>Confirmer le dépôt</Button>
          </div>
        </div>
      )}
    </div>
  )
}
