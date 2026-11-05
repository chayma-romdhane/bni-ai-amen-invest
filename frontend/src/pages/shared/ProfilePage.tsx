import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { roleLabel } from '@/utils/labels'

export function ProfilePage() {
  const { currentUser, resetDemo, logout } = useAppStore()
  if (!currentUser) return null

  return (
    <div>
      <PageHeader title="Profil et paramètres" description="Informations du compte de démonstration." />
      <Card className="max-w-xl">
        <CardContent className="space-y-3 p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-amen-navy text-white">
              {currentUser.avatarInitials}
            </div>
            <div>
              <p className="font-semibold text-amen-navy">
                {currentUser.firstName} {currentUser.lastName}
              </p>
              <p className="text-sm text-amen-muted">{roleLabel[currentUser.role]}</p>
            </div>
          </div>
          <div className="grid gap-2 text-sm">
            <p><span className="text-amen-muted">E-mail :</span> {currentUser.email}</p>
            {currentUser.matricule && <p><span className="text-amen-muted">Matricule :</span> {currentUser.matricule}</p>}
            {currentUser.specialty && <p><span className="text-amen-muted">Spécialité :</span> {currentUser.specialty}</p>}
            {currentUser.department && <p><span className="text-amen-muted">Département :</span> {currentUser.department}</p>}
            <p><span className="text-amen-muted">Statut :</span> {currentUser.status}</p>
          </div>
          <div className="flex flex-wrap gap-2 pt-2">
            <Button
              variant="secondary"
              onClick={() => {
                resetDemo()
                toast.success('Données de démonstration réinitialisées')
              }}
            >
              Réinitialiser les données démo
            </Button>
            <Button variant="outline" onClick={logout}>
              Se déconnecter
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
