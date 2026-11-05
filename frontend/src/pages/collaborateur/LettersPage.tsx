import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { StatCard } from '@/components/shared/StatCard'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { useAppStore } from '@/hooks/useAppStore'
import { uid } from '@/utils/format'
import { formatDate } from '@/utils/format'
import { FileText } from 'lucide-react'
import { letterStatusLabel } from '@/utils/labels'

const statusVariant: Record<string, 'muted' | 'warn' | 'success' | 'outline'> = {
  brouillon: 'muted',
  en_attente_validation: 'warn',
  validee: 'success',
  archivee: 'outline',
}

export function LettersPage() {
  const { state, currentUser, saveLetter, deleteLetterArchive } = useAppStore()
  const letters = state.letters.filter(
    (l) => currentUser?.role === 'comite_risques' || l.createdBy === currentUser?.id || l.status === 'validee',
  )

  function duplicate(id: string) {
    const src = state.letters.find((l) => l.id === id)
    if (!src || !currentUser) return
    saveLetter({
      ...src,
      id: uid('let'),
      title: `${src.title} (copie)`,
      status: 'brouillon',
      createdBy: currentUser.id,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      validatedAt: undefined,
      validatedBy: undefined,
    })
    toast.success('Lettre dupliquée')
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Lettres patrimoniales"
        description="Créez, modifiez et validez des lettres mensuelles ou trimestrielles destinées aux clients (prototype — aucun envoi réel)."
        actions={
          <Button asChild>
            <Link to="/collaborateur/lettres/nouvelle">Créer une lettre</Link>
          </Button>
        }
      />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Lettres créées" value={letters.length} icon={FileText} />
        <StatCard label="Brouillons" value={letters.filter((l) => l.status === 'brouillon').length} />
        <StatCard label="En validation" value={letters.filter((l) => l.status === 'en_attente_validation').length} />
        <StatCard label="Validées" value={letters.filter((l) => l.status === 'validee').length} />
      </div>
      <div className="space-y-3">
        {letters.map((l) => (
          <div key={l.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-amen-border bg-white p-4">
            <div>
              <div className="flex items-center gap-2">
                <p className="font-medium text-amen-navy">{l.title}</p>
                <Badge variant={statusVariant[l.status]}>{letterStatusLabel[l.status]}</Badge>
              </div>
              <p className="text-xs text-amen-muted">
                {l.period} · {formatDate(l.startDate)} → {formatDate(l.endDate)} · maj {formatDate(l.updatedAt)}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button asChild size="sm" variant="outline"><Link to={`/collaborateur/lettres/${l.id}`}>Modifier</Link></Button>
              <Button asChild size="sm" variant="secondary"><Link to={`/collaborateur/lettres/${l.id}/apercu`}>Prévisualiser</Link></Button>
              <Button size="sm" variant="ghost" onClick={() => duplicate(l.id)}>Dupliquer</Button>
              <Button size="sm" variant="ghost" onClick={() => { deleteLetterArchive(l.id); toast.message('Lettre archivée') }}>Archiver</Button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
