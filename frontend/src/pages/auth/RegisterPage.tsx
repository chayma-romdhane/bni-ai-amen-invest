import { zodResolver } from '@hookform/resolvers/zod'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { z } from 'zod'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { AUTHORIZED_EMPLOYEES } from '@/data/seed'
import { useAppStore } from '@/hooks/useAppStore'
import { homeByRole } from '@/utils/labels'

const employeeSchema = z
  .object({
    matricule: z.string().min(3, 'Matricule requis'),
    firstName: z.string().min(2),
    lastName: z.string().min(2),
    email: z.string().email(),
    password: z.string().min(8, '8 caractères minimum'),
    confirm: z.string(),
  })
  .refine((d) => d.password === d.confirm, { message: 'Les mots de passe ne correspondent pas', path: ['confirm'] })

const expertSchema = z
  .object({
    firstName: z.string().min(2),
    lastName: z.string().min(2),
    email: z.string().email(),
    specialty: z.enum(['juridique', 'fiscale']),
    password: z.string().min(8),
    confirm: z.string(),
  })
  .refine((d) => d.password === d.confirm, { message: 'Les mots de passe ne correspondent pas', path: ['confirm'] })

export function RegisterPage() {
  const [mode, setMode] = useState<'choice' | 'employee' | 'expert' | 'success'>('choice')
  const [successMsg, setSuccessMsg] = useState('')
  const { registerEmployee, registerExpert, login } = useAppStore()
  const navigate = useNavigate()

  const empForm = useForm<z.infer<typeof employeeSchema>>({
    resolver: zodResolver(employeeSchema),
  })
  const expForm = useForm<z.infer<typeof expertSchema>>({
    resolver: zodResolver(expertSchema),
    defaultValues: { specialty: 'juridique' },
  })

  if (mode === 'success') {
    return (
      <div className="flex min-h-screen items-center justify-center bg-amen-bg p-6">
        <div className="max-w-lg rounded-lg border border-amen-border bg-white p-8 text-center shadow-soft">
          <BrandLogo className="mx-auto h-9" />
          <h1 className="mt-6 text-xl font-semibold">Demande transmise</h1>
          <p className="mt-3 text-sm text-amen-muted">{successMsg}</p>
          <Button className="mt-6" onClick={() => navigate('/login')}>
            Retour à la connexion
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-amen-bg px-4 py-10">
      <div className="mx-auto max-w-2xl rounded-lg border border-amen-border bg-white p-6 shadow-soft md:p-8">
        <BrandLogo className="h-8" />
        <h1 className="mt-4 text-2xl font-semibold">Créer un compte</h1>
        <p className="mt-1 text-sm text-amen-muted">BNI-AI — Bibliothèque Normative Intelligente</p>

        {mode === 'choice' && (
          <div className="mt-8 grid gap-4 sm:grid-cols-2">
            <button
              className="rounded-lg border border-amen-border p-5 text-left transition hover:border-amen-green hover:shadow-soft"
              onClick={() => setMode('employee')}
            >
              <p className="font-semibold text-amen-navy">Employé Amen Invest</p>
              <p className="mt-2 text-sm text-amen-muted">
                Vérification du matricule et attribution automatique du rôle.
              </p>
            </button>
            <button
              className="rounded-lg border border-amen-border p-5 text-left transition hover:border-amen-green hover:shadow-soft"
              onClick={() => setMode('expert')}
            >
              <p className="font-semibold text-amen-navy">Expert juridique ou fiscal</p>
              <p className="mt-2 text-sm text-amen-muted">
                Demande soumise au comité des risques avant activation.
              </p>
            </button>
          </div>
        )}

        {mode === 'employee' && (
          <form
            className="mt-6 space-y-4"
            onSubmit={empForm.handleSubmit((data) => {
              const res = registerEmployee(data)
              if (!res.ok) {
                toast.error(res.error)
                return
              }
              toast.success('Compte créé')
              login(data.email, data.password, true)
              const match = AUTHORIZED_EMPLOYEES.find(
                (e) => e.matricule.toLowerCase() === data.matricule.toLowerCase(),
              )
              navigate(homeByRole[match?.role ?? 'collaborateur'])
            })}
          >
            <p className="rounded-md bg-slate-50 p-3 text-xs text-amen-muted">
              Matricules démo : {AUTHORIZED_EMPLOYEES.map((e) => e.matricule).join(', ')}
            </p>
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Matricule</Label>
                <Input className="mt-1" {...empForm.register('matricule')} />
              </div>
              <div>
                <Label>E-mail professionnel</Label>
                <Input className="mt-1" type="email" {...empForm.register('email')} />
              </div>
              <div>
                <Label>Prénom</Label>
                <Input className="mt-1" {...empForm.register('firstName')} />
              </div>
              <div>
                <Label>Nom</Label>
                <Input className="mt-1" {...empForm.register('lastName')} />
              </div>
              <div>
                <Label>Mot de passe</Label>
                <Input className="mt-1" type="password" {...empForm.register('password')} />
              </div>
              <div>
                <Label>Confirmation</Label>
                <Input className="mt-1" type="password" {...empForm.register('confirm')} />
                {empForm.formState.errors.confirm && (
                  <p className="mt-1 text-xs text-amen-danger">{empForm.formState.errors.confirm.message}</p>
                )}
              </div>
            </div>
            <div className="flex gap-2">
              <Button type="button" variant="secondary" onClick={() => setMode('choice')}>
                Retour
              </Button>
              <Button type="submit">Créer le compte</Button>
            </div>
          </form>
        )}

        {mode === 'expert' && (
          <form
            className="mt-6 space-y-4"
            onSubmit={expForm.handleSubmit((data) => {
              const res = registerExpert(data)
              if (!res.ok) {
                toast.error(res.error)
                return
              }
              setSuccessMsg(res.message ?? '')
              setMode('success')
            })}
          >
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Prénom</Label>
                <Input className="mt-1" {...expForm.register('firstName')} />
              </div>
              <div>
                <Label>Nom</Label>
                <Input className="mt-1" {...expForm.register('lastName')} />
              </div>
              <div className="sm:col-span-2">
                <Label>E-mail</Label>
                <Input className="mt-1" type="email" {...expForm.register('email')} />
              </div>
              <div>
                <Label>Spécialité</Label>
                <Select className="mt-1" {...expForm.register('specialty')}>
                  <option value="juridique">Juridique</option>
                  <option value="fiscale">Fiscale</option>
                </Select>
              </div>
              <div>
                <Label>Mot de passe</Label>
                <Input className="mt-1" type="password" {...expForm.register('password')} />
              </div>
              <div className="sm:col-span-2">
                <Label>Confirmation</Label>
                <Input className="mt-1" type="password" {...expForm.register('confirm')} />
              </div>
            </div>
            <div className="flex gap-2">
              <Button type="button" variant="secondary" onClick={() => setMode('choice')}>
                Retour
              </Button>
              <Button type="submit">Soumettre la demande</Button>
            </div>
          </form>
        )}

        <p className="mt-6 text-center text-sm text-amen-muted">
          Déjà un compte ?{' '}
          <Link to="/login" className="text-amen-green hover:underline">
            Se connecter
          </Link>
        </p>
      </div>
    </div>
  )
}
