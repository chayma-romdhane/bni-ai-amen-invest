import { AnimatePresence, motion } from 'framer-motion'
import {
  Bell,
  BookOpen,
  Briefcase,
  ClipboardList,
  FileText,
  HelpCircle,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  Newspaper,
  Settings,
  Shield,
  Users,
  Wallet,
  X,
} from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { GlobalSearch } from '@/components/shared/GlobalSearch'
import { Button } from '@/components/ui/button'
import { useAppStore } from '@/hooks/useAppStore'
import { cn } from '@/utils/cn'
import { roleLabel } from '@/utils/labels'
import type { UserRole } from '@/types'

type NavItem = { to: string; label: string; icon: React.ComponentType<{ className?: string }> }

const navByRole: Record<UserRole, NavItem[]> = {
  collaborateur: [
    { to: '/collaborateur', label: 'Tableau de bord', icon: LayoutDashboard },
    { to: '/collaborateur/assistant', label: 'Assistant réglementaire', icon: MessageSquare },
    { to: '/collaborateur/historique', label: 'Historique questions', icon: HelpCircle },
    { to: '/collaborateur/expertise', label: 'Mes expertises', icon: ClipboardList },
    { to: '/collaborateur/actualites', label: 'Actualités réglementaires', icon: Newspaper },
    { to: '/collaborateur/lettres', label: 'Lettres patrimoniales', icon: FileText },
    { to: '/collaborateur/fiscal', label: 'Conseil fiscal', icon: Wallet },
    { to: '/collaborateur/profil', label: 'Profil', icon: Settings },
  ],
  comite_risques: [
    { to: '/comite', label: 'Tableau de bord', icon: LayoutDashboard },
    { to: '/comite/veille', label: 'Veille réglementaire', icon: Newspaper },
    { to: '/comite/nouveautes', label: 'Nouveautés à valider', icon: BookOpen },
    { to: '/comite/documents', label: 'Ajouter un document', icon: FileText },
    { to: '/comite/expertise', label: 'Demandes d’expertise', icon: ClipboardList },
    { to: '/comite/comptes-experts', label: 'Comptes experts', icon: Users },
    { to: '/comite/experts', label: 'Gestion des experts', icon: Briefcase },
    { to: '/comite/audit', label: 'Journal d’audit', icon: Shield },
    { to: '/collaborateur/lettres', label: 'Lettres patrimoniales', icon: FileText },
    { to: '/collaborateur/fiscal', label: 'Conseil fiscal', icon: Wallet },
    { to: '/comite/profil', label: 'Profil', icon: Settings },
  ],
  expert_juridique: [
    { to: '/expert', label: 'Tableau de bord', icon: LayoutDashboard },
    { to: '/expert/questions', label: 'Questions assignées', icon: ClipboardList },
    { to: '/expert/historique', label: 'Historique réponses', icon: MessageSquare },
    { to: '/expert/profil', label: 'Profil', icon: Settings },
  ],
  expert_fiscal: [
    { to: '/expert', label: 'Tableau de bord', icon: LayoutDashboard },
    { to: '/expert/questions', label: 'Questions assignées', icon: ClipboardList },
    { to: '/expert/historique', label: 'Historique réponses', icon: MessageSquare },
    { to: '/collaborateur/fiscal', label: 'Conseil fiscal', icon: Wallet },
    { to: '/expert/profil', label: 'Profil', icon: Settings },
  ],
}

export function AppLayout() {
  const { currentUser, logout, state, markNotificationRead } = useAppStore()
  const [open, setOpen] = useState(true)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [showNotifs, setShowNotifs] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()

  const items = currentUser ? navByRole[currentUser.role] : []
  const notifs = useMemo(
    () => state.notifications.filter((n) => n.userId === currentUser?.id),
    [state.notifications, currentUser],
  )
  const unread = notifs.filter((n) => !n.read).length

  if (!currentUser) return null

  const title =
    items.find((i) => location.pathname === i.to || (i.to !== items[0].to && location.pathname.startsWith(i.to)))
      ?.label ?? 'BNI-AI'

  return (
    <div className="flex min-h-screen bg-amen-bg">
      <aside
        className={cn(
          'no-print fixed inset-y-0 left-0 z-40 flex flex-col bg-amen-navy text-white transition-all duration-300 lg:static',
          open ? 'w-64' : 'w-[72px]',
          mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0',
        )}
      >
        <div className="flex h-16 items-center gap-2 border-b border-white/10 px-3">
          <BrandLogo variant="onDark" className={open ? 'h-7' : 'h-6'} />
          {open && (
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">BNI-AI</p>
              <p className="truncate text-[10px] text-white/60">Bibliothèque Normative Intelligente</p>
            </div>
          )}
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto p-3">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === items[0].to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-md px-3 py-2.5 text-sm transition-colors',
                  isActive ? 'bg-amen-green text-white' : 'text-white/75 hover:bg-white/10 hover:text-white',
                )
              }
            >
              <item.icon className="h-4 w-4 shrink-0" />
              {open && <span className="truncate">{item.label}</span>}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-white/10 p-3">
          <button
            className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm text-white/75 hover:bg-white/10"
            onClick={() => {
              logout()
              toast.message('Session terminée')
              navigate('/login')
            }}
          >
            <LogOut className="h-4 w-4" />
            {open && 'Déconnexion'}
          </button>
        </div>
      </aside>

      {mobileOpen && (
        <button
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={() => setMobileOpen(false)}
          aria-label="Fermer le menu"
        />
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="no-print sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-amen-border bg-white/95 px-4 backdrop-blur">
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={() => setMobileOpen(true)}
            aria-label="Menu"
          >
            <Menu className="h-5 w-5" />
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="hidden lg:inline-flex"
            onClick={() => setOpen((v) => !v)}
            aria-label="Réduire la sidebar"
          >
            {open ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </Button>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold text-amen-navy">{title}</p>
            <p className="truncate text-xs text-amen-muted">Amen Invest — BNI-AI</p>
          </div>
          <GlobalSearch />
          <div className="relative">
            <Button variant="ghost" size="icon" onClick={() => setShowNotifs((v) => !v)} aria-label="Notifications">
              <Bell className="h-4 w-4" />
              {unread > 0 && (
                <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-amen-green" />
              )}
            </Button>
            <AnimatePresence>
              {showNotifs && (
                <motion.div
                  initial={{ opacity: 0, y: -6 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -6 }}
                  className="absolute right-0 mt-2 w-80 rounded-lg border border-amen-border bg-white p-2 shadow-card"
                >
                  <p className="px-2 py-1 text-xs font-semibold uppercase text-amen-muted">Notifications</p>
                  <div className="max-h-72 overflow-y-auto">
                    {notifs.length === 0 && (
                      <p className="px-2 py-4 text-sm text-amen-muted">Aucune notification</p>
                    )}
                    {notifs.slice(0, 8).map((n) => (
                      <button
                        key={n.id}
                        className={cn(
                          'block w-full rounded-md px-2 py-2 text-left hover:bg-slate-50',
                          !n.read && 'bg-amen-green/5',
                        )}
                        onClick={() => {
                          markNotificationRead(n.id)
                          setShowNotifs(false)
                          if (n.link) navigate(n.link)
                        }}
                      >
                        <p className="text-sm font-medium text-amen-navy">{n.title}</p>
                        <p className="text-xs text-amen-muted">{n.message}</p>
                      </button>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
          <Link
            to={
              currentUser.role === 'collaborateur'
                ? '/collaborateur/profil'
                : currentUser.role === 'comite_risques'
                  ? '/comite/profil'
                  : '/expert/profil'
            }
            className="flex items-center gap-2 rounded-md border border-amen-border px-2 py-1.5 hover:bg-slate-50"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-amen-navy text-xs font-semibold text-white">
              {currentUser.avatarInitials}
            </div>
            <div className="hidden sm:block">
              <p className="text-sm font-medium leading-tight">
                {currentUser.firstName} {currentUser.lastName}
              </p>
              <p className="text-[11px] text-amen-muted">{roleLabel[currentUser.role]}</p>
            </div>
          </Link>
        </header>
        <main className="page-enter flex-1 p-4 md:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
