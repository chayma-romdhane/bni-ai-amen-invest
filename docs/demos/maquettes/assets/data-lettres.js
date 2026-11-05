/* BNI-AI — module « Lettres patrimoniales » (lot 5). Requiert data-collab.js (nouveautés validées).
   Contenus fictifs. Aucun envoi aux clients n'est simulé.
   Validation (décision du 26 oct. 2026) : le collaborateur peut valider lui-même sa lettre, ou la soumettre au comité
   des risques qui valide les lettres soumises. Une lettre soumise n'est plus modifiable. */
window.BNI_LETTRES = (function () {
  const C = window.BNI_DATA
  const STATUS = { brouillon: ['Brouillon', 'neutral'], en_attente_validation: ['En attente de validation', 'warn'], validee: ['Validée', 'ok'], archivee: ['Archivée', 'neutral'] }
  const SECTIONS = [
    ['editorial', 'Éditorial'], ['newsSummary', 'Synthèse des actualités'], ['regulatoryChanges', 'Changements réglementaires importants'],
    ['investorImpacts', 'Impacts potentiels pour les investisseurs'], ['patrimonialSection', 'Rubrique patrimoniale ou fiscale'],
    ['attentionPoints', 'Points d’attention'], ['sources', 'Sources et références'], ['disclaimer', 'Mentions de prudence'],
  ]
  const DISCLAIMER = 'Document d’information de démonstration Amen Invest / BNI-AI. Il ne constitue ni un conseil en investissement personnalisé, ni une sollicitation. Les informations réglementaires citées sont fictives et doivent être vérifiées dans les textes officiels.'
  const CLIENTS = [
    { id: 'CLI-DEMO-001', name: 'Mohamed Karray', profile: 'Résident · portefeuille titres et CEA' },
    { id: 'CLI-DEMO-002', name: 'Fatma Sassi', profile: 'Résidente · déclaration annuelle en préparation' },
  ]
  const ELEMENTS = [
    ['cea', 'Épargne en actions (CEA) : rappel du fonctionnement'],
    ['pv', 'Plus-values sur titres cotés : points de vigilance'],
    ['calendrier', 'Calendrier déclaratif de fin d’année'],
    ['diversification', 'Diversification du portefeuille : principes généraux'],
  ]
  const AUDIENCES = ['Clients patrimoniaux', 'Clientèle privée', 'Clients conseil', 'Tous les clients']
  const TYPES = { standard: 'Lettre standard', personnalisee: 'Lettre personnalisée (dossier client)' }

  const empty = () => Object.fromEntries(SECTIONS.map(([k]) => [k, '']))
  const LETTERS = [
    { id: 'let-1', seed: true, title: 'Lettre patrimoniale — Octobre 2026', period: 'mensuelle', start: '2026-10-01', end: '2026-10-31', lang: 'fr', audience: 'Clients patrimoniaux', type: 'standard', news: ['nov-1', 'nov-2'], elements: ['pv'],
      status: 'validee', author: 'Amine Ben Salah', created: '12 oct. 2026', updated: '14 oct. 2026', validatedBy: 'Nabil Gharbi', validatedAt: '14 oct. 2026 · 16:00', order: SECTIONS.map(([k]) => k),
      content: { ...empty(),
        editorial: 'Chers clients, cette lettre rassemble les principaux points de veille réglementaire et patrimoniale du mois, sélectionnés par nos équipes à partir des nouveautés validées par notre comité des risques.',
        newsSummary: 'Deux évolutions ont retenu notre attention ce mois-ci : la clarification des obligations de reporting des intermédiaires en Bourse et le rappel des modalités de calcul des plus-values sur titres cotés.',
        regulatoryChanges: 'Circulaire de démonstration du Conseil du Marché Financier : fréquence et formats de reporting précisés, applicables à compter du 1er octobre 2026. Instruction de démonstration du Ministère des Finances sur la base imposable des plus-values.',
        investorImpacts: 'Ces évolutions n’ont pas d’effet direct sur la gestion de vos avoirs, mais peuvent modifier les documents que nous vous transmettons et le traitement fiscal de certaines cessions.',
        patrimonialSection: 'Plus-values sur titres cotés : avant toute cession importante, votre conseiller peut vous aider à estimer l’effet fiscal à partir de votre situation.',
        attentionPoints: 'Les informations de cette lettre sont générales. Pour toute décision, rapprochez-vous de votre conseiller Amen Invest.',
        sources: 'Réf. démo CMF-2026-09 — Art. illustratifs 12 et 18\nRéf. démo MF-PV-2026 — Section illustrative 2',
        disclaimer: DISCLAIMER } },
    { id: 'let-2', seed: true, title: 'Brouillon — Lettre T4 2026', period: 'trimestrielle', start: '2026-10-01', end: '2026-12-31', lang: 'fr', audience: 'Clients conseil', type: 'standard', news: ['nov-1'], elements: [],
      status: 'brouillon', author: 'Amine Ben Salah', created: '21 oct. 2026', updated: '21 oct. 2026', order: SECTIONS.map(([k]) => k),
      content: { ...empty(), editorial: 'Éditorial en cours de rédaction.', disclaimer: DISCLAIMER } },
    { id: 'let-4', title: 'Lettre trimestrielle T3 2026 — Clientèle privée', period: 'trimestrielle', start: '2026-07-01', end: '2026-09-30', lang: 'fr', audience: 'Clientèle privée', type: 'standard', news: ['nov-1', 'nov-2', 'nov-6'], elements: ['cea', 'calendrier'],
      status: 'en_attente_validation', author: 'Sarra Trabelsi', created: '20 oct. 2026', updated: '23 oct. 2026', submittedAt: '23 oct. 2026 · 10:40', order: SECTIONS.map(([k]) => k),
      content: { ...empty(),
        editorial: 'Chers clients, le troisième trimestre a été marqué par plusieurs précisions réglementaires que nous résumons ci-dessous.',
        newsSummary: 'Trois nouveautés validées : reporting des intermédiaires, plus-values sur titres cotés et devoirs des intermédiaires envers leur clientèle.',
        regulatoryChanges: 'Les textes de démonstration cités précisent des obligations d’information et de reporting ; ils n’imposent aucune démarche de votre part.',
        investorImpacts: 'Vous pourriez recevoir des informations plus détaillées sur les opérations réalisées pour votre compte.',
        patrimonialSection: 'Épargne en actions : le plafond de versement utilisé dans nos simulations est un paramètre de démonstration, en cours de vérification par un expert fiscal.',
        attentionPoints: 'Calendrier de fin d’année : anticipez la collecte de vos justificatifs fiscaux.',
        sources: 'Réf. démo CMF-2026-09\nRéf. démo MF-PV-2026\nRéf. démo CMF-2026-06-AR',
        disclaimer: DISCLAIMER } },
    { id: 'let-5', title: 'Lettre personnalisée — Mohamed Karray', period: 'mensuelle', start: '2026-10-01', end: '2026-10-31', lang: 'fr', audience: 'Clients patrimoniaux', type: 'personnalisee', client: 'CLI-DEMO-001', news: ['nov-2'], elements: ['cea', 'pv'],
      status: 'brouillon', author: 'Amine Ben Salah', created: '24 oct. 2026', updated: '24 oct. 2026', order: SECTIONS.map(([k]) => k),
      content: { ...empty(), editorial: 'Cher Monsieur Karray, voici les points de veille utiles à votre situation patrimoniale ce mois-ci.', disclaimer: DISCLAIMER } },
    { id: 'let-3', title: 'Lettre patrimoniale — Septembre 2026', period: 'mensuelle', start: '2026-09-01', end: '2026-09-30', lang: 'fr', audience: 'Clients patrimoniaux', type: 'standard', news: ['nov-1'], elements: [],
      status: 'archivee', author: 'Amine Ben Salah', created: '10 sept. 2026', updated: '14 oct. 2026', validatedBy: 'Leila Mansouri', validatedAt: '15 sept. 2026 · 11:00', archivedAt: '14 oct. 2026', order: SECTIONS.map(([k]) => k),
      content: { ...empty(), editorial: 'Chers clients, voici notre sélection de septembre.', newsSummary: 'Annonce de la circulaire de démonstration sur le reporting des intermédiaires.', sources: 'Réf. démo CMF-2026-09', disclaimer: DISCLAIMER } },
  ]

  // ---------------------------------------------------------------- État simulé (onglet)
  const KEY = 'bni-maquette-lettres'
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY)) || { over: {}, added: [] } } catch { return { over: {}, added: [] } } }
  const save = (s) => { try { sessionStorage.setItem(KEY, JSON.stringify(s)) } catch {} }
  const all = () => { const s = load(); return [...s.added, ...LETTERS].map((l) => ({ ...l, ...(s.over[l.id] || {}) })) }
  const get = (id) => all().find((l) => l.id === id)
  const NOW = '26 oct. 2026'
  const time = () => `${NOW} · ${new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}`
  function put(l) {
    const s = load()
    if (s.added.some((x) => x.id === l.id)) s.added = s.added.map((x) => (x.id === l.id ? l : x))
    else if (LETTERS.some((x) => x.id === l.id)) s.over[l.id] = l
    else s.added.unshift(l)
    save(s)
  }
  const audit = (...a) => window.BNI_COMITE?.actions.logAction(...a)

  // Brouillon généré (simulation) à partir des nouveautés et éléments choisis
  function generate(l) {
    const news = l.news.map((id) => C.NEWS.find((n) => n.id === id)).filter(Boolean)
    const els = ELEMENTS.filter(([k]) => l.elements.includes(k))
    const client = CLIENTS.find((c) => c.id === l.client)
    const periodTxt = `du ${C.fmt(l.start)} au ${C.fmt(l.end)}`
    return {
      editorial: `${client ? `Cher client (${client.name}), ` : 'Chers clients, '}cette lettre ${l.period === 'mensuelle' ? 'mensuelle' : 'trimestrielle'} couvre la période ${periodTxt}. Elle rassemble les évolutions réglementaires validées par notre comité des risques et les points patrimoniaux à retenir.`,
      newsSummary: news.length ? news.map((n) => `• ${n.titleFr || n.title} (${C.AUTH[n.auth].name}, ${C.fmt(n.pub)}) : ${n.summaryFr || n.summary}`).join('\n') : 'Aucune actualité sélectionnée.',
      regulatoryChanges: news.flatMap((n) => (n.changes || []).map((c) => `• ${c} — ${n.ref}`)).join('\n') || 'Aucun changement réglementaire majeur sur la période.',
      investorImpacts: news.map((n) => `• ${n.impact}`).join('\n') || 'Pas d’impact identifié.',
      patrimonialSection: els.length ? els.map(([, t]) => `• ${t}.`).join('\n') + (client ? `\nCes points sont à rapprocher du profil de votre dossier (${client.profile}).` : '') : 'Aucune rubrique patrimoniale sélectionnée.',
      attentionPoints: 'Les informations de cette lettre sont générales et ne tiennent pas compte de votre situation particulière. Rapprochez-vous de votre conseiller avant toute décision.',
      sources: news.map((n) => `${n.ref} — ${n.titleFr || n.title}`).join('\n') || '—',
      disclaimer: DISCLAIMER,
    }
  }

  const actions = {
    // Fusion avec la lettre enregistrée : conserve auteur, dates et statut non présents dans la copie de l’assistant
    save(l, who) { put({ ...(get(l.id) || {}), ...l, updated: NOW }) },
    create(base, who) {
      const id = 'let-' + Date.now().toString(36)
      const l = { order: SECTIONS.map(([k]) => k), content: empty(), news: [], elements: [], ...base, id, status: 'brouillon', author: who, created: NOW, updated: NOW }
      put(l); audit(who, 'Création d’une lettre patrimoniale', 'Lettre', id, '—', 'brouillon', l.title); return l
    },
    duplicate(id, who) {
      const src = get(id)
      const l = { ...src, id: 'let-' + Date.now().toString(36), title: src.title + ' (copie)', status: 'brouillon', author: who, created: NOW, updated: NOW, validatedBy: undefined, validatedAt: undefined, archivedAt: undefined, submittedAt: undefined }
      put(l); audit(who, 'Duplication d’une lettre patrimoniale', 'Lettre', l.id, '—', 'brouillon', `Copie de ${id}`); return l
    },
    submit(id, who) { const l = get(id); put({ ...l, status: 'en_attente_validation', submittedAt: time(), updated: NOW }); audit(who, 'Soumission d’une lettre à validation', 'Lettre', id, l.status, 'en_attente_validation', l.title) },
    validate(id, who, byComite = false) { const l = get(id); put({ ...l, status: 'validee', validatedBy: who, validatedAt: time(), updated: NOW }); audit(who, 'Validation d’une lettre patrimoniale', 'Lettre', id, l.status, 'validee', l.title, byComite) },
    archive(id, who) { const l = get(id); put({ ...l, status: 'archivee', archivedAt: NOW, updated: NOW }); audit(who, 'Archivage lettre', 'Lettre', id, l.status, 'archivee', l.title) },
  }
  return { STATUS, SECTIONS, CLIENTS, ELEMENTS, AUDIENCES, TYPES, DISCLAIMER, all, get, generate, actions, empty }
})()
