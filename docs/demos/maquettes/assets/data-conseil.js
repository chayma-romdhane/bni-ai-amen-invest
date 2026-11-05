/* BNI-AI — module « Conseil patrimonial et fiscal » (lot 6).
   Dossiers et clients fictifs. Les calculs n'utilisent QUE les paramètres fiscaux configurables (lot 4) :
   aucune déduction, exclusion ou avantage fiscal n'est appliqué tant qu'une règle n'est pas configurée et validée.
   Écart volontaire avec services/taxDemo.ts, qui applique des abattements forfaitaires inventés. */
window.BNI_CONSEIL = (function () {
  const fmtTND = (n) => new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 }).format(Math.round(n)) + ' TND'
  const num = (s) => { const m = String(s).replace(/\s/g, '').replace(',', '.').match(/-?\d+(\.\d+)?/g); return m ? +m[m.length - 1] : 0 }

  // ---------------------------------------------------------------- Paramètres fiscaux (lus depuis l'espace expert)
  // Barème IR par défaut : repris du simulateur CEA public d'Amen Invest (8 tranches), modifiable par l'expert fiscal
  const P_DEFAULT = { cea: '100 000', ifortune: '0,5', bar1: '0 à 5 000 TND : 0', bar2: '5 000 à 10 000 TND : 15', bar3: '10 000 à 20 000 TND : 25', bar4: '20 000 à 30 000 TND : 30', bar5: '30 000 à 40 000 TND : 33', bar6: '40 000 à 50 000 TND : 36', bar7: '50 000 à 70 000 TND : 38', bar8: 'au-delà de 70 000 TND : 40' }
  const P_STATUS = { a_verifier: ['À vérifier', 'warn'], modifie: ['Modifié — à valider', 'info'], valide: ['Validé par un expert', 'ok'] }
  function params() {
    let s = {}
    try { s = JSON.parse(sessionStorage.getItem('bni-maquette-fiscal-params') || '{}') } catch {}
    const v = (id) => ({ value: (s[id] && s[id].value) || P_DEFAULT[id], status: (s[id] && s[id].status) || 'a_verifier' })
    const bounds = [5000, 10000, 20000, 30000, 40000, 50000, 70000, Infinity]
    return {
      cea: { amount: num(v('cea').value), status: v('cea').status },
      wealth: { rate: num(v('ifortune').value), status: v('ifortune').status },
      brackets: bounds.map((b, i) => 'bar' + (i + 1)).map((id, i) => ({ upTo: bounds[i], rate: num(v(id).value), status: v(id).status, label: v(id).value })),
    }
  }
  const allValidated = (p) => p.brackets.every((b) => b.status === 'valide')

  // ---------------------------------------------------------------- Sources (lot 7)
  // Seule la source CEA est réelle (site public d'Amen Invest). Les autres entrées sont des exemples fictifs
  // qui montrent comment chaque recommandation cite ses sources, en attendant les textes, sites et e-mails réels.
  const SOURCES = {
    'src-cea': { type: 'Site', label: 'Amen Invest — Compte d’épargne en actions et simulateur CEA, ameninvest.com/espaces-clients/cea (consulté le 27 oct. 2026)' },
    'src-jort': { type: 'Texte', label: 'Réf. démo JORT-2026-001 — Dispositions relatives aux revenus de capitaux mobiliers (document fictif)' },
    'src-pv': { type: 'Note', label: 'Réf. démo MF-PV-2026 — Fiscalité des plus-values de cession de titres cotés (document fictif)' },
    'src-site': { type: 'Site', label: 'Exemple — Page d’information publique sur la déclaration annuelle (adresse non renseignée, fictif)' },
    'src-mail': { type: 'E-mail', label: 'Exemple — E-mail du comité des risques du 20 oct. 2026 sur la présentation des simulations au client (fictif)' },
    'src-params': { type: 'Paramètres', label: 'Paramètres fiscaux configurables du prototype (barème IR, plafond CEA, taux d’impôt sur la fortune)' },
  }

  // ---------------------------------------------------------------- Types de déclaration (repris de DeclarationPage.tsx)
  const DECL = {
    annuelle_revenus: { label: 'Déclaration annuelle des revenus', show: ['situation', 'salaries', 'mobile', 'gains'] },
    plus_values: { label: 'Focus plus-values sur titres', show: ['gains'] },
    non_resident: { label: 'Non-résident — revenus de source tunisienne', show: ['country', 'mobile', 'gains'] },
  }
  const STATUS = { en_preparation: ['En préparation', 'neutral'], simulation_effectuee: ['Simulation effectuée', 'info'], rapport_genere: ['Rapport généré', 'info'], en_attente_validation: ['En attente de validation', 'warn'], valide: ['Validé', 'ok'] }

  // ---------------------------------------------------------------- Dossiers fictifs
  const FILES = [
    { id: 'cli-1', seed: true, ref: 'CLI-DEMO-001', first: 'Mohamed', last: 'Karray', residence: 'Tunisie', resident: true, country: '', situation: 'Marié, 2 enfants', year: 2025, decl: 'annuelle_revenus',
      salaries: [{ label: 'Salaires et traitements', amount: 85000 }],
      mobile: [{ label: 'Dividendes — actions cotées', amount: 9000 }, { label: 'Revenus de SICAV', amount: 3000 }],
      gains: [{ label: 'Actions cotées — société A', sale: 24500, cost: 20000 }],
      assets: [{ label: 'Résidence principale', value: 380000, excluded: true, why: 'Exclusion proposée par le conseiller — règle d’exonération à vérifier par un expert' }, { label: 'Portefeuille titres (BVMT)', value: 150000 }, { label: 'Parts de SICAV Amen', value: 72000 }, { label: 'Compte épargne en actions', value: 18000 }],
      cea: { contrib: 18000, opened: '2023-03-15' },
      docs: { salaires: true, dividendes: true, avis_opere: false, releve_cea: true },
      demoSims: ['declaration', 'fortune', 'cea'], status: 'en_attente_validation', author: 'Amine Ben Salah', created: '1 sept. 2026', updated: '23 oct. 2026', simulatedAt: '15 oct. 2026', reportAt: '23 oct. 2026', submittedAt: '23 oct. 2026 · 10:15' },
    { id: 'cli-2', seed: true, ref: 'CLI-DEMO-002', first: 'Fatma', last: 'Sassi', residence: 'Tunisie', resident: true, country: '', situation: 'Célibataire', year: 2025, decl: 'annuelle_revenus',
      salaries: [{ label: 'Salaires et traitements', amount: 42000 }], mobile: [{ label: 'Revenus de FCP Amen', amount: 3000 }], gains: [],
      assets: [{ label: 'Parts de FCP Amen', value: 60000 }, { label: 'Épargne bancaire', value: 120000 }], cea: { contrib: 0, opened: '' },
      docs: { salaires: false, dividendes: false },
      status: 'en_preparation', author: 'Sarra Trabelsi', created: '10 oct. 2026', updated: '10 oct. 2026' },
    { id: 'cli-3', ref: 'CLI-DEMO-003', first: 'Hichem', last: 'Ben Youssef', residence: 'Tunisie', resident: true, country: '', situation: 'Marié, sans enfant', year: 2025, decl: 'annuelle_revenus',
      salaries: [{ label: 'Salaires et traitements', amount: 64000 }], mobile: [{ label: 'Dividendes — actions cotées', amount: 5000 }], gains: [],
      assets: [{ label: 'Portefeuille titres (BVMT)', value: 210000 }, { label: 'Compte épargne en actions', value: 30000 }, { label: 'Parts de SICAV Amen', value: 70000 }], cea: { contrib: 30000, opened: '2021-06-01' },
      docs: { salaires: true, dividendes: true, releve_cea: true },
      demoSims: ['declaration', 'fortune', 'cea'], status: 'valide', author: 'Amine Ben Salah', created: '2 sept. 2026', updated: '10 oct. 2026', simulatedAt: '20 sept. 2026', reportAt: '28 sept. 2026', submittedAt: '29 sept. 2026', validatedBy: 'Inès Bouaziz', validatedAt: '10 oct. 2026 · 15:30', validationNote: 'Recommandations cohérentes avec le scénario de démonstration ; paramètres du barème à confirmer avant tout usage réel.' },
    { id: 'cli-4', ref: 'CLI-DEMO-004', first: 'Rim', last: 'Chaouachi', residence: 'France', resident: false, country: 'France', situation: '', year: 2025, decl: 'non_resident',
      salaries: [], mobile: [{ label: 'Dividendes — actions cotées tunisiennes', amount: 15000 }], gains: [{ label: 'Actions cotées — société B', sale: 12000, cost: 10000 }],
      assets: [{ label: 'Portefeuille titres (BVMT)', value: 240000 }], cea: { contrib: 0, opened: '' },
      docs: { dividendes: true, avis_opere: true, residence: false },
      status: 'rapport_genere', author: 'Sarra Trabelsi', created: '5 oct. 2026', updated: '20 oct. 2026', simulatedAt: '18 oct. 2026', reportAt: '20 oct. 2026' },
  ]

  // ---------------------------------------------------------------- État simulé (onglet)
  const KEY = 'bni-maquette-conseil'
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY)) || { over: {}, added: [] } } catch { return { over: {}, added: [] } } }
  const store = (s) => { try { sessionStorage.setItem(KEY, JSON.stringify(s)) } catch {} }
  const seedSims = (f) => (f.sims || !f.demoSims ? f : { ...f, sims: Object.fromEntries(f.demoSims.map((k) => [k, snapshot(f, k, null, f.author, f.reportAt + ' · 09:40')])) })
  const all = () => { const s = load(); return [...s.added, ...FILES].map((f) => seedSims({ ...f, ...(s.over[f.id] || {}) })) }
  const get = (id) => all().find((f) => f.id === id)
  const NOW = '26 oct. 2026'
  const time = () => `${NOW} · ${new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}`
  function put(f) {
    const s = load(), cur = get(f.id) || {}
    const merged = { ...cur, ...f }
    if (s.added.some((x) => x.id === f.id)) s.added = s.added.map((x) => (x.id === f.id ? merged : x))
    else if (FILES.some((x) => x.id === f.id)) s.over[f.id] = merged
    else s.added.unshift(merged)
    store(s)
    return merged
  }
  const audit = (...a) => window.BNI_COMITE?.actions.logAction(...a)

  // ---------------------------------------------------------------- Calculs
  const sum = (arr, k = 'amount') => (arr || []).reduce((t, x) => t + (+x[k] || 0), 0)
  const gainOf = (g) => (+g.sale || 0) - (+g.cost || 0)
  function incomes(f) {
    const show = DECL[f.decl].show
    const lines = []
    if (show.includes('salaries')) f.salaries.forEach((x) => lines.push({ label: x.label, amount: +x.amount || 0, kind: 'Revenus d’activité' }))
    if (show.includes('mobile')) f.mobile.forEach((x) => lines.push({ label: x.label, amount: +x.amount || 0, kind: 'Revenus mobiliers' }))
    if (show.includes('gains')) f.gains.forEach((g) => lines.push({ label: g.label, amount: gainOf(g), kind: 'Plus-value de cession' }))
    return lines
  }
  function taxOn(base, p = params()) {
    let lower = 0, tax = 0
    const detail = p.brackets.map((b) => {
      const slice = Math.max(0, Math.min(base, b.upTo) - lower)
      const amount = slice * b.rate / 100
      const row = { from: lower, to: b.upTo, rate: b.rate, slice, amount, status: b.status }
      tax += amount; lower = b.upTo
      return row
    })
    return { tax: Math.round(tax), detail }
  }
  function simulate(f, p = params(), opts = {}) {
    const lines = incomes(f).filter((l) => !(opts.withoutGains && l.kind === 'Plus-value de cession'))
    const total = lines.reduce((t, l) => t + l.amount, 0)
    // Frais professionnels et déductions familiales : mêmes règles que le simulateur CEA d'Amen Invest (ceaNetIncome)
    const x = { ...ceaInput(f), gross: total }, afterFees = ceaNetIncome(x, false), base = ceaNetIncome(x)
    const deductionLines = [
      { label: x.pro === 1 && !x.fees ? 'Abattement de 20 % (profession libérale sans frais déclarés)' : 'Frais professionnels (10 %, plafonnés à 2 000 DT)', amount: total - afterFees },
      { label: `Déductions pour situation familiale (${MARITAL[x.marital].toLowerCase()}, ${x.children} enfant${x.children > 1 ? 's' : ''})`, amount: afterFees - base, family: true },
    ].filter((d) => d.amount > 0)
    const { tax, detail } = taxOn(base, p)
    return {
      lines, total, deductionLines, deductions: total - base, base, tax, detail, validated: allValidated(p),
      hypotheses: [
        'Barème de l’impôt sur le revenu, frais professionnels et déductions familiales repris du simulateur public d’Amen Invest ; paramètres à valider par un expert fiscal.',
        'Hypothèse du simulateur : tous les revenus retenus (revenus d’activité, revenus mobiliers, plus-values) sont soumis au même barème ; leur régime réel est à vérifier.',
        'Frais professionnels et déductions familiales calculés sur le total des revenus retenus, comme dans le simulateur.',
      ],
    }
  }
  function wealth(f, p = params()) {
    const declared = sum(f.assets, 'value')
    const excluded = f.assets.filter((a) => a.excluded)
    const exclTotal = sum(excluded, 'value')
    const base = declared - exclTotal
    return { declared, retained: f.assets.filter((a) => !a.excluded), excluded, exclTotal, base, rate: p.wealth.rate, status: p.wealth.status, tax: Math.round(base * p.wealth.rate / 100) }
  }
  // ---------------------------------------------------------------- Simulateur CEA, repris du simulateur public d'Amen Invest
  // Source : https://www.ameninvest.com/espaces-clients/cea — logique reprise à l'identique du service du site :
  // frais professionnels, déductions familiales, barème en 8 tranches, minimum d'impôt de 45 %, gain plafonné à 40 000 DT.
  // Seul le plafond de versement (100 000 DT sur le site) est lu depuis les paramètres fiscaux de l'expert.
  const CEA_SOURCE = 'https://www.ameninvest.com/espaces-clients/cea'
  const MARITAL = ['Célibataire', 'Marié(e)', 'Divorcé(e)', 'Veuf(ve)']
  const PRO = ['Salarié(e)', 'Profession libérale']
  const CEA_BRACKETS = [[70000, 0.4], [50000, 0.38], [40000, 0.36], [30000, 0.33], [20000, 0.3], [10000, 0.25], [5000, 0.15]]
  function ceaNetIncome(x, family = true) {
    const g = +x.gross || 0
    let n = x.pro === 1 && !x.fees ? 0.8 * g : g - Math.min(2000, 0.1 * g)
    if (family && (x.marital === 1 || x.marital === 3 || (x.marital === 2 && x.children > 0))) n -= 300
    if (family) n -= 100 * Math.min(x.children, 4)
    return Math.max(n, 0)
  }
  function ceaTax(base) {
    let tax = 0, rest = base
    CEA_BRACKETS.forEach(([limit, rate]) => { const part = rest - limit; if (part > 0) { tax += part * rate; rest -= part } })
    return tax
  }
  function ceaSimulate(x, ceiling = 100000) {
    const amount = Math.min(ceiling, +x.amount || 0), net = ceaNetIncome(x)
    const tax = ceaTax(net), taxAfter = ceaTax(net - amount), minTax = 0.45 * tax
    // Placement optimal : versement au-delà duquel l'impôt ne baisse plus (il atteint le minimum d'impôt)
    let optimum = ceiling
    if (amount < ceiling) {
      const step = [[20748, 0.4, 70000], [13150, 0.38, 50000], [9552, 0.36, 40000], [6249, 0.33, 30000], [3250, 0.3, 20000], [750, 0.25, 10000]].find(([t]) => minTax > t)
      optimum = step ? (minTax - step[0]) / step[1] - net + step[2] : 0
    }
    optimum = Math.min(Math.abs(optimum), ceiling)
    const gainOpt = Math.min(tax - minTax, 40000)
    const gain = amount > optimum && optimum > 0 ? gainOpt : Math.min(tax - taxAfter, 40000)
    return { amount, optimum, ceiling, net, netAfter: net - amount, netOptimum: amount < ceiling ? net - optimum : net - amount, tax, taxAfter, minTax, gain, gainOpt }
  }
  // Données d'entrée du simulateur, déduites du dossier quand elles n'y sont pas saisies
  function ceaInput(f) {
    const c = f.cea || {}, sit = (f.situation || '').toLowerCase()
    return { amount: +c.contrib || 0, gross: c.income || (f.decl ? incomes(f).reduce((t, l) => t + l.amount, 0) : sum(f.salaries)),
      marital: c.marital ?? (/veu/.test(sit) ? 3 : /divor/.test(sit) ? 2 : /mari/.test(sit) ? 1 : 0),
      children: c.children ?? Math.min(4, +((sit.match(/(\d+)\s*enfant/) || [])[1] || 0)), pro: c.pro ?? 0, fees: !!c.fees }
  }
  function cea(f, p = params()) {
    const x = ceaInput(f), r = ceaSimulate(x, p.cea.amount)
    return { ...r, input: x, contrib: x.amount, retained: r.amount, excess: Math.max(0, x.amount - r.ceiling), room: Math.max(0, r.optimum - r.amount), status: p.cea.status }
  }
  // Contrôle de cohérence (étape 4)
  const DOCS = { salaires: 'Attestation de salaires', dividendes: 'Relevés de dividendes et de revenus mobiliers', avis_opere: 'Avis d’opéré des cessions de titres', releve_cea: 'Relevé annuel du CEA', residence: 'Attestation de résidence fiscale' }
  function checks(f) {
    const show = DECL[f.decl].show
    const missing = [], inconsistent = [], confirm = [], expected = []
    if (!f.first || !f.last) missing.push('Nom et prénom du client')
    if (!f.year) missing.push('Année fiscale')
    if (show.includes('situation') && !f.situation) missing.push('Situation personnelle')
    if (show.includes('country') && !f.country) missing.push('Pays de résidence')
    if (show.includes('salaries') && !f.salaries.length) missing.push('Revenus d’activité')
    f.gains.forEach((g) => { if (gainOf(g) < 0) inconsistent.push(`${g.label} : prix de cession inférieur au prix d’acquisition (moins-value) — traitement à vérifier`) })
    ;[...f.salaries, ...f.mobile].forEach((x) => { if (+x.amount < 0) inconsistent.push(`${x.label} : montant négatif`) })
    const c = cea(f)
    if (c.excess > 0) inconsistent.push(`Versements CEA (${fmtTND(c.contrib)}) supérieurs au plafond annuel de déduction (${fmtTND(c.ceiling)})`)
    if (!f.resident && f.residence === 'Tunisie') inconsistent.push('Statut non-résident incohérent avec une résidence fiscale en Tunisie')
    confirm.push(f.resident ? 'Résidence fiscale en Tunisie à confirmer pour l’année ' + f.year : `Résidence fiscale en ${f.country || '—'} à confirmer`)
    if (f.assets.some((a) => a.excluded)) confirm.push('Exclusions du patrimoine proposées par le conseiller : règle à confirmer par un expert')
    if (show.includes('salaries')) expected.push('salaires')
    if (show.includes('mobile') && f.mobile.length) expected.push('dividendes')
    if (show.includes('gains') && f.gains.length) expected.push('avis_opere')
    if (c.contrib > 0) expected.push('releve_cea')
    if (!f.resident) expected.push('residence')
    return { missing, inconsistent, confirm, expected: expected.map((k) => ({ key: k, label: DOCS[k], received: !!(f.docs || {})[k] })) }
  }
  // Recommandations d'avantages fiscaux : dispositifs dont le client bénéficie ou pourrait bénéficier
  function advantages(f, p = params()) {
    const c = cea(f, p), w = wealth(f, p), out = []
    if (c.contrib > 0) out.push({ title: 'Déduction des versements sur le compte d’épargne en actions (CEA)', data: `Versements ${f.year} : ${fmtTND(c.contrib)} ; montant déduit : ${fmtTND(c.retained)} ; revenu net imposable : ${fmtTND(c.net)} avant CEA, ${fmtTND(Math.max(0, c.netAfter))} après`,
      rule: `Sommes versées sur le CEA déductibles du revenu imposable de l’année, dans la limite de ${fmtTND(c.ceiling)} par an ; l’impôt ne peut descendre sous un minimum de 45 % de l’impôt dû`, gain: Math.round(c.gain), gainNote: `Impôt sur le revenu en moins (${fmtTND(c.gain / 12)} par mois) — simulateur CEA Amen Invest`,
      eligibility: `Personne physique salariée, exerçant une profession libérale ou pensionnée ; fonds bloqués pendant 5 ans (compte ouvert ${f.cea.opened ? 'le ' + new Date(f.cea.opened + 'T12:00:00').toLocaleDateString('fr-FR') : '— date à renseigner'})`,
      risks: 'Gain conditionné au maintien des fonds sur le compte pendant 5 ans ; montant à valider par un expert', sources: ['src-cea', 'src-params'] })
    const x = ceaInput(f), s = simulate(f, p), fam = s.deductionLines.find((d) => d.family)
    if (f.resident && fam) out.push({ title: 'Déductions pour situation familiale', data: `${MARITAL[x.marital]}, ${x.children ? x.children + ' enfant' + (x.children > 1 ? 's' : '') + ' à charge' : 'sans enfant à charge'} ; déduction de ${fmtTND(fam.amount)}`,
      rule: 'Déduction pour chef de famille (300 DT) et pour enfants à charge (100 DT par enfant, 4 au plus), selon le simulateur Amen Invest', gain: taxOn(s.base + fam.amount, p).tax - s.tax, gainNote: 'Impôt sur le revenu en moins — déjà déduit en section 03',
      eligibility: 'Composition du foyer et justificatifs (livret de famille, certificats de scolarité) à vérifier', risks: 'Déduction perdue si la situation familiale n’est pas justifiée', sources: ['src-cea', 'src-site'] })
    w.excluded.forEach((a) => out.push({ title: `Exclusion de « ${a.label} » de la base de l’impôt sur la fortune`, data: `Valeur déclarée : ${fmtTND(a.value)} ; motif : ${a.why}`,
      rule: 'Exonération proposée par le conseiller — règle à confirmer par un expert', gain: Math.round(a.value * w.rate / 100), gainNote: `Impôt sur la fortune en moins au taux de démonstration (${String(w.rate).replace('.', ',')} %)`, eligibility: 'Nature du bien et affectation à vérifier sur justificatifs', risks: 'Exclusion non appliquée si la règle n’est pas confirmée', sources: ['src-params', 'src-mail'] }))
    return out
  }
  // Recommandations d'optimisation fiscale : actions ou arbitrages, avec comparaison avant / après
  function optimisations(f, p = params()) {
    const s = simulate(f, p), c = cea(f, p), out = []
    if (f.resident && c.room >= 1 && c.tax > 0) out.push({ title: 'Porter le versement CEA au placement optimal', action: `Verser ${fmtTND(c.room)} supplémentaires sur le CEA au titre de ${f.year}${c.contrib ? '' : ' (ouverture d’un compte)'}, soit un placement optimal de ${fmtTND(c.optimum)}`,
      before: Math.round(c.tax - c.gain), after: Math.round(c.tax - c.gainOpt), beforeLabel: c.contrib ? `Versement actuel (${fmtTND(c.contrib)})` : 'Sans CEA', afterLabel: `Placement optimal (${fmtTND(c.optimum)})`,
      conditions: 'Capacité d’épargne du client ; fonds bloqués pendant 5 ans (achats et ventes possibles, revenus retirables à tout moment)', risks: 'Capital investi en bourse, donc exposé à une perte en capital ; impôt calculé avec le barème du simulateur CEA', sources: ['src-cea'] })
    if (c.optimum > 0 && c.retained > c.optimum + 1) out.push({ title: 'Limiter le versement CEA au placement optimal', action: `Au-delà de ${fmtTND(c.optimum)}, le versement n’apporte plus de gain fiscal : l’impôt a atteint son minimum (45 % de l’impôt dû)`, before: null, after: null,
      conditions: 'La part au-delà du placement optimal peut être investie hors CEA, sans blocage de 5 ans', risks: 'Arbitrage à apprécier selon les objectifs du client', sources: ['src-cea'] })
    if (c.excess > 0) out.push({ title: 'Étaler les versements CEA excédentaires', action: `Reporter ${fmtTND(c.excess)} de versements au-delà du plafond annuel sur l’exercice suivant`, before: null, after: null,
      conditions: 'Calendrier de versement à revoir avec le client', risks: 'La part au-delà du plafond n’est pas déductible', sources: ['src-cea'] })
    if (f.gains.length) { const alt = simulate(f, p, { withoutGains: true })
      out.push({ title: 'Étudier le calendrier de la cession de titres', action: 'Comparer une cession sur l’exercice en cours et un report de la cession', before: s.tax, after: alt.tax, beforeLabel: 'Cession en ' + f.year, afterLabel: 'Cession reportée',
        conditions: 'Dépend des objectifs du client, de l’évolution du cours et du régime applicable aux plus-values', risks: 'Le report expose le client à la variation du cours ; régime réel des plus-values à vérifier', sources: ['src-pv', 'src-params'] }) }
    return out
  }

  // ---------------------------------------------------------------- Résultats des simulateurs intégrés au rapport (lot 7)
  const SIMS = { declaration: ['Déclaration annuelle de revenus', 'conseil-declaration.html'], fortune: ['Impôt sur la fortune', 'conseil-fortune.html'], cea: ['Simulateur CEA', 'conseil-cea.html'] }
  const locked = (f) => ['en_attente_validation', 'valide'].includes(f.status)
  // Empreinte des données du dossier utilisées par chaque simulateur : permet de signaler un résultat périmé
  const fingerprint = (f, kind) => JSON.stringify(kind === 'cea' ? [f.year, ceaInput(f)] : kind === 'fortune' ? f.assets.map((a) => [a.label, a.value, !!a.excluded]) : [f.decl, f.year, incomes(f)])
  function snapshot(f, kind, extra, by, at) {
    const p = params()
    let data
    if (kind === 'cea') data = { ...cea(f, p), opened: f.cea.opened }
    if (kind === 'fortune') { const w = wealth(f, p); data = { ...w, form: extra || [...w.retained.map((a) => ({ label: a.label, value: a.value, ok: false })), ...w.excluded.map((a) => ({ label: `Exclusion proposée — ${a.label}`, value: -a.value, ok: false }))] } }
    if (kind === 'declaration') { const s = simulate(f, p), lines = extra || [...s.lines.map((l) => ({ label: `${l.kind} — ${l.label}`, value: l.amount, ok: false })), ...s.deductionLines.map((d) => ({ label: d.label, value: -d.amount, ok: false }))], base = lines.reduce((t, l) => t + (+l.value || 0), 0)
      data = { type: f.decl, year: f.year, lines, base, tax: taxOn(base, p).tax, dossierBase: s.base } }
    return { kind, at, by, fp: fingerprint(f, kind), data }
  }
  // Messages autour du bouton « Intégrer au rapport » des simulateurs
  function injectState(f, kind) {
    if (!f) return 'Choisissez un dossier client pour intégrer les résultats à son rapport.'
    if (locked(f)) return `Rapport ${f.status === 'valide' ? 'validé' : 'soumis à validation'} : il n’est plus modifiable. Choisissez un dossier dont le rapport est encore modifiable.`
    const x = sim(f, kind)
    return (x ? `Intégré le ${x.at}${x.stale ? ' — dossier modifié depuis' : ''}.` : 'Pas encore intégré.') + (f.reportAt ? ` <a href="conseil-rapport.html?id=${f.id}">Voir le rapport</a>` : ' Le rapport de ce dossier n’est pas encore généré : les résultats y figureront dès sa génération.')
  }
  const injectToast = (f) => (f.reportAt ? 'Résultats intégrés au rapport du dossier' : 'Résultats enregistrés dans le dossier ; ils figureront dans le rapport à sa génération')
  const fileLabel = (f) => `${f.first} ${f.last} (${f.ref})${locked(f) ? ' — rapport verrouillé' : ''}`
  const firstEditable = () => (all().find((f) => !locked(f) && f.reportAt) || all().find((f) => !locked(f)) || all()[0]).id
  function sim(f, kind) { const x = (f.sims || {})[kind]; return x ? { ...x, stale: x.fp !== fingerprint(f, kind) } : null }

  const actions = {
    // patch : données du dossier mises à jour par le simulateur ; extra : lignes du formulaire prérempli
    inject(id, kind, patch, extra, who) {
      const f = get(id); if (!f || locked(f)) return null
      const merged = { ...f, ...(patch || {}) }
      const r = put({ ...merged, sims: { ...(f.sims || {}), [kind]: snapshot(merged, kind, extra, who, time()) }, updated: NOW })
      audit(who, 'Résultat de simulateur intégré au rapport', 'Dossier fiscal', f.ref, '—', SIMS[kind][0], ''); return r
    },
    save(f, who) { const r = put({ ...f, updated: NOW }); return r },
    create(f, who) {
      const n = all().length + 1
      const r = put({ ...f, id: 'cli-' + Date.now().toString(36), ref: f.ref || `CLI-DEMO-${String(n).padStart(3, '0')}`, status: 'en_preparation', author: who, created: NOW, updated: NOW })
      audit(who, 'Création d’un dossier client fictif', 'Dossier fiscal', r.ref, '—', 'en_preparation', `${r.first} ${r.last}`); return r
    },
    simulate(id, who) { const f = get(id); const r = put({ ...f, status: ['en_preparation', 'simulation_effectuee'].includes(f.status) ? 'simulation_effectuee' : f.status, simulatedAt: NOW, updated: NOW }); audit(who, 'Simulation fiscale enregistrée', 'Dossier fiscal', f.ref, f.status, r.status, 'Barème du simulateur Amen Invest'); return r },
    report(id, who) { const f = get(id); const r = put({ ...f, status: 'rapport_genere', reportAt: NOW, updated: NOW, validatedBy: undefined, validatedAt: undefined }); audit(who, 'Rapport personnalisé généré', 'Dossier fiscal', f.ref, f.status, 'rapport_genere', ''); return r },
    submit(id, who) { const f = get(id); put({ ...f, status: 'en_attente_validation', submittedAt: time(), updated: NOW }); audit(who, 'Rapport soumis à validation', 'Dossier fiscal', f.ref, f.status, 'en_attente_validation', '') },
    validate(id, who, note) { const f = get(id); put({ ...f, status: 'valide', validatedBy: who, validatedAt: time(), validationNote: note, updated: NOW }); audit(who, 'Validation d’un rapport fiscal', 'Dossier fiscal', f.ref, f.status, 'valide', note || '') },
  }
  return { fmtTND, params, P_STATUS, DECL, STATUS, DOCS, SOURCES, SIMS, CEA_SOURCE, MARITAL, PRO, ceaSimulate, ceaInput, all, get, incomes, simulate, taxOn, wealth, cea, checks, advantages, optimisations, sim, locked, injectState, injectToast, fileLabel, firstEditable, gainOf, actions, sum }
})()
