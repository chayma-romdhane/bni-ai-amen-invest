import {
  Bell,
  ClipboardList,
  FilePlus,
  FileText,
  Gem,
  History,
  Home,
  Inbox,
  Landmark,
  LogOut,
  Menu,
  MessageSquare,
  Newspaper,
  PanelLeftClose,
  PanelLeftOpen,
  PiggyBank,
  Radar,
  ScrollText,
  ShieldCheck,
  UserPlus,
  UserRound,
  Users,
  Wallet,
  X,
} from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { BrandLogo } from '@/components/shared/BrandLogo'
import { GlobalSearch } from '@/components/shared/GlobalSearch'
import { useAppStore } from '@/hooks/useAppStore'
import { cn } from '@/utils/cn'
import { roleLabel } from '@/utils/labels'
import type { AppState, User, UserRole } from '@/types'

type Icon = React.ComponentType<{ className?: string }>
type NavItem = { to: string; label: string; icon: Icon; count?: (s: AppState, u: User) => number }
type NavGroup = { label?: string; module?: boolean; items: NavItem[] }

const PENDING = ['en_attente_comite', 'assignee', 'en_cours', 'complements_demandes']

// Conseil patrimonial et fiscal : module identifié visuellement (groupe séparé, bandeau sur ses pages)
const CONSEIL_COLLAB: NavGroup = {
  label: 'Conseil patrimonial et fiscal',
  module: true,
  items: [
    { to: '/collaborateur/fiscal', label: 'Rapports personnalisés', icon: Wallet },
    { to: '/collaborateur/fiscal/declaration', label: 'Déclaration annuelle', icon: FileText },
    { to: '/collaborateur/fiscal/fortune', label: 'Impôt sur la fortune', icon: Gem },
    { to: '/collaborateur/fiscal/cea', label: 'Simulateur CEA', icon: PiggyBank },
    { to: '/collaborateur/lettres', label: 'Lettres patrimoniales', icon: ScrollText },
  ],
}

const navByRole: Record<UserRole, NavGroup[]> = {
  collaborateur: [
    { items: [{ to: '/collaborateur', label: 'Tableau de bord', icon: Home }] },
    {
      label: 'Recherche réglementaire',
      items: [
        { to: '/collaborateur/assistant', label: 'Assistant réglementaire', icon: MessageSquare },
        { to: '/collaborateur/historique', label: 'Historique de mes questions', icon: History },
        { to: '/collaborateur/actualites', label: 'Actualités réglementaires', icon: Newspaper },
      ],
    },
    {
      label: 'Suivi',
      items: [
        {
          to: '/collaborateur/expertise',
          label: 'Mes demandes d’expertise',
          icon: UserRound,
          count: (s, u) => s.expertiseRequests.filter((e) => e.collaboratorId === u.id && PENDING.includes(e.status)).length,
        },
      ],
    },
    CONSEIL_COLLAB,
  ],
  comite_risques: [
    { items: [{ to: '/comite', label: 'Tableau de bord', icon: Home }] },
    {
      label: 'Documentation',
      items: [
        { to: '/comite/veille', label: 'Veille réglementaire', icon: Radar },
        {
          to: '/comite/nouveautes',
          label: 'Nouveautés à valider',
          icon: Inbox,
          count: (s) => s.novelties.filter((n) => n.status === 'en_attente_validation').length,
        },
        { to: '/comite/documents', label: 'Ajouter un document', icon: FilePlus },
      ],
    },
    {
      label: 'Expertise',
      items: [
        {
          to: '/comite/expertise',
          label: 'Demandes d’expertise',
          icon: ClipboardList,
          count: (s) => s.expertiseRequests.filter((e) => e.status === 'en_attente_comite').length,
        },
        {
          to: '/comite/comptes-experts',
          label: 'Comptes experts',
          icon: UserPlus,
          count: (s) => s.users.filter((x) => x.status === 'en_attente').length,
        },
        { to: '/comite/experts', label: 'Gestion des experts', icon: Users },
      ],
    },
    { label: 'Traçabilité', items: [{ to: '/comite/audit', label: 'Journal d’audit', icon: ShieldCheck }] },
    {
      label: 'Conseil patrimonial et fiscal',
      module: true,
      items: [
        { to: '/collaborateur/lettres', label: 'Lettres patrimoniales', icon: ScrollText },
        { to: '/collaborateur/fiscal', label: 'Rapports personnalisés', icon: Wallet },
      ],
    },
  ],
  expert_juridique: [
    { items: [{ to: '/expert', label: 'Tableau de bord', icon: Home }] },
    {
      label: 'Expertise',
      items: [
        {
          to: '/expert/questions',
          label: 'Questions assignées',
          icon: Inbox,
          count: (s, u) => s.expertiseRequests.filter((e) => e.expertId === u.id && ['assignee', 'en_cours'].includes(e.status)).length,
        },
        { to: '/expert/historique', label: 'Historique de mes réponses', icon: History },
      ],
    },
  ],
  expert_fiscal: [
    { items: [{ to: '/expert', label: 'Tableau de bord', icon: Home }] },
    {
      label: 'Expertise',
      items: [
        {
          to: '/expert/questions',
          label: 'Questions assignées',
          icon: Inbox,
          count: (s, u) => s.expertiseRequests.filter((e) => e.expertId === u.id && ['assignee', 'en_cours'].includes(e.status)).length,
        },
        { to: '/expert/historique', label: 'Historique de mes réponses', icon: History },
      ],
    },
    {
      label: 'Conseil patrimonial et fiscal',
      module: true,
      items: [{ to: '/collaborateur/fiscal', label: 'Conseil fiscal', icon: Landmark }],
    },
  ],
}

const profileRoute = (role: UserRole) =>
  role === 'collaborateur' ? '/collaborateur/profil' : role === 'comite_risques' ? '/comite/profil' : '/expert/profil'

/** Ferme un menu au clic extérieur et à la touche Échap. */
function useDismiss(open: boolean, close: () => void, ref: React.RefObject<HTMLElement>) {
  useEffect(() => {
    if (!open) return
    const onDown = (e: MouseEvent) => ref.current && !ref.current.contains(e.target as Node) && close()
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && close()
    document.addEventListener('mousedown', onDown)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onDown)
      document.removeEventListener('keydown', onKey)
    }
  }, [open, close, ref])
}

export function AppLayout() {
  const { currentUser, logout, state, markNotificationRead } = useAppStore()
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const [userOpen, setUserOpen] = useState(false)
  const notifRef = useRef<HTMLDivElement>(null)
  const userRef = useRef<HTMLDivElement>(null)
  const navigate = useNavigate()
  const location = useLocation()

  useDismiss(notifOpen, () => setNotifOpen(false), notifRef)
  useDismiss(userOpen, () => setUserOpen(false), userRef)
  useEffect(() => {
    if (!mobileOpen) return
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setMobileOpen(false)
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [mobileOpen])
  // Changement de page : menus refermés
  useEffect(() => {
    setMobileOpen(false)
    setUserOpen(false)
    setNotifOpen(false)
  }, [location.pathname])

  const notifs = useMemo(
    () => state.notifications.filter((n) => n.userId === currentUser?.id),
    [state.notifications, currentUser],
  )
  if (!currentUser) return null
  const unread = notifs.filter((n) => !n.read).length
  const groups = navByRole[currentUser.role]
  const home = groups[0].items[0].to
  const inModule = /^\/collaborateur\/(fiscal|lettres)/.test(location.pathname)

  const doLogout = () => {
    logout()
    toast.message('Session terminée')
    navigate('/login')
  }

  const sidebar = (
    <>
      <div className={cn('border-b border-white/10', collapsed ? 'px-3 py-5' : 'px-6 pb-5 pt-6')}>
        <BrandLogo variant="onDark" className={collapsed ? 'h-6' : 'h-8'} />
        {!collapsed && (
          <>
            <p className="mt-3.5 text-xs text-white/75">
              <b className="font-semibold tracking-wide text-white">BNI-AI</b> · Bibliothèque normative intelligente
            </p>
            <span className="mt-2.5 inline-block rounded bg-white/10 px-2 py-0.5 text-[11px] text-white/85">
              Espace {roleLabel[currentUser.role].toLowerCase()}
            </span>
          </>
        )}
      </div>
      <nav className="flex-1 overflow-y-auto px-3 pb-4 pt-3" aria-label="Navigation principale">
        {groups.map((g, gi) => (
          <div key={gi} className={cn(g.label && 'mt-5', g.module && 'border-t border-white/10 pt-4')}>
            {g.label && !collapsed && (
              <p className={cn('px-3 pb-1.5 text-[11px] font-medium uppercase tracking-[0.08em]', g.module ? 'text-[#9FB4E0]' : 'text-white/55')}>
                {g.label}
              </p>
            )}
            {g.items.map((item) => {
              const n = item.count?.(state, currentUser) ?? 0
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === home || item.to === '/collaborateur/fiscal'}
                  title={collapsed ? item.label : undefined}
                  className={({ isActive }) =>
                    cn(
                      'relative flex items-center gap-3 rounded-md px-3 py-2 text-[13.5px] leading-snug transition-colors duration-150',
                      isActive
                        ? 'bg-white/[0.09] font-medium text-white before:absolute before:-left-3 before:bottom-2 before:top-2 before:w-[3px] before:rounded-r before:bg-amen-green-light'
                        : 'text-white/80 hover:bg-white/[0.06] hover:text-white',
                    )
                  }
                >
                  <item.icon className="h-[17px] w-[17px] shrink-0 opacity-90" />
                  {!collapsed && <span className="flex-1">{item.label}</span>}
                  {!collapsed && n > 0 && (
                    <span className="rounded-full bg-white/[0.14] px-1.5 text-[11px] font-semibold text-white">{n}</span>
                  )}
                </NavLink>
              )
            })}
          </div>
        ))}
      </nav>
      {!collapsed && (
        <div className="flex gap-2.5 border-t border-white/10 px-6 pb-5 pt-3.5 text-xs text-white/75">
          <i className="mt-1.5 h-[7px] w-[7px] shrink-0 rounded-full bg-amen-green-light shadow-[0_0_0_3px_rgba(34,149,56,0.28)]" aria-hidden="true" />
          <div>
            <strong className="block font-medium text-white">Corpus de démonstration à jour</strong>
            Dernière intégration le 15 oct. 2026
          </div>
        </div>
      )}
    </>
  )

  return (
    <div className="flex min-h-screen bg-amen-bg">
      {/* Barre latérale : fixe sur ordinateur, tiroir sur mobile */}
      <aside
        className={cn(
          'no-print fixed inset-y-0 left-0 z-40 flex flex-col bg-amen-navy text-white transition-transform duration-200 lg:sticky lg:top-0 lg:h-screen lg:translate-x-0',
          collapsed ? 'lg:w-[76px]' : 'lg:w-[252px]',
          'w-[280px]',
          mobileOpen ? 'translate-x-0 shadow-2xl' : '-translate-x-full',
        )}
      >
        {sidebar}
      </aside>
      {mobileOpen && (
        <button className="fixed inset-0 z-30 bg-amen-deep/40 lg:hidden" onClick={() => setMobileOpen(false)} aria-label="Fermer le menu" />
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="no-print sticky top-0 z-20 flex h-[4.25rem] items-center gap-3 border-b border-amen-border bg-white px-4 lg:px-8">
          <button
            className="grid h-9 w-9 place-items-center rounded-lg text-amen-text-2 hover:bg-amen-bg lg:hidden"
            onClick={() => setMobileOpen(true)}
            aria-label="Ouvrir le menu"
            aria-expanded={mobileOpen}
          >
            <Menu className="h-5 w-5" />
          </button>
          <button
            className="hidden h-9 w-9 place-items-center rounded-lg text-amen-text-2 hover:bg-amen-bg lg:grid"
            onClick={() => setCollapsed((v) => !v)}
            aria-label={collapsed ? 'Déplier le menu' : 'Replier le menu'}
            title={collapsed ? 'Déplier le menu' : 'Replier le menu'}
          >
            {collapsed ? <PanelLeftOpen className="h-[18px] w-[18px]" /> : <PanelLeftClose className="h-[18px] w-[18px]" />}
          </button>
          <Link to={home} className="lg:hidden" aria-label="Accueil">
            <BrandLogo className="h-7" />
          </Link>
          <GlobalSearch />
          <span className="hidden whitespace-nowrap rounded-full bg-amen-warn-50 px-2.5 py-1 text-[11.5px] text-[#7A4F0E] xl:inline">
            Prototype · données fictives
          </span>
          <div className="flex-1" />

          <div className="relative" ref={notifRef}>
            <button
              className="relative grid h-9 w-9 place-items-center rounded-lg text-amen-text-2 hover:bg-amen-bg"
              onClick={() => setNotifOpen((v) => !v)}
              aria-expanded={notifOpen}
              aria-label={unread ? `Notifications, ${unread} non lue${unread > 1 ? 's' : ''}` : 'Notifications, aucune non lue'}
            >
              <Bell className="h-[18px] w-[18px]" />
              {unread > 0 && (
                <span className="absolute -right-0.5 top-0.5 grid h-4 min-w-4 place-items-center rounded-full border-2 border-white bg-amen-green px-1 text-[10px] font-semibold text-white">
                  {unread}
                </span>
              )}
            </button>
            {notifOpen && (
              <div className="absolute right-0 top-[calc(100%+8px)] z-40 w-80 origin-top-right animate-pop rounded-xl border border-amen-border bg-white p-1.5 shadow-card">
                <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium uppercase tracking-[0.07em] text-amen-muted">Notifications</p>
                <div className="max-h-80 overflow-y-auto">
                  {notifs.length === 0 && <p className="px-2.5 py-4 text-sm text-amen-muted">Aucune notification</p>}
                  {notifs.slice(0, 8).map((n) => (
                    <button
                      key={n.id}
                      className="block w-full rounded-md px-2.5 py-2 text-left hover:bg-amen-bg"
                      onClick={() => {
                        markNotificationRead(n.id)
                        setNotifOpen(false)
                        if (n.link) navigate(n.link)
                      }}
                    >
                      <span className="flex items-center gap-2 text-[13.5px] font-medium text-amen-text">
                        {!n.read && <i className="h-1.5 w-1.5 rounded-full bg-amen-green-light" aria-hidden="true" />}
                        {n.title}
                        {!n.read && <span className="sr-only">(non lue)</span>}
                      </span>
                      <span className="text-[12.5px] text-amen-muted">{n.message}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="relative" ref={userRef}>
            <button
              className="flex items-center gap-2.5 border-l border-amen-border py-1 pl-3 pr-1 text-left lg:pl-4"
              onClick={() => setUserOpen((v) => !v)}
              aria-expanded={userOpen}
              aria-haspopup="menu"
            >
              <span className="grid h-[34px] w-[34px] place-items-center rounded-full bg-amen-blue-50 text-[12.5px] font-semibold text-amen-navy">
                {currentUser.avatarInitials}
              </span>
              <span className="hidden sm:block">
                <span className="block text-sm font-medium leading-tight text-amen-text">
                  {currentUser.firstName} {currentUser.lastName}
                </span>
                <span className="text-xs text-amen-muted">
                  {roleLabel[currentUser.role]}
                  {currentUser.department && currentUser.department !== roleLabel[currentUser.role] ? ` · ${currentUser.department}` : ''}
                </span>
              </span>
            </button>
            {userOpen && (
              <div className="absolute right-0 top-[calc(100%+8px)] z-40 min-w-[240px] origin-top-right animate-pop rounded-xl border border-amen-border bg-white p-1.5 shadow-card" role="menu">
                <Link
                  to={profileRoute(currentUser.role)}
                  role="menuitem"
                  className="flex items-center gap-2.5 rounded-md px-2.5 py-2 text-[13.5px] hover:bg-amen-bg"
                  onClick={() => setUserOpen(false)}
                >
                  <UserRound className="h-4 w-4 text-amen-muted" />
                  {currentUser.role.startsWith('expert') ? 'Profil et spécialité' : 'Profil et paramètres'}
                </Link>
                <hr className="my-1.5 border-amen-border-soft" />
                <button role="menuitem" className="flex w-full items-center gap-2.5 rounded-md px-2.5 py-2 text-left text-[13.5px] hover:bg-amen-bg" onClick={doLogout}>
                  <LogOut className="h-4 w-4 text-amen-muted" />
                  Se déconnecter
                </button>
              </div>
            )}
          </div>
        </header>

        {inModule && (
          <div className="no-print flex items-center gap-2.5 border-b border-[#D5DDEE] bg-amen-blue-50 px-4 py-2 text-[12.5px] text-amen-blue lg:px-8">
            <Landmark className="h-[15px] w-[15px]" aria-hidden="true" />
            <span>
              <b className="font-semibold">Conseil patrimonial et fiscal</b> · module BNI-AI — dossiers et clients fictifs
            </span>
          </div>
        )}

        <main className="mx-auto w-full max-w-[1240px] flex-1 px-4 pb-16 pt-8 lg:px-8">
          <Outlet />
        </main>
      </div>
      {mobileOpen && (
        <button className="fixed right-3 top-3 z-50 grid h-9 w-9 place-items-center rounded-lg bg-white text-amen-text shadow-card lg:hidden" onClick={() => setMobileOpen(false)} aria-label="Fermer le menu">
          <X className="h-5 w-5" />
        </button>
      )}
    </div>
  )
}
