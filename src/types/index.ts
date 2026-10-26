export type UserRole =
  | 'collaborateur'
  | 'comite_risques'
  | 'expert_juridique'
  | 'expert_fiscal'

export type AccountStatus = 'actif' | 'en_attente' | 'refuse' | 'inactif'

export interface User {
  id: string
  email: string
  password: string
  firstName: string
  lastName: string
  role: UserRole
  status: AccountStatus
  matricule?: string
  specialty?: 'juridique' | 'fiscale'
  avatarInitials: string
  department?: string
  createdAt: string
}

export type Domain =
  | 'juridique'
  | 'fiscalite'
  | 'marche_financier'
  | 'conformite'
  | 'procedures_internes'

export type DocumentType =
  | 'loi'
  | 'decret'
  | 'circulaire'
  | 'reglement'
  | 'instruction'
  | 'avis'
  | 'procedure'
  | 'autre'

export type NoveltyStatus =
  | 'detecte'
  | 'en_analyse'
  | 'en_attente_validation'
  | 'valide'
  | 'refuse'
  | 'integre'

export interface RegulatoryNovelty {
  id: string
  title: string
  type: DocumentType
  authority: string
  authorityUrl: string
  publicationDate: string
  effectiveDate?: string
  detectionDate: string
  domain: Domain
  summary: string
  impact: string
  language: 'fr' | 'ar'
  status: NoveltyStatus
  changes?: string[]
  references?: string[]
  articles?: string[]
  businessConsequences?: string[]
  similarDocs?: string[]
  previousVersionId?: string
  refusalReason?: string
  validatedBy?: string
  validatedAt?: string
  isDemo: true
}

export type ReliabilityCategory = 1 | 2 | 3

export interface SourceRef {
  id: string
  title: string
  reference: string
  excerpt: string
  date: string
  url?: string
  language: 'fr' | 'ar'
  isDemo: true
}

export interface AiAnswer {
  synthetic: string
  detailed: string
  reservations?: string
  sources: SourceRef[]
  reliabilityScore: number
  category: ReliabilityCategory
  corpusUpdatedAt: string
  language: 'fr' | 'ar'
  isDemo: true
}

export interface ConversationMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  answer?: AiAnswer
  createdAt: string
}

export interface Conversation {
  id: string
  userId: string
  title: string
  domain?: Domain
  messages: ConversationMessage[]
  createdAt: string
  updatedAt: string
}

export type ExpertiseStatus =
  | 'en_attente_comite'
  | 'approuvee'
  | 'refusee'
  | 'assignee'
  | 'en_cours'
  | 'reponse_apportee'
  | 'complements_demandes'
  | 'classee'

export interface ExpertiseRequest {
  id: string
  collaboratorId: string
  question: string
  aiAnswer?: AiAnswer
  motif: string
  domain: 'juridique' | 'fiscal'
  expertId?: string
  requestedExpertId?: string
  comment?: string
  collaboratorFollowUp?: string
  status: ExpertiseStatus
  committeeNote?: string
  refusalReason?: string
  expertDraft?: string
  expertAnswer?: string
  expertReasoning?: string
  expertReferences?: string
  expertReservations?: string
  expertRecommendations?: string
  createdAt: string
  updatedAt: string
  answeredAt?: string
}

export type LetterStatus = 'brouillon' | 'en_attente_validation' | 'validee' | 'archivee'

export interface PatrimonialLetter {
  id: string
  title: string
  period: 'mensuelle' | 'trimestrielle'
  startDate: string
  endDate: string
  language: 'fr' | 'ar'
  audience: string
  letterType: string
  clientId?: string
  selectedNoveltyIds: string[]
  content: {
    editorial: string
    newsSummary: string
    regulatoryChanges: string
    investorImpacts: string
    patrimonialSection: string
    attentionPoints: string
    sources: string
    disclaimer: string
  }
  status: LetterStatus
  createdBy: string
  createdAt: string
  updatedAt: string
  validatedBy?: string
  validatedAt?: string
}

export type FiscalFileStatus =
  | 'en_preparation'
  | 'simulation_effectuee'
  | 'rapport_genere'
  | 'en_attente_validation'
  | 'valide'

export interface ClientFile {
  id: string
  internalId: string
  firstName: string
  lastName: string
  taxResidence: string
  residencyStatus: 'resident' | 'non_resident'
  personalSituation: string
  fiscalYear: number
  incomeDeclared: number
  mobileIncome: number
  capitalGains: number
  investments: string
  wealthTotal: number
  ceaContributions?: number
  notes?: string
  status: FiscalFileStatus
  simulation?: TaxSimulation
  report?: FiscalReport
  declarationDraft?: {
    type: string
    income: number
    mobileIncome: number
    capitalGains: number
    notes: string
    preparedAt: string
    estimatedTax: number
    taxableBase: number
    isDemo: true
  }
  createdBy: string
  createdAt: string
  updatedAt: string
  isDemo: true
}

export interface TaxSimulation {
  incomes: number
  deductions: number
  taxableBase: number
  estimatedTax: number
  brackets: { label: string; amount: number }[]
  hypotheses: string[]
  disclaimer: string
  calculatedAt: string
  isDemo: true
}

export interface FiscalRecommendation {
  id: string
  objective: string
  dataUsed: string
  ruleToVerify: string
  potentialBenefit?: string
  eligibility: string
  risks: string
  sources: string
  validationStatus: 'a_verifier' | 'validee' | 'refusee'
}

export interface FiscalReport {
  id: string
  executiveSummary: string
  situation: string
  dataUsed: string
  calculationDetail: string
  recommendations: FiscalRecommendation[]
  sources: string
  hypotheses: string
  missingInformation: string[]
  generatedAt: string
  validatedBy?: string
  validatedAt?: string
  isDemo: true
}

export interface AuditEntry {
  id: string
  timestamp: string
  userId: string
  userName: string
  action: string
  objectType: string
  objectId: string
  oldStatus?: string
  newStatus?: string
  comment?: string
}

export interface NotificationItem {
  id: string
  userId: string
  title: string
  message: string
  read: boolean
  createdAt: string
  link?: string
}

export interface FiscalParams {
  ceaMaxContribution: number
  wealthTaxRate: number
  incomeTaxBrackets: { upTo: number; rate: number }[]
  updatedBy?: string
  updatedAt?: string
  disclaimer: string
}

export interface AppState {
  users: User[]
  novelties: RegulatoryNovelty[]
  conversations: Conversation[]
  expertiseRequests: ExpertiseRequest[]
  letters: PatrimonialLetter[]
  clientFiles: ClientFile[]
  auditLog: AuditEntry[]
  notifications: NotificationItem[]
  fiscalParams: FiscalParams
  sessionUserId: string | null
  rememberMe: boolean
}
