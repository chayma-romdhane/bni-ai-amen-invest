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
import type { PatrimonialLetter } from '@/types'
import { uid } from '@/utils/format'

export function LetterWizardPage() {
  const { id } = useParams()
  const isNew = !id || id === 'nouvelle'
  const { state, currentUser, saveLetter } = useAppStore()
  const existing = state.letters.find((l) => l.id === id)
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [letter, setLetter] = useState<PatrimonialLetter>(() => existing ?? {
    id: uid('let'),
    title: '',
    period: 'mensuelle',
    startDate: new Date().toISOString().slice(0, 10),
    endDate: new Date().toISOString().slice(0, 10),
    language: 'fr',
    audience: 'Clients patrimoniaux',
    letterType: 'mensuelle_standard',
    selectedNoveltyIds: [],
    content: {
      editorial: '',
      newsSummary: '',
      regulatoryChanges: '',
      investorImpacts: '',
      patrimonialSection: '',
      attentionPoints: '',
      sources: '',
      disclaimer: 'Document de démonstration Amen Invest / BNI-AI. Ne constitue pas un conseil en investissement personnalisé. Aucun envoi client n’est simulé.',
    },
    status: 'brouillon',
    createdBy: currentUser!.id,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  })

  const news = state.novelties.filter((n) => n.status === 'integre' || n.status === 'valide')
  const progress = (step / 5) * 100

  const selectedNews = useMemo(
    () => news.filter((n) => letter.selectedNoveltyIds.includes(n.id)),
    [news, letter.selectedNoveltyIds],
  )

  function generateDraft() {
    setLetter((l) => ({
      ...l,
      content: {
        ...l.content,
        editorial:
          l.content.editorial ||
          `Chers clients, cette lettre patrimoniale de démonstration couvre la période du ${l.startDate} au ${l.endDate}.`,
        newsSummary:
          selectedNews.map((n) => `• ${n.title} — ${n.summary}`).join('\n') ||
          'Aucune actualité sélectionnée.',
        regulatoryChanges:
          selectedNews.map((n) => `• ${n.title} : ${(n.changes ?? []).join('; ') || n.impact}`).join('\n') ||
          'Aucun changement réglementaire sélectionné.',
        investorImpacts:
          'Les éléments ci-dessus sont fournis à titre informatif. Discutez-en avec votre conseiller Amen Invest.',
        patrimonialSection:
          l.content.patrimonialSection ||
          'Rubrique patrimoniale : points d’attention sur la diversification, la fiscalité des titres et le suivi des placements (contenu de démonstration).',
        attentionPoints:
          'Vérifier la pertinence des informations pour chaque profil client. Prototype uniquement.',
        sources: selectedNews.map((n) => `${n.title} (${n.authority})`).join('\n'),
      },
      updatedAt: new Date().toISOString(),
    }))
    setStep(4)
    toast.success('Brouillon généré (simulation)')
  }

  function persist(status?: PatrimonialLetter['status']) {
    const next = {
      ...letter,
      status: status ?? letter.status,
      updatedAt: new Date().toISOString(),
      validatedAt: status === 'validee' ? new Date().toISOString() : letter.validatedAt,
      validatedBy: status === 'validee' ? currentUser?.id : letter.validatedBy,
    }
    saveLetter(next)
    setLetter(next)
    toast.success(status === 'validee' ? 'Lettre validée' : 'Lettre enregistrée')
    if (status === 'validee') navigate(`/collaborateur/lettres/${next.id}/apercu`)
  }

  return (
    <div>
      <PageHeader
        title={isNew ? 'Créer une lettre patrimoniale' : 'Modifier la lettre'}
        description={`Étape ${step} sur 5`}
      />
      <Progress value={progress} className="mb-6" />

      {step === 1 && (
        <div className="max-w-xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <div><Label>Titre</Label><Input className="mt-1" value={letter.title} onChange={(e) => setLetter({ ...letter, title: e.target.value })} /></div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label>Période</Label>
              <Select className="mt-1" value={letter.period} onChange={(e) => setLetter({ ...letter, period: e.target.value as 'mensuelle' | 'trimestrielle' })}>
                <option value="mensuelle">Mensuelle</option>
                <option value="trimestrielle">Trimestrielle</option>
              </Select>
            </div>
            <div>
              <Label>Langue</Label>
              <Select className="mt-1" value={letter.language} onChange={(e) => setLetter({ ...letter, language: e.target.value as 'fr' | 'ar' })}>
                <option value="fr">Français</option>
                <option value="ar">Arabe</option>
              </Select>
            </div>
            <div><Label>Début</Label><Input className="mt-1" type="date" value={letter.startDate} onChange={(e) => setLetter({ ...letter, startDate: e.target.value })} /></div>
            <div><Label>Fin</Label><Input className="mt-1" type="date" value={letter.endDate} onChange={(e) => setLetter({ ...letter, endDate: e.target.value })} /></div>
          </div>
          <div><Label>Public cible</Label><Input className="mt-1" value={letter.audience} onChange={(e) => setLetter({ ...letter, audience: e.target.value })} /></div>
          <div><Label>Type de lettre</Label><Input className="mt-1" value={letter.letterType} onChange={(e) => setLetter({ ...letter, letterType: e.target.value })} /></div>
          <Button onClick={() => { if (!letter.title) { toast.error('Titre requis'); return } setStep(2) }}>Continuer</Button>
        </div>
      )}

      {step === 2 && (
        <div className="max-w-2xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <p className="text-sm text-amen-muted">Sélectionnez les actualités validées à intégrer.</p>
          {news.map((n) => {
            const checked = letter.selectedNoveltyIds.includes(n.id)
            return (
              <label key={n.id} className="flex gap-3 rounded-md border border-amen-border p-3 text-sm">
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={() =>
                    setLetter({
                      ...letter,
                      selectedNoveltyIds: checked
                        ? letter.selectedNoveltyIds.filter((x) => x !== n.id)
                        : [...letter.selectedNoveltyIds, n.id],
                    })
                  }
                />
                <span>
                  <span className="font-medium text-amen-navy">{n.title}</span>
                  <span className="mt-1 block text-amen-muted">{n.summary}</span>
                </span>
              </label>
            )
          })}
          <div>
            <Label>Dossier client fictif (optionnel)</Label>
            <Select
              className="mt-1"
              value={letter.clientId ?? ''}
              onChange={(e) => setLetter({ ...letter, clientId: e.target.value || undefined })}
            >
              <option value="">Aucune personnalisation</option>
              {state.clientFiles.map((c) => (
                <option key={c.id} value={c.id}>{c.firstName} {c.lastName} ({c.internalId})</option>
              ))}
            </Select>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setStep(1)}>Précédent</Button>
            <Button onClick={() => setStep(3)}>Continuer</Button>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="max-w-lg rounded-lg border border-amen-border bg-white p-6 text-center">
          <p className="font-medium text-amen-navy">Génération du brouillon</p>
          <p className="mt-2 text-sm text-amen-muted">Simulation de rédaction structurée à partir des actualités sélectionnées.</p>
          <div className="mt-4 flex justify-center gap-2">
            <Button variant="secondary" onClick={() => setStep(2)}>Précédent</Button>
            <Button onClick={generateDraft}>Générer le brouillon</Button>
          </div>
        </div>
      )}

      {step === 4 && (
        <div className="max-w-3xl space-y-3 rounded-lg border border-amen-border bg-white p-5">
          {(
            [
              ['editorial', 'Éditorial'],
              ['newsSummary', 'Synthèse des actualités'],
              ['regulatoryChanges', 'Changements réglementaires'],
              ['investorImpacts', 'Impacts investisseurs'],
              ['patrimonialSection', 'Rubrique patrimoniale'],
              ['attentionPoints', 'Points d’attention'],
              ['sources', 'Sources'],
              ['disclaimer', 'Mentions de prudence'],
            ] as const
          ).map(([key, label]) => (
            <div key={key}>
              <Label>{label}</Label>
              <Textarea
                className="mt-1"
                value={letter.content[key]}
                onChange={(e) =>
                  setLetter({ ...letter, content: { ...letter.content, [key]: e.target.value } })
                }
              />
            </div>
          ))}
          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => setStep(2)}>Précédent</Button>
            <Button variant="outline" onClick={() => persist('brouillon')}>Enregistrer le brouillon</Button>
            <Button onClick={() => setStep(5)}>Continuer vers validation</Button>
          </div>
        </div>
      )}

      {step === 5 && (
        <div className="max-w-lg space-y-3 rounded-lg border border-amen-border bg-white p-5">
          <p className="text-sm text-amen-muted">
            La lettre reste en brouillon tant qu’elle n’est pas validée. La validation enregistre la décision et la date.
          </p>
          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => setStep(4)}>Précédent</Button>
            <Button variant="outline" onClick={() => persist('en_attente_validation')}>Soumettre à validation</Button>
            <Button onClick={() => persist('validee')}>Valider la lettre</Button>
            <Button asChild variant="ghost">
              <Link to={`/collaborateur/lettres/${letter.id}/apercu`} onClick={() => persist('brouillon')}>
                Prévisualiser
              </Link>
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
