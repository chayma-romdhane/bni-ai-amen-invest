import { zodResolver } from '@hookform/resolvers/zod'
import { Eye, EyeOff } from 'lucide-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { DEMO_PASSWORD, demoAccounts, useAppStore } from '@/hooks/useAppStore'
import { homeByRole } from '@/utils/labels'

const schema = z.object({
  email: z.string().email('E-mail invalide'),
  password: z.string().min(6, 'Mot de passe requis'),
  remember: z.boolean().optional(),
})

type FormData = z.infer<typeof schema>

export function LoginPage() {
  const { login, loginAs, state } = useAppStore()
  const navigate = useNavigate()
  const [show, setShow] = useState(false)
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { email: '', password: '', remember: true },
  })

  const onSubmit = handleSubmit(async (data) => {
    const res = login(data.email, data.password, !!data.remember)
    if (!res.ok) {
      toast.error(res.error)
      return
    }
    const user = state.users.find((u) => u.email.toLowerCase() === data.email.toLowerCase())
    toast.success('Connexion réussie')
    if (user) navigate(homeByRole[user.role])
  })

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="relative hidden bg-amen-navy lg:flex lg:flex-col lg:justify-between lg:p-12">
        <div className="relative">
          <BrandLogo variant="onDark" className="h-10" />
          <p className="mt-10 text-3xl font-semibold leading-tight text-white">
            BNI-AI
            <span className="mt-2 block text-lg font-normal text-white/70">
              Bibliothèque Normative Intelligente — Amen Invest
            </span>
          </p>
        </div>
        <p className="relative max-w-md text-sm leading-relaxed text-white/70">
          Accédez à la veille réglementaire, à l’assistant documentaire et aux modules de conseil
          patrimonial dans un environnement métier conçu pour les équipes Amen Invest.
        </p>
      </div>

      <div className="flex items-center justify-center p-6">
        <div className="w-full max-w-md animate-fade-in">
          <div className="mb-8 lg:hidden">
            <BrandLogo className="h-9" />
            <h1 className="mt-4 text-2xl font-semibold">BNI-AI</h1>
            <p className="text-sm text-amen-muted">Bibliothèque Normative Intelligente</p>
          </div>
          <h2 className="text-2xl font-semibold text-amen-navy">Connexion</h2>
          <p className="mt-1 text-sm text-amen-muted">
            Connectez-vous avec votre compte Amen Invest ou un compte de démonstration.
          </p>

          <div className="mt-5 rounded-lg border border-dashed border-amen-green/30 bg-amen-green/5 p-3">
            <Label className="text-xs text-amen-muted">Sélecteur de démonstration</Label>
            <Select
              className="mt-1"
              defaultValue=""
              onChange={(e) => {
                const user = state.users.find((u) => u.id === e.target.value)
                if (!user) return
                setValue('email', user.email)
                setValue('password', DEMO_PASSWORD)
                loginAs(user.id)
                toast.success(`Connecté en tant que ${user.firstName}`)
                navigate(homeByRole[user.role])
              }}
            >
              <option value="">Choisir un compte démo…</option>
              {demoAccounts().map((a) => {
                const u = state.users.find((x) => x.email === a.email)
                return (
                  <option key={a.email} value={u?.id}>
                    {a.label}
                  </option>
                )
              })}
            </Select>
            <p className="mt-1 text-[11px] text-amen-muted">Mot de passe démo : {DEMO_PASSWORD}</p>
          </div>

          <form onSubmit={onSubmit} className="mt-6 space-y-4">
            <div>
              <Label htmlFor="email">Adresse e-mail</Label>
              <Input id="email" type="email" className="mt-1" {...register('email')} />
              {errors.email && <p className="mt-1 text-xs text-amen-danger">{errors.email.message}</p>}
            </div>
            <div>
              <Label htmlFor="password">Mot de passe</Label>
              <div className="relative mt-1">
                <Input id="password" type={show ? 'text' : 'password'} {...register('password')} />
                <button
                  type="button"
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-amen-muted"
                  onClick={() => setShow((v) => !v)}
                >
                  {show ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              {errors.password && (
                <p className="mt-1 text-xs text-amen-danger">{errors.password.message}</p>
              )}
            </div>
            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 text-sm text-amen-muted">
                <input type="checkbox" className="rounded border-amen-border" {...register('remember')} />
                Se souvenir de moi
              </label>
              <button
                type="button"
                className="text-sm text-amen-green hover:underline"
                onClick={() =>
                  toast.message('Fonctionnalité de démonstration', {
                    description: 'La réinitialisation réelle n’est pas activée dans ce prototype.',
                  })
                }
              >
                Mot de passe oublié
              </button>
            </div>
            <Button type="submit" className="w-full" disabled={isSubmitting}>
              Se connecter
            </Button>
          </form>
          <p className="mt-6 text-center text-sm text-amen-muted">
            Pas encore de compte ?{' '}
            <Link to="/register" className="font-medium text-amen-green hover:underline">
              Créer un compte
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
