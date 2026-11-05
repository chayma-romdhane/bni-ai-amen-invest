/* BNI-AI — données fictives et état simulé de l'espace comité des risques (lot 3).
   Requiert data-collab.js (nouveautés publiées, questions, experts).
   Les décisions prises pendant la démonstration sont gardées dans l'onglet (sessionStorage) et
   propagées : journal d'audit, historique des décisions, actualités et suivi du collaborateur. */
window.BNI_COMITE = (function () {
  const C = window.BNI_DATA
  const ME = { id: 'u-com-1', name: 'Nabil Gharbi' }
  const NOW = '26 oct. 2026'
  const DOC_STATUS = {
    detecte: ['Détecté', 'neutral'], en_analyse: ['En cours d’analyse', 'info'], en_attente_validation: ['En attente de validation', 'warn'],
    valide: ['Validé', 'info'], refuse: ['Refusé', 'risk'], integre: ['Intégré à la base', 'ok'],
  }

  // ---------------------------------------------------------------- Documents de la veille (hors nouveautés déjà publiées)
  const PIPELINE = [
    { id: 'nov-3', seed: true, title: 'Projet de mise à jour — Procédure interne LAB/FT', type: 'procedure', auth: 'ai', pub: '2026-10-10', detected: '2026-10-11', domain: 'conformite', lang: 'fr', status: 'en_attente_validation', ref: 'Réf. démo AI-PROC-LAB-2026',
      summary: 'Projet de mise à jour des contrôles internes LAB/FT, soumis au comité des risques avant intégration.',
      impact: 'Dispositif de vigilance et documentation des dossiers clients ; formation des conseillers.',
      changes: ['Ajout d’un contrôle documentaire à l’entrée en relation (illustratif)', 'Clarification des seuils d’alerte internes', 'Désignation d’un correspondant par agence'],
      similar: ['nov-d2', 'nov-d6'],
      previous: { ref: 'Réf. démo AI-PROC-LAB-2025', date: '2025-06-02', label: 'Version 2025 (intégrée)' },
      diff: [
        ['Art. 2 — Entrée en relation', 'Recueil des pièces d’identité et du justificatif de domicile.', 'Recueil des pièces d’identité, du justificatif de domicile et d’une déclaration d’origine des fonds.'],
        ['Art. 5 — Seuils d’alerte', 'Alerte au-delà d’un seuil fixé par la direction.', 'Alerte au-delà d’un seuil fixé par le comité des risques, revu chaque année.'],
        ['Art. 8 — Correspondant', '—', 'Chaque agence désigne un correspondant LAB/FT.'],
      ] },
    { id: 'nov-p3', title: 'Opérations de change liées aux placements à l’étranger — mise à jour', type: 'circulaire', auth: 'bct', pub: '2026-10-18', detected: '2026-10-20', domain: 'juridique', lang: 'fr', status: 'en_attente_validation', ref: 'Réf. démo BCT-2026-11',
      summary: 'Mise à jour illustrative de la circulaire sur les formalités de change liées aux placements, remplaçant la version de février 2026.',
      impact: 'Les réponses de l’assistant fondées sur la version de février devront être signalées comme fondées sur un texte remplacé.',
      changes: ['Nouveau formulaire déclaratif (illustratif)', 'Délai de déclaration précisé'],
      similar: ['nov-d3'],
      previous: { ref: 'Réf. démo BCT-2026-03', date: '2026-02-18', label: 'Version de février 2026 (intégrée)', newsId: 'nov-d3' },
      diff: [
        ['Art. 6 — Formalités', 'Déclaration sur papier libre auprès de l’intermédiaire agréé.', 'Déclaration au moyen du formulaire normalisé annexé.'],
        ['Art. 7 — Délai', 'Délai non précisé.', 'Déclaration dans les quinze jours suivant l’opération (illustratif).'],
      ] },
    { id: 'nov-4', seed: true, title: 'Publication d’informations boursières', type: 'avis', auth: 'bvmt', pub: '2026-10-05', detected: '2026-10-06', domain: 'marche_financier', lang: 'fr', status: 'en_attente_validation', ref: 'Réf. démo BVMT-AV-2026-31',
      summary: 'Avis illustratif relatif aux modalités de publication d’informations pour les émetteurs cotés.',
      impact: 'Veille informative pour les équipes conseil et intermédiation.', changes: ['Calendrier de publication précisé (illustratif)'], similar: ['nov-d4'], previous: null, diff: [] },
    { id: 'nov-p2', title: 'Échange automatique de renseignements fiscaux', type: 'note', auth: 'mf', pub: '2026-10-21', detected: '2026-10-22', domain: 'fiscalite', lang: 'fr', status: 'en_analyse', ref: 'Réf. démo MF-EAR-2026',
      summary: 'Note illustrative en cours d’analyse automatique (classification, recherche de versions antérieures).', impact: 'À déterminer après analyse.', changes: [], similar: [], previous: null, diff: [] },
    { id: 'nov-p1', title: 'Projet de règlement — gestion de portefeuilles pour compte de tiers', type: 'reglement', auth: 'cmf', pub: '2026-10-23', detected: '2026-10-24', domain: 'marche_financier', lang: 'fr', status: 'detecte', ref: 'Réf. démo CMF-PRJ-2026-07',
      summary: 'Document détecté par la veille simulée, pas encore analysé.', impact: '—', changes: [], similar: [], previous: null, diff: [] },
    { id: 'nov-5', seed: true, title: 'Document non pertinent pour Amen Invest', type: 'note', auth: 'leg', pub: '2026-07-01', detected: '2026-07-02', domain: 'juridique', lang: 'fr', status: 'refuse', ref: 'Réf. démo LEG-2026-210',
      summary: 'Document hors périmètre métier, refusé lors de l’examen du comité.', impact: 'Aucun.', changes: [], similar: [], previous: null, diff: [], refusal: 'Hors périmètre d’activité d’Amen Invest', decidedBy: 'Nabil Gharbi', decidedAt: '5 juil. 2026' },
  ]

  // ---------------------------------------------------------------- Demandes d'expertise (tous collaborateurs)
  const REQS = [
    { ref: 'EXP-0143', who: 'Amine Ben Salah', qid: 'q-cea-couple', question: 'Quel plafond CEA appliquer pour un couple marié ?', domain: 'fiscal', subdomain: 'fiscalite', score: 64, requested: 'u-exp-f-1', date: '22 oct. 2026 · 16:05', status: 'en_attente_comite', motif: 'Validation humaine recommandée', comment: 'Client marié : les deux époux envisagent chacun un CEA. Merci de confirmer l’application du plafond.' },
    { ref: 'EXP-0142', who: 'Sarra Trabelsi', seedId: 'exp-2', question: 'Le plafond CEA applicable dans notre scénario de démonstration est-il à jour ?', domain: 'fiscal', subdomain: 'fiscalite', score: 64, requested: 'u-exp-f-1', date: '22 oct. 2026 · 14:30', status: 'en_attente_comite', motif: 'Validation humaine recommandée', comment: '',
      answer: 'Le scénario de démonstration prévoit un plafond paramétrable ; sa mise à jour relève de la configuration des paramètres fiscaux.', sources: ['Paramètres fiscaux configurables — CEA (démo)'] },
    { ref: 'EXP-0139', who: 'Amine Ben Salah', qid: 'q-labft', seedId: 'exp-1', question: 'Quelle procédure interne appliquer en cas de suspicion LAB/FT sur un dossier client ?', domain: 'juridique', subdomain: 'conformite', score: 38, requested: 'u-exp-j-1', date: '19 oct. 2026 · 09:00', received: '20 oct. 2026', status: 'assignee', expertId: 'u-exp-j-1', motif: 'Score de fiabilité insuffisant / sujet sensible', comment: '' },
    // Demandes déjà approuvées alimentant les files des experts (lot 4)
    { ref: 'EXP-0141', who: 'Sarra Trabelsi', question: 'Quel traitement fiscal appliquer au rachat de parts d’OPCVM par un client résident ?', domain: 'fiscal', subdomain: 'fiscalite', score: 52, requested: 'u-exp-f-1', date: '21 oct. 2026 · 11:45', received: '22 oct. 2026', status: 'assignee', expertId: 'u-exp-f-1', motif: 'Validation humaine recommandée', comment: 'Rachat partiel prévu en fin d’année.',
      answer: 'Le corpus de démonstration ne traite des OPCVM que de façon générale ; la réponse est provisoire.', sources: ['Réf. démo JORT-2026-001 — Art. illustratif 4'] },
    { ref: 'EXP-0140', who: 'Sarra Trabelsi', question: 'Combien de temps conserver les enregistrements des ordres passés par téléphone ?', domain: 'juridique', subdomain: 'marche_financier', score: 47, requested: 'u-exp-j-1', date: '20 oct. 2026 · 15:20', received: '21 oct. 2026', status: 'en_cours', expertId: 'u-exp-j-1', motif: 'Score de fiabilité insuffisant', comment: '',
      answer: 'Le règlement illustratif sur la conservation des ordres est cité, sans précision sur les ordres téléphoniques.', sources: ['Réf. démo CMF-RG-2025-12 — Art. illustratif 9'],
      draft: { final: 'Les enregistrements des ordres téléphoniques suivent les règles de conservation des ordres prévues par le règlement illustratif…', reasoning: '', references: ['Réf. démo CMF-RG-2025-12 — Art. illustratif 9'], reservations: '', recommendations: '' } },
    { ref: 'EXP-0138', who: 'Sarra Trabelsi', question: 'Une plus-value réalisée sur un compte titres joint est-elle imposée au nom des deux titulaires ?', domain: 'fiscal', subdomain: 'fiscalite', score: 55, requested: 'u-exp-f-1', date: '17 oct. 2026 · 10:05', received: '18 oct. 2026', status: 'en_cours', expertId: 'u-exp-f-1', motif: 'Validation humaine recommandée', comment: '',
      answer: 'L’instruction illustrative sur les plus-values ne traite pas des comptes joints.', sources: ['Réf. démo MF-PV-2026 — Section illustrative 2'],
      draft: { final: '', reasoning: 'Vérifier la répartition entre titulaires prévue par la convention de compte.', references: ['Réf. démo MF-PV-2026 — Section illustrative 2'], reservations: '', recommendations: '' } },
    { ref: 'EXP-0137', who: 'Sarra Trabelsi', question: 'Faut-il une déclaration spécifique pour un client qui transfère ses titres vers un autre intermédiaire ?', domain: 'juridique', subdomain: 'marche_financier', score: 41, requested: 'u-exp-j-1', date: '15 oct. 2026 · 09:40', received: '16 oct. 2026', status: 'complements_demandes', expertId: 'u-exp-j-1', motif: 'Score de fiabilité insuffisant', comment: '',
      answer: null, sources: [], complement: 'Merci de préciser si le transfert concerne des titres cotés ou non cotés.' },
    { ref: 'EXP-0136', who: 'Sarra Trabelsi', question: 'Comment rédiger la clause de rémunération d’un mandat de gestion pour un client ?', domain: 'juridique', subdomain: 'juridique', score: 45, requested: 'u-exp-j-1', date: '14 oct. 2026 · 15:10', status: 'refusee', motif: 'Score de fiabilité insuffisant', comment: '', refusal: 'Rédaction contractuelle : à adresser au département juridique interne, hors périmètre des expertises BNI-AI.', decidedBy: 'Leila Mansouri', decidedAt: '15 oct. 2026 · 10:30' },
    { ref: 'EXP-0131', who: 'Amine Ben Salah', qid: 'q-kyc', question: 'Combien de temps conserver les pièces d’identification d’un client ?', domain: 'juridique', subdomain: 'procedures_internes', score: 22, requested: 'u-exp-j-1', date: '2 oct. 2026 · 10:20', received: '3 oct. 2026', answeredAt: '24 oct. 2026 · 16:40', status: 'reponse_apportee', expertId: 'u-exp-j-1', motif: 'Absence de source exploitable', comment: '' },
    { ref: 'EXP-0127', who: 'Amine Ben Salah', qid: 'q-div', question: 'Comment traiter les dividendes dans la déclaration annuelle d’un client ?', domain: 'fiscal', subdomain: 'fiscalite', score: 58, requested: 'u-exp-f-1', date: '5 oct. 2026 · 15:30', received: '6 oct. 2026', answeredAt: '12 oct. 2026 · 11:20', status: 'reponse_apportee', expertId: 'u-exp-f-1', motif: 'Validation humaine recommandée', comment: '' },
  ]

  // ---------------------------------------------------------------- Experts et comptes
  const EXPERTS = [
    { id: 'u-exp-j-1', name: 'Karim Jlassi', specialty: 'juridique', email: 'karim.juridique@experts.tn', status: 'actif', since: '1 mars 2025', done: 6 },
    { id: 'u-exp-f-1', name: 'Inès Bouaziz', specialty: 'fiscal', email: 'ines.fiscale@experts.tn', status: 'actif', since: '5 mars 2025', done: 4 },
  ]
  const ACCOUNTS = [
    { id: 'u-exp-pending', name: 'Hedi Chaabane', email: 'nouveau.expert@cabinet.tn', specialty: 'juridique', date: '20 oct. 2026', status: 'en_attente' },
    { id: 'acc-old-1', name: 'Mourad Ben Amor', email: 'm.benamor@cabinet-demo.tn', specialty: 'fiscal', date: '28 août 2026', status: 'refuse', reason: 'Spécialité déjà couverte pour la période de démonstration ; demande à renouveler.', decidedBy: 'Leila Mansouri', decidedAt: '2 sept. 2026' },
    { id: 'u-exp-f-1', name: 'Inès Bouaziz', email: 'ines.fiscale@experts.tn', specialty: 'fiscal', date: '3 mars 2025', status: 'actif', decidedBy: 'Nabil Gharbi', decidedAt: '5 mars 2025' },
    { id: 'u-exp-j-1', name: 'Karim Jlassi', email: 'karim.juridique@experts.tn', specialty: 'juridique', date: '27 févr. 2025', status: 'actif', decidedBy: 'Nabil Gharbi', decidedAt: '1 mars 2025' },
  ]

  // ---------------------------------------------------------------- Journal d'audit (du plus récent au plus ancien)
  // [date, utilisateur, action, type d'objet, identifiant, ancien statut, nouveau statut, commentaire, décision du comité ?]
  const AUDIT = [
    ['24 oct. 2026 · 16:40', 'Karim Jlassi', 'Réponse à une demande d’expertise', 'Expertise', 'EXP-0131', 'assignee', 'reponse_apportee', 'Réponse capitalisée', false],
    ['24 oct. 2026 · 09:12', 'Veille simulée', 'Détection d’une nouveauté', 'Document', 'nov-p1', '—', 'detecte', 'Source : cmf.tn', false],
    ['22 oct. 2026 · 16:05', 'Amine Ben Salah', 'Création demande d’expertise', 'Expertise', 'EXP-0143', '—', 'en_attente_comite', 'Expert demandé : Inès Bouaziz', false],
    ['22 oct. 2026 · 14:30', 'Sarra Trabelsi', 'Création demande d’expertise', 'Expertise', 'EXP-0142', '—', 'en_attente_comite', '', false],
    ['22 oct. 2026 · 08:40', 'Veille simulée', 'Analyse automatique lancée', 'Document', 'nov-p2', 'detecte', 'en_analyse', 'Classification simulée', false],
    ['22 oct. 2026 · 09:30', 'Leila Mansouri', 'Approbation demande d’expertise', 'Expertise', 'EXP-0141', 'en_attente_comite', 'assignee', 'Transmise à Inès Bouaziz', true],
    ['21 oct. 2026 · 17:10', 'Karim Jlassi', 'Enregistrement d’un brouillon', 'Expertise', 'EXP-0140', 'assignee', 'en_cours', '', false],
    ['21 oct. 2026 · 09:00', 'Nabil Gharbi', 'Approbation demande d’expertise', 'Expertise', 'EXP-0140', 'en_attente_comite', 'assignee', 'Transmise à Karim Jlassi', true],
    ['20 oct. 2026 · 11:00', 'Nabil Gharbi', 'Approbation demande d’expertise', 'Expertise', 'EXP-0139', 'en_attente_comite', 'assignee', 'Transmise à Karim Jlassi', true],
    ['20 oct. 2026 · 10:00', 'Hedi Chaabane', 'Demande de création compte expert', 'Compte', 'u-exp-pending', '—', 'en_attente', 'Spécialité juridique', false],
    ['19 oct. 2026 · 14:20', 'Inès Bouaziz', 'Enregistrement d’un brouillon', 'Expertise', 'EXP-0138', 'assignee', 'en_cours', '', false],
    ['18 oct. 2026 · 10:00', 'Nabil Gharbi', 'Approbation demande d’expertise', 'Expertise', 'EXP-0138', 'en_attente_comite', 'assignee', 'Transmise à Inès Bouaziz', true],
    ['17 oct. 2026 · 11:30', 'Karim Jlassi', 'Demande de complément d’information', 'Expertise', 'EXP-0137', 'assignee', 'complements_demandes', 'Titres cotés ou non cotés ?', false],
    ['16 oct. 2026 · 09:10', 'Leila Mansouri', 'Approbation demande d’expertise', 'Expertise', 'EXP-0137', 'en_attente_comite', 'assignee', 'Transmise à Karim Jlassi', true],
    ['15 oct. 2026 · 10:30', 'Leila Mansouri', 'Refus demande d’expertise', 'Expertise', 'EXP-0136', 'en_attente_comite', 'refusee', 'Rédaction contractuelle hors périmètre', true],
    ['12 oct. 2026 · 11:20', 'Inès Bouaziz', 'Réponse à une demande d’expertise', 'Expertise', 'EXP-0127', 'assignee', 'reponse_apportee', '', false],
    ['11 oct. 2026 · 09:00', 'Veille simulée', 'Détection d’une nouveauté', 'Document', 'nov-3', '—', 'en_attente_validation', 'Document interne soumis au comité', false],
    ['6 oct. 2026 · 10:00', 'Leila Mansouri', 'Approbation demande d’expertise', 'Expertise', 'EXP-0127', 'en_attente_comite', 'assignee', 'Transmise à Inès Bouaziz', true],
    ['3 oct. 2026 · 09:15', 'Nabil Gharbi', 'Approbation demande d’expertise', 'Expertise', 'EXP-0131', 'en_attente_comite', 'assignee', 'Transmise à Karim Jlassi', true],
    ['20 sept. 2026 · 14:00', 'Nabil Gharbi', 'Validation et intégration d’une nouveauté', 'Document', 'nov-1', 'en_attente_validation', 'integre', 'Intégration au corpus de démonstration', true],
    ['2 sept. 2026 · 16:00', 'Leila Mansouri', 'Refus compte expert', 'Compte', 'acc-old-1', 'en_attente', 'refuse', 'Spécialité déjà couverte', true],
    ['10 août 2026 · 11:00', 'Leila Mansouri', 'Validation et intégration d’une nouveauté', 'Document', 'nov-2', 'en_attente_validation', 'integre', '', true],
    ['5 juil. 2026 · 09:00', 'Nabil Gharbi', 'Refus d’une nouveauté', 'Document', 'nov-5', 'en_attente_validation', 'refuse', 'Hors périmètre d’activité d’Amen Invest', true],
  ]

  // ---------------------------------------------------------------- État simulé (onglet)
  const KEY = 'bni-maquette-comite'
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY)) || { docs: {}, reqs: {}, accounts: {}, audit: [] } } catch { return { docs: {}, reqs: {}, accounts: {}, audit: [] } } }
  const save = (s) => { try { sessionStorage.setItem(KEY, JSON.stringify(s)) } catch {} }
  const time = () => `${NOW} · ${new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}`

  function log(state, action, type, id, from, to, comment) {
    state.audit.unshift([time(), ME.name, action, type, id, from, to, comment || '', true])
  }
  const docs = () => { const s = load(); return PIPELINE.map((d) => ({ ...d, ...(s.docs[d.id] || {}) })) }
  const reqs = () => { const s = load(); return REQS.map((r) => ({ ...r, ...(s.reqs[r.ref] || {}) })) }
  const accounts = () => { const s = load(); return ACCOUNTS.map((a) => ({ ...a, ...(s.accounts[a.id] || {}) })) }
  const experts = () => {
    const extra = accounts().filter((a) => a.status === 'actif' && !EXPERTS.some((e) => e.id === a.id)).map((a) => ({ id: a.id, name: a.name, specialty: a.specialty, email: a.email, status: 'actif', since: a.decidedAt, done: 0, isNew: true }))
    return [...EXPERTS, ...extra].map((e) => ({ ...e, open: reqs().filter((r) => r.expertId === e.id && ['assignee', 'en_cours', 'complements_demandes'].includes(r.status)).length }))
  }
  const audit = () => [...load().audit, ...AUDIT]

  // Publication côté collaborateur (lue par data-collab.js)
  function publish(d) {
    try {
      const k = 'bni-maquette-published', list = JSON.parse(sessionStorage.getItem(k) || '[]')
      list.unshift({ id: d.id, title: d.title, type: d.type, auth: d.auth, pub: d.pub, effect: d.effect, domain: d.domain, lang: d.lang, status: 'integre', ref: d.ref, summary: d.summary, impact: d.impact, changes: d.changes, articles: (d.diff || []).map((x) => x[0]), consequences: [], validated: `Validé par ${ME.name} le ${NOW}` })
      sessionStorage.setItem(k, JSON.stringify(list))
    } catch {}
  }
  function syncCollab(ref, patch) {
    try {
      const k = 'bni-maquette-exp-status', m = JSON.parse(sessionStorage.getItem(k) || '{}')
      m[ref] = { ...(m[ref] || {}), ...patch }
      sessionStorage.setItem(k, JSON.stringify(m))
    } catch {}
  }

  const actions = {
    integrate(id, comment) {
      const s = load(), d = docs().find((x) => x.id === id)
      s.docs[id] = { status: 'integre', decidedBy: ME.name, decidedAt: NOW, comment }
      log(s, 'Validation et intégration d’une nouveauté', 'Document', id, d.status, 'valide', comment)
      log(s, 'Intégration à la base documentaire', 'Document', id, 'valide', 'integre', 'Disponible pour l’assistant (démonstration)')
      save(s); publish(d)
    },
    refuseDoc(id, reason) {
      const s = load(), d = docs().find((x) => x.id === id)
      s.docs[id] = { status: 'refuse', refusal: reason, decidedBy: ME.name, decidedAt: NOW }
      log(s, 'Refus d’une nouveauté', 'Document', id, d.status, 'refuse', reason); save(s)
    },
    askChanges(id, comment) {
      const s = load(), d = docs().find((x) => x.id === id)
      s.docs[id] = { status: 'en_analyse', changesAsked: comment, decidedBy: ME.name, decidedAt: NOW }
      log(s, 'Demande de modifications', 'Document', id, d.status, 'en_analyse', comment); save(s)
    },
    addDoc(d) {
      const s = load()
      s.docs[d.id] = d; PIPELINE.unshift(d)
      s.added = [d, ...(s.added || [])]
      s.audit.unshift([time(), ME.name, 'Ajout manuel de document', 'Document', d.id, '—', 'en_attente_validation', d.title, false]); save(s)
    },
    approve(ref, expertId) {
      const s = load(), r = reqs().find((x) => x.ref === ref), ex = experts().find((e) => e.id === expertId)
      s.reqs[ref] = { status: 'assignee', expertId, received: NOW, decidedBy: ME.name, decidedAt: time() }
      log(s, 'Approbation demande d’expertise', 'Expertise', ref, r.status, 'assignee', `Transmise à ${ex.name}`); save(s)
      syncCollab(ref, { status: 'assignee', expertId, step: [`Approuvée par le comité (${ME.name}), assignée à ${ex.name}`, time()] })
    },
    refuseReq(ref, reason) {
      const s = load(), r = reqs().find((x) => x.ref === ref)
      s.reqs[ref] = { status: 'refusee', refusal: reason, decidedBy: ME.name, decidedAt: time() }
      log(s, 'Refus demande d’expertise', 'Expertise', ref, r.status, 'refusee', reason); save(s)
      syncCollab(ref, { status: 'refusee', refusal: reason, step: [`Refusée par le comité (${ME.name})`, time()] })
    },
    reassign(ref, expertId) {
      const s = load(), r = reqs().find((x) => x.ref === ref), ex = experts().find((e) => e.id === expertId)
      s.reqs[ref] = { ...(s.reqs[ref] || {}), requested: expertId, ...(r.status === 'assignee' ? { expertId } : {}) }
      log(s, 'Réassignation expert', 'Expertise', ref, r.status, r.status, `Nouvel expert : ${ex.name}`); save(s)
      if (r.status === 'assignee') syncCollab(ref, { expertId, step: [`Réassignée à ${ex.name} par le comité`, time()] })
    },
    acceptAccount(id) {
      const s = load()
      s.accounts[id] = { status: 'actif', decidedBy: ME.name, decidedAt: NOW }
      log(s, 'Activation compte expert', 'Compte', id, 'en_attente', 'actif', 'Ajouté aux experts disponibles'); save(s)
    },
    refuseAccount(id, reason) {
      const s = load()
      s.accounts[id] = { status: 'refuse', reason, decidedBy: ME.name, decidedAt: NOW }
      log(s, 'Refus compte expert', 'Compte', id, 'en_attente', 'refuse', reason); save(s)
    },
    // Entrée d'audit générique (ex. : paramètres fiscaux)
    logAction(who, action, type, id, from, to, comment, decision = false) {
      const s = load(); s.audit.unshift([time(), who, action, type, id, from, to, comment || '', decision]); save(s)
    },
    // Actions de l'expert (lot 4) — mêmes statuts que useAppStore.expertAction
    expertSave(ref, who, draft) {
      const s = load(), r = reqs().find((x) => x.ref === ref)
      const to = r.status === 'assignee' ? 'en_cours' : r.status
      s.reqs[ref] = { ...(s.reqs[ref] || {}), status: to, draft }
      s.audit.unshift([time(), who, 'Enregistrement d’un brouillon', 'Expertise', ref, r.status, to, '', false]); save(s)
      if (to !== r.status) syncCollab(ref, { status: to, step: ['Prise en charge par l’expert (brouillon en cours)', time()] })
    },
    expertSend(ref, who, answer) {
      const s = load(), r = reqs().find((x) => x.ref === ref)
      s.reqs[ref] = { ...(s.reqs[ref] || {}), status: 'reponse_apportee', expertAnswer: answer, answeredAt: time(), capitalized: true, draft: null }
      s.audit.unshift([time(), who, 'Réponse à une demande d’expertise', 'Expertise', ref, r.status, 'reponse_apportee', 'Réponse capitalisée comme retour d’expérience', false]); save(s)
      syncCollab(ref, { status: 'reponse_apportee', expert: answer, step: ['Réponse de l’expert', time()] })
    },
    expertComplement(ref, who, message) {
      const s = load(), r = reqs().find((x) => x.ref === ref)
      s.reqs[ref] = { ...(s.reqs[ref] || {}), status: 'complements_demandes', complement: message }
      s.audit.unshift([time(), who, 'Demande de complément d’information', 'Expertise', ref, r.status, 'complements_demandes', message, false]); save(s)
      syncCollab(ref, { status: 'complements_demandes', complement: message, step: ['Complément d’information demandé par l’expert', time()] })
    },
    expertClassify(ref, who, reason) {
      const s = load(), r = reqs().find((x) => x.ref === ref)
      s.reqs[ref] = { ...(s.reqs[ref] || {}), status: 'classee', classReason: reason }
      s.audit.unshift([time(), who, 'Question classée', 'Expertise', ref, r.status, 'classee', reason, false]); save(s)
      syncCollab(ref, { status: 'classee', step: [`Question classée par l’expert : ${reason}`, time()] })
    },
    reset() { try { ['bni-maquette-comite', 'bni-maquette-published', 'bni-maquette-exp-status'].forEach((k) => sessionStorage.removeItem(k)) } catch {} },
  }
  // Documents ajoutés manuellement pendant la session
  ;(load().added || []).forEach((d) => { if (!PIPELINE.some((p) => p.id === d.id)) PIPELINE.unshift(d) })

  const STATUS_LABELS = { ...Object.fromEntries(Object.entries(DOC_STATUS).map(([k, v]) => [k, v[0]])), ...Object.fromEntries(Object.entries(C.EXP_STATUS).map(([k, v]) => [k, v[0]])), en_attente: 'En attente', actif: 'Actif', refuse: 'Refusé', a_verifier: 'À vérifier', modifie: 'Modifié — à valider', '—': '—' }
  const pill = (map, key) => { const [l, t] = map[key] || [key, 'neutral']; return `<span class="pill pill--${t}">${l}</span>` }
  const counts = () => ({
    toReview: docs().filter((d) => d.status === 'en_attente_validation').length,
    toIntegrate: C.NEWS.filter((n) => n.status === 'valide').length + docs().filter((d) => d.status === 'valide').length,
    reqs: reqs().filter((r) => r.status === 'en_attente_comite').length,
    accounts: accounts().filter((a) => a.status === 'en_attente').length,
    experts: experts().length,
    decisions: audit().filter((a) => a[8]).length,
  })

  // Compteurs de la barre latérale, recalculés après chaque décision
  function refreshNav() {
    const c = counts()
    ;[['comite-nouveautes.html', c.toReview], ['comite-expertises.html', c.reqs], ['comite-comptes-experts.html', c.accounts]].forEach(([href, n]) => {
      const a = document.querySelector(`.nav a[href="${href}"]`)
      if (!a) return
      let el = a.querySelector('.count')
      if (!n) return el?.remove()
      if (!el) { a.insertAdjacentHTML('beforeend', '<span class="count"></span>'); el = a.querySelector('.count') }
      el.textContent = n
    })
  }
  refreshNav()

  return { ME, NOW, DOC_STATUS, STATUS_LABELS, docs, reqs, accounts, experts, audit, actions, pill, counts, refreshNav }
})()
