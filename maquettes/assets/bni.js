/* BNI-AI — comportements communs des maquettes (structure, navigation, menus, modales).
   Usage : <body data-role="collaborateur" data-page="dashboard"> puis <main class="content">…</main> */
(function () {
  // ---------------------------------------------------------------- Icônes
  const ICONS = {
    home: '<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-5v-6h-4v6H5a1 1 0 0 1-1-1z"/>',
    chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
    history: '<path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.5"/><path d="M4 4v4.5h4.5M12 8v4l3 2"/>',
    news: '<path d="M5 4h11v16H6a2 2 0 0 1-2-2V5a1 1 0 0 1 1-1z"/><path d="M16 8h3a1 1 0 0 1 1 1v9a2 2 0 0 1-2 2h-2M8 8h5M8 11.5h5M8 15h3"/>',
    letter: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 15.5h7M9 8.5h2"/>',
    bank: '<path d="M4 20h16M6 20V10M10 20V10M14 20V10M18 20V10M3 10l9-6 9 6z"/>',
    expert: '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
    users: '<circle cx="9" cy="8.5" r="3"/><path d="M3.5 19c.6-3 2.7-4.6 5.5-4.6s4.9 1.6 5.5 4.6"/><path d="M15.5 5.8a3 3 0 0 1 0 5.4M17 14.6c2 .5 3.2 2 3.6 4.4"/>',
    useradd: '<circle cx="10" cy="8.5" r="3.5"/><path d="M3.5 19.5c.8-3.4 3.3-5 6.5-5 1.4 0 2.6.3 3.6.9M18 13v6M15 16h6"/>',
    user: '<circle cx="12" cy="9" r="3.5"/><path d="M5.5 19.5c1-2.8 3.5-4.3 6.5-4.3s5.5 1.5 6.5 4.3"/><circle cx="12" cy="12" r="9"/>',
    logout: '<path d="M14 4h4a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-4M10 16l4-4-4-4M14 12H4"/>',
    search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    bell: '<path d="M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
    close: '<path d="m6 6 12 12M18 6 6 18"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    chev: '<path d="m9 6 6 6-6 6"/>',
    down: '<path d="m6 9 6 6 6-6"/>',
    check: '<circle cx="12" cy="12" r="9"/><path d="m8.5 12.2 2.3 2.3 4.7-4.8"/>',
    alert: '<path d="M12 4 3 20h18z"/><path d="M12 10v4.5M12 17.2v.1"/>',
    forward: '<circle cx="12" cy="12" r="9"/><path d="M9 12h6M12.5 9.5 15 12l-2.5 2.5"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/>',
    calc: '<rect x="5" y="3" width="14" height="18" rx="1.5"/><path d="M8 7h8M8.5 11h.1M12 11h.1M15.5 11h.1M8.5 14.5h.1M12 14.5h.1M15.5 14.5h.1M8.5 18h.1M12 18h.1M15.5 18h.1"/>',
    folder: '<path d="M3 6.5a1.5 1.5 0 0 1 1.5-1.5H9l2 2.5h8.5A1.5 1.5 0 0 1 21 9v9.5a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z"/>',
    report: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 17v-3M12 17v-6M15 17v-4"/>',
    gem: '<path d="M6 4h12l3 5-9 11L3 9z"/><path d="M3 9h18M9 4l3 16M15 4l-3 16"/>',
    piggy: '<path d="M5 11a7 6 0 0 1 12-3h2v3l2 1v3h-2a7 6 0 0 1-3 3v2h-3v-1.5h-2V20H8v-2.5A6 6 0 0 1 5 11z"/><path d="M15 11h.1"/>',
    inbox: '<path d="M4 13 6.5 5h11L20 13v6H4z"/><path d="M4 13h5l1 2h4l1-2h5"/>',
    shield: '<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6z"/><path d="m9 12 2 2 4-4"/>',
    list: '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.1M4.5 12h.1M4.5 18h.1"/>',
    db: '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
    radar: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12 18 6"/>',
    gavel: '<path d="m13 4 7 7M10 7l7 7M11.5 5.5l7 7-3 3-7-7zM9 13l-5 5 2 2 5-5"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21M5.6 5.6l1.8 1.8M16.6 16.6l1.8 1.8M5.6 18.4l1.8-1.8M16.6 7.4l1.8-1.8"/>',
    ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    eyeoff: '<path d="M4 4l16 16M10.6 6A9.9 9.9 0 0 1 12 5.5c6 0 9.5 6.5 9.5 6.5a16 16 0 0 1-3 3.8M6.6 7.6C4 9.3 2.5 12 2.5 12S6 18.5 12 18.5c1.5 0 2.9-.4 4.1-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
    upload: '<path d="M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
    file: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/>',
    send: '<path d="M4 12 20 4l-6 16-3-7z"/><path d="m11 13 9-9"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    filter: '<path d="M4 5h16l-6 7.5V19l-4 1.5v-8z"/>',
    print: '<path d="M7 9V4h10v5M7 17H5a1 1 0 0 1-1-1v-6a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-2"/><path d="M7 14h10v6H7z"/>',
    copy: '<rect x="8" y="8" width="12" height="12" rx="1.5"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
    archive: '<path d="M4 5h16v4H4zM5.5 9v10h13V9M10 13h4"/>',
    edit: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  }
  const sprite = Object.entries(ICONS).map(([k, v]) => `<symbol id="i-${k}" viewBox="0 0 24 24">${v}</symbol>`).join('')
  document.body.insertAdjacentHTML('afterbegin', `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${sprite}</defs></svg>`)
  const ico = (n, cls = '') => `<svg class="i ${cls}" aria-hidden="true"><use href="#i-${n}"/></svg>`
  window.BNI = { ico }

  // ---------------------------------------------------------------- Rôles et navigation
  // Pages déjà maquettées ; les autres liens indiquent leur lot.
  const READY = new Set(['collab-tableau-de-bord.html', 'index.html', 'connexion.html', 'inscription.html', 'profil.html',
    'collab-assistant.html', 'collab-historique.html', 'collab-actualites.html', 'collab-actualite-detail.html', 'collab-expertises.html',
    'comite-tableau-de-bord.html', 'comite-veille.html', 'comite-nouveautes.html', 'comite-base-documentaire.html', 'comite-ajout-document.html',
    'comite-expertises.html', 'comite-comptes-experts.html', 'comite-experts.html', 'comite-decisions.html', 'comite-audit.html',
    'expert-tableau-de-bord.html', 'expert-questions.html', 'expert-question.html', 'expert-historique.html', 'expert-parametres-fiscaux.html',
    'lettres.html', 'lettre-assistant.html', 'lettre-apercu.html',
    'conseil-dossiers.html', 'conseil-dossier.html', 'conseil-rapport.html', 'conseil-declaration.html', 'conseil-fortune.html', 'conseil-cea.html'])

  // Comptes de démonstration (repris de src/data/seed.ts) — mot de passe démo : Demo2026!
  const DEMO_PASSWORD = 'Demo2026!'
  const DEMO_USERS = [
    { role: 'collaborateur', first: 'Amine', last: 'Ben Salah', email: 'amine.bensalah@ameninvest.com.tn', matricule: 'AI-1001', department: 'Conseil patrimonial', status: 'actif', created: '10 janv. 2025' },
    { role: 'comite', first: 'Nabil', last: 'Gharbi', email: 'nabil.gharbi@ameninvest.com.tn', matricule: 'AI-2001', department: 'Comité des risques', status: 'actif', created: '1 nov. 2024' },
    { role: 'expert_juridique', first: 'Karim', last: 'Jlassi', email: 'karim.juridique@experts.tn', specialty: 'Juridique', status: 'actif', created: '1 mars 2025' },
    { role: 'expert_fiscal', first: 'Inès', last: 'Bouaziz', email: 'ines.fiscale@experts.tn', specialty: 'Fiscale', status: 'actif', created: '5 mars 2025' },
    { id: 'u-exp-pending', role: 'expert_juridique', first: 'Hedi', last: 'Chaabane', email: 'nouveau.expert@cabinet.tn', specialty: 'Juridique', status: 'en_attente', created: '20 oct. 2026', demoHidden: true },
  ]
  // Espace d'accueil par rôle (redirection après connexion)
  const HOME = {
    collaborateur: { href: 'collab-tableau-de-bord.html', lot: 0 },
    comite: { href: 'comite-tableau-de-bord.html', lot: 3 },
    expert_juridique: { href: 'expert-tableau-de-bord.html', lot: 4 },
    expert_fiscal: { href: 'expert-tableau-de-bord.html', lot: 4 },
  }
  // Session simulée : sessionStorage, ou localStorage si « Se souvenir de moi »
  const SESSION_KEY = 'bni-maquette-session'
  const session = {
    get() {
      try { return JSON.parse(sessionStorage.getItem(SESSION_KEY) || localStorage.getItem(SESSION_KEY) || 'null') } catch { return null }
    },
    set(role, remember) {
      try {
        const v = JSON.stringify({ role, remember: !!remember })
        session.clear()
        ;(remember ? localStorage : sessionStorage).setItem(SESSION_KEY, v)
      } catch { /* stockage indisponible : la maquette reste utilisable */ }
    },
    clear() {
      try { sessionStorage.removeItem(SESSION_KEY); localStorage.removeItem(SESSION_KEY) } catch { /* idem */ }
    },
  }
  Object.assign(window.BNI, { DEMO_USERS, DEMO_PASSWORD, HOME, session, ready: (href) => READY.has(href) })

  // Page dont le rôle dépend du compte connecté (ex. profil) : ?role=… puis session, sinon collaborateur
  if (document.body.dataset.role === 'auto') {
    // data-roles : rôles autorisés sur la page ; data-role-default : rôle utilisé sinon
    const allowed = (document.body.dataset.roles || '').split(' ').filter(Boolean)
    const ok = (r) => HOME[r] && (!allowed.length || allowed.includes(r))
    const param = new URLSearchParams(location.search).get('role'), sess = session.get()?.role
    document.body.dataset.role = ok(param) ? param : ok(sess) ? sess : document.body.dataset.roleDefault || 'collaborateur'
  }
  const USERS = {
    collaborateur: { name: 'Amine Ben Salah', initials: 'AB', role: 'Collaborateur', unit: 'Conseil patrimonial' },
    comite: { name: 'Nabil Gharbi', initials: 'NG', role: 'Comité des risques', unit: 'Membre du comité' },
    expert_juridique: { name: 'Karim Jlassi', initials: 'KJ', role: 'Expert juridique', unit: 'Expert externe' },
    expert_fiscal: { name: 'Inès Bouaziz', initials: 'IB', role: 'Expert fiscal', unit: 'Expert externe' },
  }
  const CONSEIL = {
    label: 'Conseil patrimonial et fiscal', module: true,
    items: [
      ['dossiers', 'Rapports personnalisés', 'report', 'conseil-dossiers.html', 6],
      ['declaration', 'Déclaration annuelle', 'file', 'conseil-declaration.html', 6],
      ['fortune', 'Impôt sur la fortune', 'gem', 'conseil-fortune.html', 6],
      ['cea', 'Simulateur CEA', 'piggy', 'conseil-cea.html', 6],
      ['lettres', 'Lettres patrimoniales', 'letter', 'lettres.html', 5],
    ],
  }
  const NAV = {
    collaborateur: [
      { items: [['dashboard', 'Tableau de bord', 'home', 'collab-tableau-de-bord.html', 0]] },
      { label: 'Recherche réglementaire', items: [
        ['assistant', 'Assistant réglementaire', 'chat', 'collab-assistant.html', 2],
        ['historique', 'Historique de mes questions', 'history', 'collab-historique.html', 2],
        ['actualites', 'Actualités réglementaires', 'news', 'collab-actualites.html', 2],
      ] },
      { label: 'Suivi', items: [['expertises', 'Mes demandes d’expertise', 'expert', 'collab-expertises.html', 2, 2]] },
      CONSEIL,
    ],
    comite: [
      { items: [['dashboard', 'Tableau de bord', 'home', 'comite-tableau-de-bord.html', 3]] },
      { label: 'Documentation', items: [
        ['veille', 'Veille réglementaire', 'radar', 'comite-veille.html', 3],
        ['nouveautes', 'Nouveautés à valider', 'inbox', 'comite-nouveautes.html', 3, 2],
        ['base', 'Base documentaire', 'db', 'comite-base-documentaire.html', 3],
      ] },
      { label: 'Expertise', items: [
        ['expertises', 'Demandes d’expertise', 'expert', 'comite-expertises.html', 3, 1],
        ['comptes', 'Comptes experts', 'useradd', 'comite-comptes-experts.html', 3, 1],
        ['experts', 'Gestion des experts', 'users', 'comite-experts.html', 3],
      ] },
      { label: 'Traçabilité', items: [
        ['decisions', 'Historique des décisions', 'gavel', 'comite-decisions.html', 3],
        ['audit', 'Journal d’audit', 'shield', 'comite-audit.html', 3],
      ] },
      { label: 'Conseil patrimonial et fiscal', module: true, items: [
        ['lettres', 'Lettres patrimoniales', 'letter', 'lettres.html?role=comite', 5],
        ['dossiers', 'Rapports personnalisés', 'report', 'conseil-dossiers.html?role=comite', 6],
      ] },
    ],
    expert_juridique: [
      { items: [['dashboard', 'Tableau de bord', 'home', 'expert-tableau-de-bord.html', 4]] },
      { label: 'Expertise', items: [
        ['questions', 'Questions assignées', 'inbox', 'expert-questions.html', 4],
        ['historique', 'Historique de mes réponses', 'history', 'expert-historique.html', 4],
      ] },
    ],
    expert_fiscal: [
      { items: [['dashboard', 'Tableau de bord', 'home', 'expert-tableau-de-bord.html', 4]] },
      { label: 'Expertise', items: [
        ['questions', 'Questions assignées', 'inbox', 'expert-questions.html', 4],
        ['historique', 'Historique de mes réponses', 'history', 'expert-historique.html', 4],
      ] },
      { label: 'Conseil patrimonial et fiscal', module: true, items: [
        ['dossiers', 'Rapports à valider', 'report', 'conseil-dossiers.html?role=expert_fiscal', 6],
        ['parametres', 'Paramètres fiscaux', 'settings', 'expert-parametres-fiscaux.html', 4],
      ] },
    ],
  }
  // [titre, résumé, non lue, détail, date, lien] — données fictives (voir donnees-fictives.md)
  // Lot 2 : une notification avec lien est marquée lue (mémorisé dans l’onglet) puis ouvre l’élément concerné.
  const READ_KEY = 'bni-maquette-notifs-lues'
  const readSet = () => { try { return new Set(JSON.parse(sessionStorage.getItem(READ_KEY) || '[]')) } catch { return new Set() } }
  const markRead = (k) => { try { const r = readSet(); r.add(k); sessionStorage.setItem(READ_KEY, JSON.stringify([...r])) } catch {} }
  const NOTIFS = {
    collaborateur: [
      ['Réponse d’expert reçue', 'Karim Jlassi a répondu à EXP-0131.', true,
        'Votre demande « Durée de conservation des pièces d’identification client » a reçu une réponse de l’expert juridique, avec 3 sources citées.', '24 oct. 2026 · 16:40', 'collab-expertises.html?id=EXP-0131'],
      ['Demande approuvée', 'EXP-0139 transmise à Karim Jlassi.', true,
        'Le comité des risques a approuvé votre demande « Procédure interne en cas de suspicion LAB/FT » et l’a assignée à l’expert juridique.', '20 oct. 2026 · 11:00', 'collab-expertises.html?id=EXP-0139'],
      ['Nouveauté publiée', 'Circulaire CMF — reporting des intermédiaires.', false,
        'La nouveauté a été validée par le comité des risques et intégrée au corpus de démonstration.', '20 sept. 2026 · 14:00', 'collab-actualite-detail.html?id=nov-1'],
    ],
    comite: [
      ['Nouvelle demande d’expertise', 'EXP-0143 — Amine Ben Salah.', true,
        'Question « Plafond CEA applicable pour un couple marié », fiabilité simulée 64 %, domaine fiscal.', '22 oct. 2026 · 16:05', 'comite-expertises.html?ref=EXP-0143'],
      ['Compte expert en attente', 'Hedi Chaabane — spécialité juridique.', true,
        'Demande de création de compte expert en attente de décision du comité.', '20 oct. 2026 · 10:00', 'comite-comptes-experts.html'],
      ['Lettre à valider', 'T3 2026 — Clientèle privée (Sarra Trabelsi).', true,
        'Lettre trimestrielle soumise à la validation du comité des risques.', '23 oct. 2026 · 10:40', 'lettre-apercu.html?id=let-4&role=comite'],
    ],
    expert_juridique: [['Nouvelle question assignée', 'EXP-0139 approuvée par le comité.', true,
      'Question d’Amine Ben Salah sur la procédure interne LAB/FT, fiabilité simulée 38 %.', '20 oct. 2026 · 11:00', 'expert-question.html?ref=EXP-0139']],
    expert_fiscal: [['Nouvelle question assignée', 'EXP-0141 approuvée par le comité.', true,
      'Question de Sarra Trabelsi sur le rachat de parts d’OPCVM, fiabilité simulée 52 %.', '22 oct. 2026 · 09:30', 'expert-question.html?ref=EXP-0141'],
      ['Rapport à valider', 'Dossier CLI-DEMO-001 — Mohamed Karray.', true,
      'Rapport fiscal de démonstration soumis à votre validation.', '23 oct. 2026 · 10:15', 'conseil-rapport.html?id=cli-1&role=expert_fiscal']],
  }

  const body = document.body
  const role = body.dataset.role
  // Page commune à plusieurs rôles : data-page-comite="veille", data-page-expert-fiscal="…" (sinon data-page)
  const page = (role && body.dataset['page' + role.replace(/(^|_)(\w)/g, (m, s, c) => c.toUpperCase())]) || body.dataset.page
  const app = document.querySelector('.app')

  if (app && role && NAV[role]) {
    const u = USERS[role]
    const link = ([key, label, icon, href, lot, count]) => {
      const ready = READY.has(href.split('?')[0])
      const current = key === page ? ' aria-current="page"' : ''
      const attrs = ready ? `href="${href}"` : `href="#" data-soon="${lot}"`
      return `<a ${attrs}${current}>${ico(icon)}<span>${label}</span>${count ? `<span class="count">${count}</span>` : ''}</a>`
    }
    const groups = NAV[role].map((g) => `
      <div class="${g.label ? 'nav__group' : ''}${g.module ? ' nav__group--module' : ''}">
        ${g.label ? `<p class="nav__label">${g.label}</p>` : ''}
        ${g.items.map(link).join('')}
      </div>`).join('')
    const main = document.querySelector('.main')
    app.insertAdjacentHTML('afterbegin', `
      <aside class="side" id="side" aria-label="Navigation principale">
        <div class="side__brand">
          <img src="../public/logo-amen-dark.png" alt="Amen Invest" />
          <p class="side__product"><b>BNI-AI</b> · Bibliothèque normative intelligente</p>
          <span class="side__role">Espace ${u.role.toLowerCase()}</span>
        </div>
        <nav class="nav">${groups}</nav>
        <div class="side__foot">
          <div class="corpus"><i aria-hidden="true"></i><div><strong>Corpus de démonstration à jour</strong>Dernière intégration le 15 oct. 2026</div></div>
        </div>
      </aside>`)
    const read = readSet()
    const notifs = (NOTIFS[role] || []).map((n, i) => { const c = n.slice(); c[2] = n[2] && !read.has(role + ':' + i); return c })
    const unread = notifs.filter((n) => n[2]).length
    main.insertAdjacentHTML('afterbegin', `
      <header class="top">
        <button class="iconbtn top__menu" data-action="menu" aria-label="Ouvrir le menu" aria-controls="side" aria-expanded="false">${ico('menu')}</button>
        <a class="logo-light" href="index.html" aria-label="Amen Invest — sommaire des maquettes"><img src="../public/logo-amen-couleur.jpg" alt="Amen Invest" /></a>
        <label class="search">${ico('search')}<input type="search" placeholder="Rechercher dans BNI-AI…" aria-label="Recherche globale" /><kbd>Ctrl</kbd><kbd>K</kbd></label>
        <span class="proto-tag">Prototype · données fictives</span>
        <div class="top__spacer"></div>
        <div style="position:relative">
          <button class="iconbtn" data-toggle="pop-notifs" aria-expanded="false" aria-label="Notifications, ${unread} non lues">${ico('bell')}${unread ? `<span class="dot">${unread}</span>` : ''}</button>
          <div class="popover" id="pop-notifs" hidden style="width:320px">
            <p class="eyebrow" style="margin:6px 10px 4px">Notifications</p>
            ${notifs.map(([t, m, un, d, date, link], i) => `
              <button type="button" class="notif${un ? ' is-unread' : ''}" data-notif="${i}" data-key="${role}:${i}"${link && READY.has(link.split('?')[0]) ? ` data-href="${link}"` : ''} aria-expanded="false" aria-controls="notif-d-${i}">
                <b>${t}${un ? '<span class="sr-only"> (non lue)</span>' : ''}</b><span>${m}</span>
                <span class="notif__detail" id="notif-d-${i}" hidden>${d}<small>${date}</small></span>
              </button>`).join('')}
          </div>
        </div>
        <div style="position:relative">
          <button class="me" data-toggle="pop-me" aria-expanded="false" aria-haspopup="menu">
            <span class="avatar">${u.initials}</span>
            <div><p>${u.name}</p><small>${u.role} · ${u.unit}</small></div>
          </button>
          <div class="popover" id="pop-me" hidden role="menu">
            <a href="profil.html?role=${role}" role="menuitem">${ico('user')}${role.startsWith('expert') ? 'Profil et spécialité' : 'Profil et paramètres'}</a>
            <hr />
            <a href="connexion.html" data-logout role="menuitem">${ico('logout')}Se déconnecter</a>
          </div>
        </div>
      </header>`)
    if (body.dataset.module) {
      document.querySelector('.top').insertAdjacentHTML('afterend',
        `<div class="module-band">${ico('bank')}<span><b>Conseil patrimonial et fiscal</b> · module BNI-AI — dossiers et clients fictifs</span></div>`)
    }
  }

  // ---------------------------------------------------------------- Interactions
  let toastTimer
  function toast(msg) {
    document.querySelector('.toast')?.remove()
    body.insertAdjacentHTML('beforeend', `<div class="toast" role="status">${ico('check')}<span>${msg}</span></div>`)
    clearTimeout(toastTimer)
    toastTimer = setTimeout(() => document.querySelector('.toast')?.remove(), 3200)
  }
  window.BNI.toast = toast

  function closePopovers(except) {
    document.querySelectorAll('.popover').forEach((p) => {
      if (p.id !== except) {
        p.hidden = true
        document.querySelector(`[data-toggle="${p.id}"]`)?.setAttribute('aria-expanded', 'false')
      }
    })
  }
  function setMenu(open) {
    const side = document.getElementById('side')
    if (!side) return
    side.classList.toggle('is-open', open)
    document.querySelector('[data-action="menu"]')?.setAttribute('aria-expanded', String(open))
    document.querySelector('.side-overlay')?.remove()
    if (open) {
      body.insertAdjacentHTML('beforeend', '<div class="side-overlay" data-action="menu-close"></div>')
    }
  }
  // Notifications : le clic marque comme consultée et affiche le détail (pas de navigation au lot 0)
  function openNotif(btn) {
    markRead(btn.dataset.key)
    if (btn.dataset.href) return (location.href = btn.dataset.href)
    const detail = document.getElementById(btn.getAttribute('aria-controls'))
    const open = detail.hidden
    detail.hidden = !open
    btn.setAttribute('aria-expanded', String(open))
    if (btn.classList.contains('is-unread')) {
      btn.classList.remove('is-unread')
      btn.querySelector('b .sr-only')?.remove()
      const bell = document.querySelector('[data-toggle="pop-notifs"]')
      const left = document.querySelectorAll('#pop-notifs .notif.is-unread').length
      const dot = bell.querySelector('.dot')
      if (left) dot.textContent = left
      else dot?.remove()
      bell.setAttribute('aria-label', left ? `Notifications, ${left} non lue${left > 1 ? 's' : ''}` : 'Notifications, aucune non lue')
    }
  }

  // Modales : fermeture par ×, Annuler, Échap ou clic sur le fond.
  // Si des champs ont été modifiés, on demande confirmation au lieu de perdre la saisie.
  // Le focus revient à l'élément qui a ouvert la modale.
  let lastOpener = null
  const fields = (el) => [...el.querySelectorAll('input, textarea, select')].filter((f) => !f.closest('.modal__guard'))
  const isDirty = (el) => fields(el).some((f) =>
    f.type === 'checkbox' || f.type === 'radio' ? f.checked !== f.defaultChecked
      : f.tagName === 'SELECT' ? [...f.options].some((o) => o.selected !== o.defaultSelected)
        : f.value !== f.defaultValue)
  const resetFields = (el) => fields(el).forEach((f) => {
    if (f.type === 'checkbox' || f.type === 'radio') f.checked = f.defaultChecked
    else if (f.tagName === 'SELECT') [...f.options].forEach((o) => (o.selected = o.defaultSelected))
    else f.value = f.defaultValue
  })
  function openModal(id) {
    const tpl = document.getElementById(id)
    if (!tpl) return
    lastOpener = document.activeElement
    tpl.hidden = false
    tpl.querySelector('input, textarea, select, button')?.focus()
  }
  function closeModal(el) {
    el.querySelector('.modal__guard')?.remove()
    resetFields(el)
    el.hidden = true
    if (lastOpener && document.contains(lastOpener)) lastOpener.focus()
    lastOpener = null
  }
  function requestDismiss(el) {
    if (!isDirty(el)) return closeModal(el)
    if (el.querySelector('.modal__guard')) return el.querySelector('[data-guard="keep"]').focus()
    el.querySelector('.modal__foot, .drawer__body').insertAdjacentHTML('beforebegin', `
      <div class="modal__guard notice notice--warn" role="alert">${ico('alert')}
        <div><b>Des informations ont été saisies.</b> Elles seront perdues si vous fermez cette fenêtre.
          <div class="btn-row" style="margin-top:10px">
            <button type="button" class="btn btn--ghost btn--sm" data-guard="keep">Continuer la saisie</button>
            <button type="button" class="btn btn--danger btn--sm" data-guard="discard">Fermer sans enregistrer</button>
          </div>
        </div>
      </div>`)
    el.querySelector('[data-guard="keep"]').focus()
  }
  const openModals = () => document.querySelectorAll('.overlay:not([hidden]), .drawer-wrap:not([hidden])')
  Object.assign(window.BNI, { openModal, closeModal })

  // Rôle reçu dans l'adresse (?role=…) : transmis aux liens internes au moment du clic
  const roleParam = new URLSearchParams(location.search).get('role')
  document.addEventListener('click', (e) => {
    const link = e.target.closest('a[href]')
    const href = link?.getAttribute('href') || ''
    if (roleParam && /^[a-z0-9-]+\.html/.test(href) && !/role=/.test(href) && !/^(index|connexion|inscription)\.html/.test(href)) {
      link.setAttribute('href', href + (href.includes('?') ? '&' : '?') + 'role=' + roleParam)
    }
  })
  document.addEventListener('click', (e) => {
    if (e.target.matches('.overlay')) return requestDismiss(e.target)
    const t = e.target.closest('[role="menuitem"], [data-toggle], [data-action], [data-soon], [data-logout], [data-open], [data-close], [data-submit], [data-guard], [data-notif], [data-toast], .tabs button, .seg button, .chips button')
    if (!t) {
      if (!e.target.closest('.popover')) closePopovers()
      return
    }
    // Choisir un élément d'un menu (utilisateur ou navigation mobile) referme ce menu
    const inMenu = t.closest('.popover[role="menu"]')
    const inSide = t.closest('#side')
    if (inMenu) closePopovers()
    if (inSide) setMenu(false)
    if (t.dataset.logout !== undefined) session.clear()
    if (t.dataset.soon !== undefined) {
      e.preventDefault()
      const lot = t.dataset.soon
      toast(lot && lot !== '0' ? `Maquette prévue au lot ${lot}.` : 'Maquette à venir.')
      return
    }
    if (t.dataset.notif !== undefined) return openNotif(t)
    if (t.dataset.guard) {
      const m = t.closest('.overlay, .drawer-wrap')
      if (t.dataset.guard === 'discard') return closeModal(m)
      m.querySelector('.modal__guard').remove()
      return (fields(m)[0] || m.querySelector('button'))?.focus()
    }
    if (t.dataset.submit !== undefined) {
      closeModal(t.closest('.overlay, .drawer-wrap'))
      if (t.dataset.toast) toast(t.dataset.toast)
      return
    }
    if (t.dataset.toggle) {
      const p = document.getElementById(t.dataset.toggle)
      const open = p.hidden
      closePopovers(p.id)
      p.hidden = !open
      t.setAttribute('aria-expanded', String(open))
      return
    }
    if (t.dataset.action === 'menu') return setMenu(true)
    if (t.dataset.action === 'menu-close') return setMenu(false)
    if (t.dataset.open) { e.preventDefault(); return openModal(t.dataset.open) }
    if (t.dataset.close !== undefined) return requestDismiss(t.closest('.overlay, .drawer-wrap'))
    if (t.dataset.toast) { e.preventDefault(); return toast(t.dataset.toast) }
    const group = t.parentElement
    if (group.matches('.tabs')) {
      group.querySelectorAll('button').forEach((b) => b.setAttribute('aria-selected', String(b === t)))
      const target = t.dataset.panel
      if (target) document.querySelectorAll(`[data-tabgroup="${group.dataset.group}"]`).forEach((p) => (p.hidden = p.dataset.tab !== target))
      return
    }
    if (group.matches('.seg, .chips')) {
      group.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b === t)))
      group.dispatchEvent(new CustomEvent('change', { detail: t.dataset.value }))
    }
  })
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const modals = openModals()
      if (modals.length) return modals.forEach(requestDismiss)
      closePopovers()
      setMenu(false)
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      const s = document.querySelector('.search input')
      if (s) { e.preventDefault(); s.focus() }
    }
  })
})()
