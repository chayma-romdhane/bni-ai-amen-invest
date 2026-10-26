import type { ClientFile, FiscalParams, FiscalRecommendation, FiscalReport, TaxSimulation } from '@/types'
import { uid } from '@/utils/format'

export function emptyClientFile(userId: string): ClientFile {
  return {
    id: uid('cli'),
    internalId: `CLI-DEMO-${Math.floor(100 + Math.random() * 900)}`,
    firstName: '',
    lastName: '',
    taxResidence: 'Tunisie',
    residencyStatus: 'resident',
    personalSituation: '',
    fiscalYear: 2025,
    incomeDeclared: 0,
    mobileIncome: 0,
    capitalGains: 0,
    investments: '',
    wealthTotal: 0,
    ceaContributions: 0,
    notes: 'Dossier fictif de démonstration — ne correspond pas à un vrai client.',
    status: 'en_preparation',
    createdBy: userId,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    isDemo: true,
  }
}

export function collectMissingInformation(file: ClientFile): string[] {
  const list: string[] = []
  if (!file.firstName || !file.lastName) list.push('Identité incomplète')
  if (!file.personalSituation) list.push('Situation personnelle non renseignée')
  if (!file.investments) list.push('Détail des placements manquant')
  if (!file.ceaContributions && file.ceaContributions !== 0) list.push('Versements CEA non renseignés')
  if (file.incomeDeclared === 0 && file.mobileIncome === 0 && file.capitalGains === 0) {
    list.push('Aucun revenu saisi — simulation peu exploitable')
  }
  return list
}

export function buildFiscalReport(file: ClientFile, sim: TaxSimulation, recs: FiscalRecommendation[]): FiscalReport {
  return {
    id: uid('rep'),
    executiveSummary: `Simulation de démonstration pour ${file.firstName} ${file.lastName} (année ${file.fiscalYear}). Impôt estimé : ${sim.estimatedTax} TND. Les résultats restent indicatifs et soumis à validation d’un expert fiscal.`,
    situation: `${file.firstName} ${file.lastName} — ${file.residencyStatus}, résidence ${file.taxResidence}. Situation : ${file.personalSituation || 'non renseignée'}.`,
    dataUsed: `Revenus déclarés ${file.incomeDeclared} TND, revenus mobiliers ${file.mobileIncome} TND, plus-values ${file.capitalGains} TND, patrimoine ${file.wealthTotal} TND.`,
    calculationDetail: sim.brackets.map((b) => `${b.label} : ${b.amount} TND`).join('\n'),
    recommendations: recs,
    sources: 'Paramètres fiscaux configurables du prototype BNI-AI. Documents de démonstration uniquement.',
    hypotheses: [...sim.hypotheses, sim.disclaimer].join('\n'),
    missingInformation: collectMissingInformation(file),
    generatedAt: new Date().toISOString(),
    isDemo: true,
  }
}

export function simulateTax(file: ClientFile, params: FiscalParams): TaxSimulation {
  const incomes = file.incomeDeclared + file.mobileIncome + file.capitalGains
  const deductions = Math.min(5000, Math.round(incomes * 0.05))
  let remaining = Math.max(0, incomes - deductions)
  let estimatedTax = 0
  const brackets: { label: string; amount: number }[] = []
  let lower = 0
  for (const b of params.incomeTaxBrackets) {
    const slice = Math.min(remaining, Math.max(0, b.upTo - lower))
    const amount = Math.round((slice * b.rate) / 100)
    brackets.push({ label: `Tranche démo ${b.rate} % (jusqu’à ${b.upTo})`, amount })
    estimatedTax += amount
    remaining -= slice
    lower = b.upTo
    if (remaining <= 0) break
  }
  return {
    incomes,
    deductions,
    taxableBase: incomes - deductions,
    estimatedTax,
    brackets,
    hypotheses: [
      'Barème et abattements issus des paramètres fiscaux configurables du prototype.',
      'Ces valeurs ne constituent pas le barème officiel tunisien.',
    ],
    disclaimer: params.disclaimer,
    calculatedAt: new Date().toISOString(),
    isDemo: true,
  }
}

export function buildRecommendations(file: ClientFile, params: FiscalParams): FiscalRecommendation[] {
  return [
    {
      id: 'rec-1',
      objective: 'Vérifier l’éligibilité au CEA',
      dataUsed: `Versements déclarés : ${file.ceaContributions ?? 0} TND`,
      ruleToVerify: `Plafond de démonstration configurable : ${params.ceaMaxContribution} TND`,
      potentialBenefit: 'Avantage potentiel estimé selon paramètres démo — à confirmer',
      eligibility: 'Conditions d’éligibilité à vérifier par un expert fiscal',
      risks: 'Ne pas promettre une réduction d’impôt sans validation',
      sources: 'PARAM-CEA-DEMO',
      validationStatus: 'a_verifier',
    },
    {
      id: 'rec-2',
      objective: 'Vérifier la cohérence des plus-values déclarées',
      dataUsed: `Plus-values : ${file.capitalGains} TND`,
      ruleToVerify: 'Références documentaires de démonstration sur les titres cotés',
      eligibility: 'Contrôle documentaire recommandé',
      risks: 'Écarts possibles avec les avis d’opéré',
      sources: 'Réf. démo MF-PV-2026',
      validationStatus: 'a_verifier',
    },
    {
      id: 'rec-3',
      objective: 'Identifier les justificatifs manquants',
      dataUsed: file.investments,
      ruleToVerify: 'Liste indicative des pièces pour dossier patrimonial',
      eligibility: 'Selon le type de déclaration retenu',
      risks: 'Dossier incomplet',
      sources: 'Procédure interne démo',
      validationStatus: 'a_verifier',
    },
  ]
}

export function simulateWealthTax(wealthTotal: number, rate: number) {
  const exclusions = Math.min(wealthTotal * 0.1, 50000)
  const base = Math.max(0, wealthTotal - exclusions)
  return {
    declared: wealthTotal,
    excluded: exclusions,
    exclusionReason: 'Abattement forfaitaire de démonstration (paramétrable) — non officiel',
    base,
    tax: Math.round((base * rate) / 100),
    rate,
  }
}

export function simulateCea(contributions: number, maxContribution: number, income: number) {
  const eligibleAmount = Math.min(contributions, maxContribution)
  const estimatedAdvantage = Math.round(eligibleAmount * 0.1)
  return {
    contributions,
    maxContribution,
    eligibleAmount,
    estimatedAdvantage,
    incomeContext: income,
    checks: [
      'Vérifier l’ouverture et la durée de détention du CEA',
      'Confirmer le plafond applicable auprès d’un expert fiscal',
      'Contrôler la nature des revenus concernés',
    ],
    disclaimer:
      'Simulation de démonstration basée sur des paramètres configurables. Aucun plafond légal n’est inventé comme règle officielle.',
  }
}
