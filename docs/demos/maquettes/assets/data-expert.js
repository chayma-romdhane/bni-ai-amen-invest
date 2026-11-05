/* BNI-AI — espace expert (lot 4). Requiert data-collab.js et data-comite.js.
   L'expert connecté dépend du rôle de la page : expert_juridique → Karim Jlassi, expert_fiscal → Inès Bouaziz. */
window.BNI_EXPERT = (function () {
  const K = window.BNI_COMITE, C = window.BNI_DATA
  const role = document.body.dataset.role
  const ME = role === 'expert_fiscal'
    ? { id: 'u-exp-f-1', name: 'Inès Bouaziz', domain: 'fiscal', role }
    : { id: 'u-exp-j-1', name: 'Karim Jlassi', domain: 'juridique', role: 'expert_juridique' }

  const QUEUE = ['assignee', 'en_cours', 'complements_demandes']
  const DONE = ['reponse_apportee', 'classee']
  const MONTHS = { 'janv.': 0, 'févr.': 1, mars: 2, 'avr.': 3, mai: 4, juin: 5, 'juil.': 6, 'août': 7, 'sept.': 8, 'oct.': 9, 'nov.': 10, 'déc.': 11 }
  const toDate = (s) => { const [d, m, y] = String(s).split(' · ')[0].split(' '); return new Date(+y, MONTHS[m] ?? 0, +d) }
  const daysAgo = (s) => Math.round((new Date(2026, 9, 26) - toDate(s)) / 864e5)

  const mine = () => K.reqs().filter((r) => r.expertId === ME.id)
  // Réponse IA et sources : celles de la demande, sinon celles de la question d'origine (espace collaborateur)
  const ai = (r) => {
    const q = r.qid ? C.QUESTIONS.find((x) => x.id === r.qid) : null
    return {
      text: r.answer !== undefined ? r.answer : q?.answer.synthetic ?? null,
      sources: r.sources || q?.answer.sources.map((s) => `${s.ref} — ${s.passage}`) || [],
      cat: r.score >= 80 ? 1 : r.score >= 50 ? 2 : 3,
    }
  }
  // Réponse envoyée : pendant la session, sinon données de démonstration (EXP-0131, EXP-0127)
  const answerOf = (r) => r.expertAnswer || C.REQUESTS.find((x) => x.ref === r.ref)?.expert || null
  // Priorité (règle proposée, à valider) : haute si fiabilité < 50 % ou sujet de conformité
  const priority = (r) => (r.score < 50 || r.subdomain === 'conformite' ? 'haute' : 'normale')
  const PRIO = { haute: ['Haute', 'risk'], normale: ['Normale', 'neutral'] }

  function refreshNav() {
    const n = mine().filter((r) => ['assignee', 'en_cours'].includes(r.status)).length
    const a = document.querySelector('.nav a[href="expert-questions.html"]')
    if (!a) return
    let el = a.querySelector('.count')
    if (!n) return el?.remove()
    if (!el) { a.insertAdjacentHTML('beforeend', '<span class="count"></span>'); el = a.querySelector('.count') }
    el.textContent = n
  }
  refreshNav()

  // ---------------------------------------------------------------- Paramètres fiscaux (expert fiscal)
  // Plafond CEA et barème IR repris du simulateur CEA public d'Amen Invest (ameninvest.com/espaces-clients/cea) ;
  // taux de l'impôt sur la fortune repris de src/data/seed.ts (démonstration). Tous restent à valider par un expert.
  const PARAMS = [
    { id: 'cea', label: 'Plafond de versement CEA', value: '100 000', unit: 'TND par an', used: 'Simulateur CEA (repris du site Amen Invest), rapports personnalisés' },
    { id: 'ifortune', label: 'Taux de l’impôt sur la fortune', value: '0,5', unit: '% du patrimoine imposable', used: 'Module impôt sur la fortune' },
    { id: 'bar1', label: 'Barème IR — tranche 1', value: '0 à 5 000 TND : 0', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar2', label: 'Barème IR — tranche 2', value: '5 000 à 10 000 TND : 15', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar3', label: 'Barème IR — tranche 3', value: '10 000 à 20 000 TND : 25', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar4', label: 'Barème IR — tranche 4', value: '20 000 à 30 000 TND : 30', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar5', label: 'Barème IR — tranche 5', value: '30 000 à 40 000 TND : 33', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar6', label: 'Barème IR — tranche 6', value: '40 000 à 50 000 TND : 36', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar7', label: 'Barème IR — tranche 7', value: '50 000 à 70 000 TND : 38', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
    { id: 'bar8', label: 'Barème IR — tranche 8', value: 'au-delà de 70 000 TND : 40', unit: '%', used: 'Impôt sur le revenu (déclaration, rapports)' },
  ]
  const PKEY = 'bni-maquette-fiscal-params'
  const pState = () => { try { return JSON.parse(sessionStorage.getItem(PKEY) || '{}') } catch { return {} } }
  const params = () => { const s = pState(); return PARAMS.map((p) => ({ status: 'a_verifier', source: '', updated: 'Données de départ du prototype', ...p, ...(s[p.id] || {}) })) }
  const setParam = (id, patch) => { try { const s = pState(); s[id] = { ...(s[id] || {}), ...patch }; sessionStorage.setItem(PKEY, JSON.stringify(s)) } catch {} }
  const P_STATUS = { a_verifier: ['À vérifier', 'warn'], modifie: ['Modifié — à valider', 'info'], valide: ['Validé par un expert', 'ok'] }

  return { ME, QUEUE, DONE, mine, ai, answerOf, priority, PRIO, daysAgo, refreshNav, params, setParam, P_STATUS }
})()
