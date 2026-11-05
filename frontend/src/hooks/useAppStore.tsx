import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { AUTHORIZED_EMPLOYEES, DEMO_PASSWORD } from '@/data/seed'
import { simulateAiAnswer } from '@/services/aiSimulator'
import { loadState, resetState, saveState } from '@/services/storage'
import type {
  AppState,
  AuditEntry,
  ClientFile,
  Conversation,
  ExpertiseRequest,
  FiscalParams,
  NotificationItem,
  PatrimonialLetter,
  RegulatoryNovelty,
  User,
  UserRole,
} from '@/types'
import { uid } from '@/utils/format'

interface AppStore {
  state: AppState
  currentUser: User | null
  login: (email: string, password: string, remember: boolean) => { ok: boolean; error?: string }
  loginAs: (userId: string) => void
  logout: () => void
  registerEmployee: (data: {
    matricule: string
    firstName: string
    lastName: string
    email: string
    password: string
  }) => { ok: boolean; error?: string }
  registerExpert: (data: {
    firstName: string
    lastName: string
    email: string
    specialty: 'juridique' | 'fiscale'
    password: string
  }) => { ok: boolean; message?: string; error?: string }
  askAssistant: (conversationId: string | null, question: string) => Promise<string>
  createExpertiseRequest: (payload: {
    question: string
    aiAnswer?: ExpertiseRequest['aiAnswer']
    motif: string
    domain: 'juridique' | 'fiscal'
    expertId: string
    comment?: string
  }) => string
  decideExpertise: (
    id: string,
    action: 'approve' | 'refuse' | 'reassign',
    opts?: { expertId?: string; reason?: string },
  ) => void
  expertUpdateRequest: (
    id: string,
    patch: Partial<ExpertiseRequest>,
    action: 'draft' | 'send' | 'complement' | 'classify',
  ) => void
  respondToComplement: (id: string, followUp: string) => void
  decideNovelty: (
    id: string,
    action: 'validate' | 'refuse' | 'request_changes',
    reason?: string,
  ) => void
  addNovelty: (novelty: Omit<RegulatoryNovelty, 'id' | 'isDemo' | 'status' | 'detectionDate'> & {
    status?: RegulatoryNovelty['status']
  }) => string
  decideExpertAccount: (userId: string, accept: boolean, reason?: string) => void
  saveLetter: (letter: PatrimonialLetter) => void
  deleteLetterArchive: (id: string) => void
  saveClientFile: (file: ClientFile) => void
  updateFiscalParams: (params: Partial<FiscalParams>) => void
  markNotificationRead: (id: string) => void
  resetDemo: () => void
  addAudit: (entry: Omit<AuditEntry, 'id' | 'timestamp' | 'userId' | 'userName'>) => void
}

const StoreContext = createContext<AppStore | null>(null)

function notify(
  state: AppState,
  userId: string,
  title: string,
  message: string,
  link?: string,
): NotificationItem[] {
  return [
    {
      id: uid('n'),
      userId,
      title,
      message,
      read: false,
      createdAt: new Date().toISOString(),
      link,
    },
    ...state.notifications,
  ]
}

export function AppStoreProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AppState>(() => loadState())

  useEffect(() => {
    saveState(state)
  }, [state])

  const currentUser = useMemo(
    () => state.users.find((u) => u.id === state.sessionUserId && u.status === 'actif') ?? null,
    [state.users, state.sessionUserId],
  )

  const addAuditInternal = useCallback(
    (
      draft: AppState,
      entry: Omit<AuditEntry, 'id' | 'timestamp' | 'userId' | 'userName'>,
      actor?: User | null,
    ) => {
      const user = actor ?? draft.users.find((u) => u.id === draft.sessionUserId)
      draft.auditLog = [
        {
          id: uid('aud'),
          timestamp: new Date().toISOString(),
          userId: user?.id ?? 'system',
          userName: user ? `${user.firstName} ${user.lastName}` : 'Système',
          ...entry,
        },
        ...draft.auditLog,
      ]
    },
    [],
  )

  const login = useCallback((email: string, password: string, remember: boolean) => {
    const user = state.users.find((u) => u.email.toLowerCase() === email.toLowerCase())
    if (!user) return { ok: false, error: 'Identifiants incorrects.' }
    if (user.password !== password) return { ok: false, error: 'Identifiants incorrects.' }
    if (user.status === 'en_attente')
      return { ok: false, error: 'Votre compte est en attente de validation du comité des risques.' }
    if (user.status === 'refuse' || user.status === 'inactif')
      return { ok: false, error: 'Ce compte n’est pas actif.' }
    setState((s) => ({ ...s, sessionUserId: user.id, rememberMe: remember }))
    return { ok: true }
  }, [state.users])

  const loginAs = useCallback((userId: string) => {
    setState((s) => ({ ...s, sessionUserId: userId, rememberMe: true }))
  }, [])

  const logout = useCallback(() => {
    setState((s) => ({ ...s, sessionUserId: null }))
  }, [])

  const registerEmployee = useCallback(
    (data: {
      matricule: string
      firstName: string
      lastName: string
      email: string
      password: string
    }) => {
      const match = AUTHORIZED_EMPLOYEES.find(
        (e) => e.matricule.toLowerCase() === data.matricule.toLowerCase(),
      )
      if (!match) return { ok: false, error: 'Matricule non reconnu dans la liste des employés autorisés (démo).' }
      if (state.users.some((u) => u.email.toLowerCase() === data.email.toLowerCase()))
        return { ok: false, error: 'Un compte existe déjà avec cet e-mail.' }
      const user: User = {
        id: uid('u'),
        email: data.email,
        password: data.password,
        firstName: data.firstName,
        lastName: data.lastName,
        role: match.role,
        status: 'actif',
        matricule: data.matricule,
        avatarInitials: `${data.firstName[0]}${data.lastName[0]}`.toUpperCase(),
        department: match.role === 'comite_risques' ? 'Comité des risques' : 'Amen Invest',
        createdAt: new Date().toISOString(),
      }
      setState((s) => {
        const next = { ...s, users: [...s.users, user] }
        addAuditInternal(next, {
          action: 'Création compte employé',
          objectType: 'user',
          objectId: user.id,
          newStatus: 'actif',
        }, user)
        return next
      })
      return { ok: true }
    },
    [state.users, addAuditInternal],
  )

  const registerExpert = useCallback(
    (data: {
      firstName: string
      lastName: string
      email: string
      specialty: 'juridique' | 'fiscale'
      password: string
    }) => {
      if (state.users.some((u) => u.email.toLowerCase() === data.email.toLowerCase()))
        return { ok: false, error: 'Un compte existe déjà avec cet e-mail.' }
      const user: User = {
        id: uid('u'),
        email: data.email,
        password: data.password,
        firstName: data.firstName,
        lastName: data.lastName,
        role: data.specialty === 'juridique' ? 'expert_juridique' : 'expert_fiscal',
        status: 'en_attente',
        specialty: data.specialty,
        avatarInitials: `${data.firstName[0]}${data.lastName[0]}`.toUpperCase(),
        createdAt: new Date().toISOString(),
      }
      setState((s) => {
        const next = { ...s, users: [...s.users, user] }
        addAuditInternal(next, {
          action: 'Demande de création compte expert',
          objectType: 'user',
          objectId: user.id,
          newStatus: 'en_attente',
        }, user)
        return next
      })
      return {
        ok: true,
        message:
          'Votre demande de création de compte a été transmise au comité des risques. Vous serez informé de la décision par e-mail.',
      }
    },
    [state.users, addAuditInternal],
  )

  const askAssistant = useCallback(async (conversationId: string | null, question: string) => {
    await new Promise((r) => setTimeout(r, 900))
    let newId = conversationId ?? uid('conv')
    setState((s) => {
      const existingConv = s.conversations.find((c) => c.id === conversationId)
      const last = existingConv?.messages[existingConv.messages.length - 1]
      const prev = existingConv?.messages[existingConv.messages.length - 2]
      if (last?.role === 'assistant' && prev?.role === 'user' && prev.content === question) {
        newId = existingConv!.id
        return s
      }
      const answer = simulateAiAnswer(question, s.novelties)
      const now = new Date().toISOString()
      const userMsg = {
        id: uid('m'),
        role: 'user' as const,
        content: question,
        createdAt: now,
      }
      const assistantMsg = {
        id: uid('m'),
        role: 'assistant' as const,
        content: answer.synthetic,
        answer,
        createdAt: new Date().toISOString(),
      }
      let conversations = [...s.conversations]
      const existing = existingConv
      if (existing) {
        conversations = conversations.map((c) =>
          c.id === existing.id
            ? {
                ...c,
                messages: [...c.messages, userMsg, assistantMsg],
                updatedAt: now,
                title: c.title || question.slice(0, 60),
              }
            : c,
        )
        newId = existing.id
      } else {
        const conv: Conversation = {
          id: newId,
          userId: s.sessionUserId!,
          title: question.slice(0, 70),
          messages: [userMsg, assistantMsg],
          createdAt: now,
          updatedAt: now,
        }
        conversations = [conv, ...conversations]
      }
      return { ...s, conversations }
    })
    return newId
  }, [])

  const createExpertiseRequest = useCallback(
    (payload: {
      question: string
      aiAnswer?: ExpertiseRequest['aiAnswer']
      motif: string
      domain: 'juridique' | 'fiscal'
      expertId: string
      comment?: string
    }) => {
      const id = uid('exp')
      setState((s) => {
        const req: ExpertiseRequest = {
          id,
          collaboratorId: s.sessionUserId!,
          question: payload.question,
          aiAnswer: payload.aiAnswer,
          motif: payload.motif,
          domain: payload.domain,
          requestedExpertId: payload.expertId,
          comment: payload.comment,
          status: 'en_attente_comite',
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        }
        const next = { ...s, expertiseRequests: [req, ...s.expertiseRequests] }
        addAuditInternal(next, {
          action: 'Création demande d’expertise',
          objectType: 'expertise',
          objectId: id,
          newStatus: 'en_attente_comite',
        })
        const comite = s.users.filter((u) => u.role === 'comite_risques' && u.status === 'actif')
        let notifications = next.notifications
        comite.forEach((c) => {
          notifications = notify(
            { ...next, notifications },
            c.id,
            'Nouvelle demande d’expertise',
            `Demande ${id} en attente de validation.`,
            '/comite/expertise',
          )
        })
        next.notifications = notifications
        return next
      })
      return id
    },
    [addAuditInternal],
  )

  const decideExpertise = useCallback(
    (id: string, action: 'approve' | 'refuse' | 'reassign', opts?: { expertId?: string; reason?: string }) => {
      setState((s) => {
        const next = { ...s }
        const req = next.expertiseRequests.find((r) => r.id === id)
        if (!req) return s
        const old = req.status
        if (action === 'approve') {
          req.status = 'assignee'
          req.expertId = opts?.expertId ?? req.requestedExpertId
          req.updatedAt = new Date().toISOString()
          next.notifications = notify(
            next,
            req.collaboratorId,
            'Demande d’expertise approuvée',
            `Votre demande ${id} a été transmise à l’expert.`,
            '/collaborateur/expertise',
          )
          if (req.expertId) {
            next.notifications = notify(
              next,
              req.expertId,
              'Nouvelle question assignée',
              `La demande ${id} vous a été assignée.`,
              `/expert/questions/${id}`,
            )
          }
          addAuditInternal(next, {
            action: 'Approbation demande d’expertise',
            objectType: 'expertise',
            objectId: id,
            oldStatus: old,
            newStatus: 'assignee',
          })
        } else if (action === 'refuse') {
          req.status = 'refusee'
          req.refusalReason = opts?.reason
          req.updatedAt = new Date().toISOString()
          next.notifications = notify(
            next,
            req.collaboratorId,
            'Demande d’expertise refusée',
            opts?.reason ?? 'Demande refusée par le comité.',
            '/collaborateur/expertise',
          )
          addAuditInternal(next, {
            action: 'Refus demande d’expertise',
            objectType: 'expertise',
            objectId: id,
            oldStatus: old,
            newStatus: 'refusee',
            comment: opts?.reason,
          })
        } else if (action === 'reassign') {
          req.expertId = opts?.expertId
          req.requestedExpertId = opts?.expertId
          req.status = 'assignee'
          req.updatedAt = new Date().toISOString()
          if (opts?.expertId) {
            next.notifications = notify(
              next,
              opts.expertId,
              'Question réassignée',
              `La demande ${id} vous a été réassignée.`,
              `/expert/questions/${id}`,
            )
          }
          addAuditInternal(next, {
            action: 'Réassignation expert',
            objectType: 'expertise',
            objectId: id,
            oldStatus: old,
            newStatus: 'assignee',
            comment: `Expert: ${opts?.expertId}`,
          })
        }
        next.expertiseRequests = next.expertiseRequests.map((r) => (r.id === id ? { ...req } : r))
        return { ...next }
      })
    },
    [addAuditInternal],
  )

  const expertUpdateRequest = useCallback(
    (
      id: string,
      patch: Partial<ExpertiseRequest>,
      action: 'draft' | 'send' | 'complement' | 'classify',
    ) => {
      setState((s) => {
        const next = { ...s }
        const req = next.expertiseRequests.find((r) => r.id === id)
        if (!req) return s
        const old = req.status
        Object.assign(req, patch, { updatedAt: new Date().toISOString() })
        if (action === 'draft') req.status = 'en_cours'
        if (action === 'send') {
          req.status = 'reponse_apportee'
          req.answeredAt = new Date().toISOString()
          next.notifications = notify(
            next,
            req.collaboratorId,
            'Réponse d’expert reçue',
            `L’expert a répondu à votre demande ${id}.`,
            '/collaborateur/expertise',
          )
        }
        if (action === 'complement') req.status = 'complements_demandes'
        if (action === 'classify') req.status = 'classee'
        addAuditInternal(next, {
          action: `Action expert: ${action}`,
          objectType: 'expertise',
          objectId: id,
          oldStatus: old,
          newStatus: req.status,
        })
        next.expertiseRequests = next.expertiseRequests.map((r) => (r.id === id ? { ...req } : r))
        return { ...next }
      })
    },
    [addAuditInternal],
  )

  const decideNovelty = useCallback(
    (id: string, action: 'validate' | 'refuse' | 'request_changes', reason?: string) => {
      setState((s) => {
        const next = { ...s }
        const nov = next.novelties.find((n) => n.id === id)
        if (!nov) return s
        const old = nov.status
        if (action === 'validate') {
          nov.status = 'integre'
          nov.validatedBy = s.sessionUserId ?? undefined
          nov.validatedAt = new Date().toISOString()
        } else if (action === 'refuse') {
          nov.status = 'refuse'
          nov.refusalReason = reason
          nov.validatedBy = s.sessionUserId ?? undefined
          nov.validatedAt = new Date().toISOString()
        } else {
          nov.status = 'en_analyse'
        }
        addAuditInternal(next, {
          action:
            action === 'validate'
              ? 'Validation et intégration nouveauté'
              : action === 'refuse'
                ? 'Refus nouveauté'
                : 'Demande de modifications',
          objectType: 'novelty',
          objectId: id,
          oldStatus: old,
          newStatus: nov.status,
          comment: reason,
        })
        next.novelties = next.novelties.map((n) => (n.id === id ? { ...nov } : n))
        return { ...next }
      })
    },
    [addAuditInternal],
  )

  const addNovelty = useCallback(
    (
      novelty: Omit<RegulatoryNovelty, 'id' | 'isDemo' | 'status' | 'detectionDate'> & {
        status?: RegulatoryNovelty['status']
      },
    ) => {
      const id = uid('nov')
      setState((s) => {
        const item: RegulatoryNovelty = {
          ...novelty,
          id,
          detectionDate: new Date().toISOString().slice(0, 10),
          status: novelty.status ?? 'en_attente_validation',
          isDemo: true,
        }
        const next = { ...s, novelties: [item, ...s.novelties] }
        addAuditInternal(next, {
          action: 'Ajout manuel de document',
          objectType: 'novelty',
          objectId: id,
          newStatus: item.status,
        })
        return next
      })
      return id
    },
    [addAuditInternal],
  )

  const decideExpertAccount = useCallback(
    (userId: string, accept: boolean, reason?: string) => {
      setState((s) => {
        const next = { ...s }
        const user = next.users.find((u) => u.id === userId)
        if (!user) return s
        const old = user.status
        user.status = accept ? 'actif' : 'refuse'
        next.users = next.users.map((u) => (u.id === userId ? { ...user } : u))
        next.notifications = notify(
          next,
          userId,
          accept ? 'Compte expert activé' : 'Demande de compte refusée',
          accept
            ? 'Votre compte expert a été accepté. Vous pouvez vous connecter.'
            : reason ?? 'Votre demande a été refusée.',
        )
        addAuditInternal(next, {
          action: accept ? 'Acceptation compte expert' : 'Refus compte expert',
          objectType: 'user',
          objectId: userId,
          oldStatus: old,
          newStatus: user.status,
          comment: reason,
        })
        return { ...next }
      })
    },
    [addAuditInternal],
  )

  const saveLetter = useCallback(
    (letter: PatrimonialLetter) => {
      setState((s) => {
        const exists = s.letters.some((l) => l.id === letter.id)
        const letters = exists
          ? s.letters.map((l) => (l.id === letter.id ? letter : l))
          : [letter, ...s.letters]
        const next = { ...s, letters }
        addAuditInternal(next, {
          action: exists ? 'Mise à jour lettre patrimoniale' : 'Création lettre patrimoniale',
          objectType: 'letter',
          objectId: letter.id,
          newStatus: letter.status,
        })
        return next
      })
    },
    [addAuditInternal],
  )

  const deleteLetterArchive = useCallback(
    (id: string) => {
      setState((s) => {
        const next = {
          ...s,
          letters: s.letters.map((l) =>
            l.id === id ? { ...l, status: 'archivee' as const, updatedAt: new Date().toISOString() } : l,
          ),
        }
        addAuditInternal(next, {
          action: 'Archivage lettre',
          objectType: 'letter',
          objectId: id,
          newStatus: 'archivee',
        })
        return next
      })
    },
    [addAuditInternal],
  )

  const saveClientFile = useCallback(
    (file: ClientFile) => {
      setState((s) => {
        const exists = s.clientFiles.some((c) => c.id === file.id)
        const clientFiles = exists
          ? s.clientFiles.map((c) => (c.id === file.id ? file : c))
          : [file, ...s.clientFiles]
        const next = { ...s, clientFiles }
        addAuditInternal(next, {
          action: exists ? 'Mise à jour dossier fiscal' : 'Création dossier fiscal',
          objectType: 'client_file',
          objectId: file.id,
          newStatus: file.status,
        })
        return next
      })
    },
    [addAuditInternal],
  )

  const updateFiscalParams = useCallback(
    (params: Partial<FiscalParams>) => {
      setState((s) => {
        const next = {
          ...s,
          fiscalParams: {
            ...s.fiscalParams,
            ...params,
            updatedAt: new Date().toISOString(),
            updatedBy: s.sessionUserId ?? undefined,
          },
        }
        addAuditInternal(next, {
          action: 'Mise à jour paramètres fiscaux',
          objectType: 'fiscal_params',
          objectId: 'fiscal-params',
        })
        return next
      })
    },
    [addAuditInternal],
  )

  const markNotificationRead = useCallback((id: string) => {
    setState((s) => ({
      ...s,
      notifications: s.notifications.map((n) => (n.id === id ? { ...n, read: true } : n)),
    }))
  }, [])

  const respondToComplement = useCallback(
    (id: string, followUp: string) => {
      setState((s) => {
        const req = s.expertiseRequests.find((r) => r.id === id)
        if (!req) return s
        const old = req.status
        const next = { ...s }
        const updated = {
          ...req,
          collaboratorFollowUp: followUp,
          status: 'en_cours' as const,
          updatedAt: new Date().toISOString(),
        }
        next.expertiseRequests = next.expertiseRequests.map((r) => (r.id === id ? updated : r))
        if (updated.expertId) {
          next.notifications = notify(
            next,
            updated.expertId,
            'Complément reçu',
            `Le collaborateur a répondu sur la demande ${id}.`,
            `/expert/questions/${id}`,
          )
        }
        addAuditInternal(next, {
          action: 'Complément collaborateur',
          objectType: 'expertise',
          objectId: id,
          oldStatus: old,
          newStatus: 'en_cours',
        })
        return next
      })
    },
    [addAuditInternal],
  )

  const resetDemo = useCallback(() => {
    setState((s) => {
      const seed = resetState()
      return { ...seed, sessionUserId: s.sessionUserId, rememberMe: s.rememberMe }
    })
  }, [])

  const addAudit = useCallback(
    (entry: Omit<AuditEntry, 'id' | 'timestamp' | 'userId' | 'userName'>) => {
      setState((s) => {
        const next = { ...s }
        addAuditInternal(next, entry)
        return next
      })
    },
    [addAuditInternal],
  )

  const value: AppStore = {
    state,
    currentUser,
    login,
    loginAs,
    logout,
    registerEmployee,
    registerExpert,
    askAssistant,
    createExpertiseRequest,
    decideExpertise,
    expertUpdateRequest,
    respondToComplement,
    decideNovelty,
    addNovelty,
    decideExpertAccount,
    saveLetter,
    deleteLetterArchive,
    saveClientFile,
    updateFiscalParams,
    markNotificationRead,
    resetDemo,
    addAudit,
  }

  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>
}

export function useAppStore() {
  const ctx = useContext(StoreContext)
  if (!ctx) throw new Error('useAppStore must be used within AppStoreProvider')
  return ctx
}

export function useActiveExperts(specialty?: 'juridique' | 'fiscale') {
  const { state } = useAppStore()
  return state.users.filter(
    (u) =>
      u.status === 'actif' &&
      (u.role === 'expert_juridique' || u.role === 'expert_fiscal') &&
      (!specialty || u.specialty === specialty),
  )
}

export function demoAccounts() {
  return [
    { label: 'Collaborateur — Amine Ben Salah', email: 'amine.bensalah@ameninvest.com.tn', role: 'collaborateur' as UserRole },
    { label: 'Comité des risques — Nabil Gharbi', email: 'nabil.gharbi@ameninvest.com.tn', role: 'comite_risques' as UserRole },
    { label: 'Expert juridique — Karim Jlassi', email: 'karim.juridique@experts.tn', role: 'expert_juridique' as UserRole },
    { label: 'Expert fiscal — Inès Bouaziz', email: 'ines.fiscale@experts.tn', role: 'expert_fiscal' as UserRole },
  ]
}

export { DEMO_PASSWORD }
