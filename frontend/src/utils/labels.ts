import type {
  Domain,
  DocumentType,
  ExpertiseStatus,
  FiscalFileStatus,
  LetterStatus,
  NoveltyStatus,
  UserRole,
} from '@/types'

export const roleLabel: Record<UserRole, string> = {
  collaborateur: 'Collaborateur',
  comite_risques: 'Comité des risques',
  expert_juridique: 'Expert juridique',
  expert_fiscal: 'Expert fiscal',
}

export const domainLabel: Record<Domain, string> = {
  juridique: 'Juridique',
  fiscalite: 'Fiscalité',
  marche_financier: 'Marché financier',
  conformite: 'Conformité et LAB/FT',
  procedures_internes: 'Procédures internes',
}

export const documentTypeLabel: Record<DocumentType, string> = {
  loi: 'Loi',
  decret: 'Décret',
  circulaire: 'Circulaire',
  reglement: 'Règlement',
  instruction: 'Instruction',
  avis: 'Avis',
  procedure: 'Procédure',
  autre: 'Autre',
}

export const noveltyStatusLabel: Record<NoveltyStatus, string> = {
  detecte: 'Détecté',
  en_analyse: 'En cours d’analyse',
  en_attente_validation: 'En attente de validation',
  valide: 'Validé',
  refuse: 'Refusé',
  integre: 'Intégré à la base',
}

export const expertiseStatusLabel: Record<ExpertiseStatus, string> = {
  en_attente_comite: 'En attente de validation du comité',
  approuvee: 'Approuvée',
  refusee: 'Refusée',
  assignee: 'Assignée à l’expert',
  en_cours: 'En cours',
  reponse_apportee: 'Réponse apportée',
  complements_demandes: 'Compléments demandés',
  classee: 'Classée',
}

export const letterStatusLabel: Record<LetterStatus, string> = {
  brouillon: 'Brouillon',
  en_attente_validation: 'En attente de validation',
  validee: 'Validée',
  archivee: 'Archivée',
}

export const fiscalFileStatusLabel: Record<FiscalFileStatus, string> = {
  en_preparation: 'En préparation',
  simulation_effectuee: 'Simulation effectuée',
  rapport_genere: 'Rapport généré',
  en_attente_validation: 'En attente de validation',
  valide: 'Validé',
}

export const homeByRole: Record<UserRole, string> = {
  collaborateur: '/collaborateur',
  comite_risques: '/comite',
  expert_juridique: '/expert',
  expert_fiscal: '/expert',
}
