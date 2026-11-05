/* BNI-AI — données fictives de l'espace collaborateur (lot 2).
   Tout est inventé pour la démonstration : aucun texte, référence, article ou extrait n'est officiel.
   Les liens « source officielle » mènent à la page d'accueil de l'autorité, jamais à un document réel.
   Correspondance avec src/data/seed.ts : voir maquettes/donnees-fictives.md. */
window.BNI_DATA = (function () {
  const CORPUS_DATE = '15 oct. 2026'

  const AUTH = {
    jort: { name: 'JORT — Imprimerie officielle', url: 'https://www.iort.gov.tn', host: 'iort.gov.tn' },
    leg: { name: 'Legislation.tn', url: 'https://www.legislation.tn', host: 'legislation.tn' },
    cmf: { name: 'Conseil du Marché Financier', url: 'https://www.cmf.tn', host: 'cmf.tn' },
    bvmt: { name: 'Bourse de Tunis', url: 'https://www.bvmt.com.tn', host: 'bvmt.com.tn' },
    mf: { name: 'Ministère des Finances', url: 'https://www.finances.gov.tn', host: 'finances.gov.tn' },
    ctaf: { name: 'CTAF', url: 'https://www.ctaf.gov.tn', host: 'ctaf.gov.tn' },
    bct: { name: 'Banque centrale de Tunisie', url: 'https://www.bct.gov.tn', host: 'bct.gov.tn' },
    ai: { name: 'Amen Invest — Procédures internes', url: null, host: null },
  }
  const DOMAINS = { juridique: 'Juridique', fiscalite: 'Fiscalité', marche_financier: 'Marché financier', conformite: 'Conformité et LAB/FT', procedures_internes: 'Procédures internes' }
  const TYPES = { loi: 'Loi', decret: 'Décret', circulaire: 'Circulaire', reglement: 'Règlement', instruction: 'Instruction', avis: 'Avis', procedure: 'Procédure', note: 'Note' }
  const NEWS_STATUS = { valide: 'Validé', integre: 'Intégré à la base' }

  // ---------------------------------------------------------------- Nouveautés validées (vue collaborateur)
  // « Récentes » = publiées ces 6 derniers mois (depuis le 26 avr. 2026) : nov-1, nov-2, nov-6.
  const NEWS = [
    { id: 'nov-1', seed: true, title: 'Obligations de reporting des intermédiaires en Bourse', type: 'circulaire', auth: 'cmf', pub: '2026-09-15', effect: '2026-10-01', domain: 'marche_financier', lang: 'fr', status: 'integre', ref: 'Réf. démo CMF-2026-09',
      summary: 'Précise la périodicité et le format des états à transmettre au régulateur, ainsi que les délais applicables aux opérations pour compte de tiers.',
      impact: 'Revue des procédures internes de conformité et des délais de transmission des états réglementaires.',
      changes: ['Renforcement de la fréquence de reporting (illustratif)', 'Clarification des formats de transmission'],
      articles: ['Art. illustratif 12 — Reporting périodique', 'Art. illustratif 18 — Délais de transmission'],
      consequences: ['Revue des procédures internes Amen Invest', 'Adaptation des contrôles de conformité', 'Information des équipes d’intermédiation'],
      validated: 'Validé par Nabil Gharbi le 20 sept. 2026' },
    { id: 'nov-2', seed: true, title: 'Fiscalité des plus-values de cession de titres cotés', type: 'instruction', auth: 'mf', pub: '2026-08-01', domain: 'fiscalite', lang: 'fr', status: 'integre', ref: 'Réf. démo MF-PV-2026',
      summary: 'Rappelle les modalités de détermination de la base imposable et les cas d’exonération applicables aux personnes physiques résidentes.',
      impact: 'À prendre en compte dans les simulations patrimoniales et les lettres d’information clients.',
      changes: ['Précisions sur les modalités de calcul (illustratif)'],
      articles: ['Section illustrative 2 — Modalités de calcul'],
      consequences: ['Mise à jour des simulations du module Conseil fiscal', 'Rubrique à prévoir dans la prochaine lettre patrimoniale'],
      validated: 'Validé par Leila Mansouri le 10 août 2026' },
    { id: 'nov-6', seed: true, title: 'منشور توضيحي — واجبات الوسطاء في البورصة', titleFr: 'Devoirs des intermédiaires en Bourse envers leur clientèle', type: 'circulaire', auth: 'cmf', pub: '2026-06-20', domain: 'marche_financier', lang: 'ar', status: 'integre', ref: 'Réf. démo CMF-2026-06-AR',
      summary: 'وثيقة تجريبية بالعربية لأغراض العرض التوضيحي فقط، وليست منشوراً رسمياً.',
      summaryFr: 'Circulaire en langue arabe relative aux devoirs des intermédiaires en Bourse envers leur clientèle.',
      impact: 'Démontre la prise en charge des sources en arabe dans le corpus.',
      changes: ['Rappel du devoir d’information du client (illustratif)'],
      articles: ['الفصل التوضيحي 3 — واجب الإعلام'],
      consequences: ['Sensibilisation des conseillers à la documentation des échanges clients'],
      validated: 'Validé par Leila Mansouri le 25 juin 2026' },
    { id: 'nov-d7', title: 'Retenue à la source sur les dividendes — rappel des modalités', type: 'note', auth: 'mf', pub: '2026-02-05', domain: 'fiscalite', lang: 'fr', status: 'integre', ref: 'Réf. démo MF-DIV-2026',
      summary: 'Note illustrative rappelant les modalités déclaratives des revenus de capitaux mobiliers soumis à retenue à la source.',
      impact: 'Utile pour la préparation des déclarations annuelles des clients.', changes: ['Rappel des pièces justificatives (illustratif)'], articles: ['Point illustratif 3 — Justificatifs'], consequences: ['Liste de justificatifs du module Déclaration'], validated: 'Validé par Nabil Gharbi le 12 févr. 2026' },
    { id: 'nov-d1', title: 'Dispositions relatives aux revenus de capitaux mobiliers', type: 'loi', auth: 'jort', pub: '2026-01-02', effect: '2026-01-01', domain: 'fiscalite', lang: 'fr', status: 'integre', ref: 'Réf. démo JORT-2026-001',
      summary: 'Texte illustratif regroupant des dispositions fiscales applicables aux revenus de capitaux mobiliers.',
      impact: 'Paramètres fiscaux du prototype à faire vérifier par un expert fiscal.', changes: ['Mise à jour illustrative de dispositions existantes'], articles: ['Art. illustratif 4'], consequences: ['Revue des paramètres fiscaux configurables'], validated: 'Validé par Nabil Gharbi le 9 janv. 2026' },
    { id: 'nov-d2', title: 'Lignes directrices — déclaration d’opérations suspectes', type: 'instruction', auth: 'ctaf', pub: '2026-03-10', domain: 'conformite', lang: 'fr', status: 'integre', ref: 'Réf. démo CTAF-LD-2026',
      summary: 'Lignes directrices illustratives sur la détection et la déclaration des opérations suspectes par les intermédiaires.',
      impact: 'Sujet sensible : les réponses de l’assistant sur ce thème ne sont jamais présentées comme confirmées.', changes: ['Exemples d’indicateurs d’alerte (illustratif)'], articles: ['Chapitre illustratif II'], consequences: ['Mise à jour de la procédure interne LAB/FT'], validated: 'Validé par Leila Mansouri le 18 mars 2026' },
    { id: 'nov-d9', title: 'تعليمات توضيحية — العناية الواجبة تجاه الحرفاء', titleFr: 'Vigilance à l’égard de la clientèle', type: 'instruction', auth: 'ctaf', pub: '2026-01-25', domain: 'conformite', lang: 'ar', status: 'integre', ref: 'Réf. démo CTAF-2026-AR',
      summary: 'وثيقة تجريبية بالعربية حول واجب العناية تجاه الحرفاء، لأغراض العرض فقط.', summaryFr: 'Instruction illustrative en arabe sur la vigilance à l’égard de la clientèle.',
      impact: 'Source en arabe utilisée par l’assistant.', changes: ['Rappel des mesures de vigilance (illustratif)'], articles: ['الفصل التوضيحي 5'], consequences: ['Contrôle documentaire des dossiers clients'], validated: 'Validé par Nabil Gharbi le 3 févr. 2026' },
    { id: 'nov-d4', title: 'Calendrier des séances de cotation', type: 'avis', auth: 'bvmt', pub: '2026-04-02', domain: 'marche_financier', lang: 'fr', status: 'valide', ref: 'Réf. démo BVMT-AV-2026-14',
      summary: 'Avis illustratif fixant le calendrier des séances de cotation et les jours de fermeture.',
      impact: 'Information des équipes d’intermédiation ; intégration au corpus en cours.', changes: ['Ajout de jours de fermeture (illustratif)'], articles: [], consequences: ['Mise à jour du calendrier interne'], validated: 'Validé par Leila Mansouri le 6 avr. 2026' },
    { id: 'nov-d6', title: 'Procédure interne — ouverture de compte et connaissance client', type: 'procedure', auth: 'ai', pub: '2026-03-30', domain: 'procedures_internes', lang: 'fr', status: 'integre', ref: 'Réf. démo AI-PROC-KYC-03',
      summary: 'Procédure interne illustrative décrivant les étapes d’ouverture de compte et les pièces d’identification à recueillir.',
      impact: 'Document interne de référence pour les conseillers.', changes: ['Liste de pièces mise à jour (illustratif)'], articles: ['Étape illustrative 2 — Pièces à recueillir'], consequences: ['Formation des nouveaux conseillers'], validated: 'Validé par Nabil Gharbi le 2 avr. 2026' },
    { id: 'nov-d3', title: 'Opérations de change liées aux placements à l’étranger', type: 'circulaire', auth: 'bct', pub: '2026-02-18', domain: 'juridique', lang: 'fr', status: 'integre', ref: 'Réf. démo BCT-2026-03',
      summary: 'Circulaire illustrative précisant les formalités applicables aux opérations de change liées aux placements.',
      impact: 'À considérer pour les clients disposant d’avoirs à l’étranger.', changes: ['Formalités déclaratives (illustratif)'], articles: ['Art. illustratif 6'], consequences: ['Vérification des dossiers concernés'], validated: 'Validé par Leila Mansouri le 25 févr. 2026' },
    { id: 'nov-d8', title: 'Conservation des enregistrements des ordres de bourse', type: 'reglement', auth: 'cmf', pub: '2025-12-12', domain: 'marche_financier', lang: 'fr', status: 'integre', ref: 'Réf. démo CMF-RG-2025-12',
      summary: 'Règlement illustratif relatif à la conservation et à la traçabilité des ordres transmis par les clients.',
      impact: 'Durées de conservation à refléter dans les procédures internes.', changes: ['Précisions sur la traçabilité (illustratif)'], articles: ['Art. illustratif 9'], consequences: ['Revue de l’archivage des ordres'], validated: 'Validé par Nabil Gharbi le 20 déc. 2025' },
    { id: 'nov-d5', title: 'Conservation des documents commerciaux', type: 'decret', auth: 'leg', pub: '2025-11-20', domain: 'juridique', lang: 'fr', status: 'integre', ref: 'Réf. démo LEG-2025-447',
      summary: 'Décret illustratif relatif aux modalités de conservation des documents commerciaux et comptables.',
      impact: 'Référence pour les durées d’archivage internes.', changes: ['Supports électroniques admis (illustratif)'], articles: ['Art. illustratif 2'], consequences: ['Politique d’archivage à vérifier'], validated: 'Validé par Leila Mansouri le 1 déc. 2025' },
  ]

  // ---------------------------------------------------------------- Experts
  const EXPERTS = [
    { id: 'u-exp-j-1', name: 'Karim Jlassi', domain: 'juridique', status: 'actif' },
    { id: 'u-exp-f-1', name: 'Inès Bouaziz', domain: 'fiscal', status: 'actif' },
    { id: 'u-exp-pending', name: 'Hedi Chaabane', domain: 'juridique', status: 'en_attente' },
  ]

  // ---------------------------------------------------------------- Sources utilisées par l'assistant
  const src = (newsId, passage, excerpt, extra = {}) => {
    const n = NEWS.find((x) => x.id === newsId)
    return { newsId, ref: n.ref, title: n.titleFr || n.title, titleOriginal: n.titleFr ? n.title : null, passage, excerpt, date: n.pub, lang: n.lang, auth: n.auth, textStatus: 'En vigueur', version: 'Version intégrée au corpus', ...extra }
  }

  // ---------------------------------------------------------------- Questions d'Amine (14) et réponses simulées
  // cat 1 = réponse confirmée (≥ 80 %) · cat 2 = validation nécessaire (50–80 %) · cat 3 = à soumettre à un expert (< 50 % ou sans source)
  const QUESTIONS = [
    { id: 'q-cmf', date: '2026-10-21', q: 'Quel est le délai de transmission des états trimestriels au CMF ?', domain: 'marche_financier', lang: 'fr', score: 86, cat: 1,
      answer: { synthetic: 'Selon la circulaire de démonstration intégrée au corpus, les états trimestriels sont transmis dans un délai fixé à l’article illustratif 18, à compter de la clôture du trimestre.',
        detailed: 'Le texte distingue les états périodiques et les déclarations ponctuelles. La date d’effet indiquée dans le document de démonstration est le 1er octobre 2026.',
        reservations: 'Délai illustratif : vérifier le texte officiel publié par le CMF avant toute application.',
        sources: [src('nov-1', 'Art. illustratif 18 — Délais de transmission', 'Les états périodiques sont transmis dans les délais fixés au présent article, à compter de la clôture de la période concernée. (extrait fictif)')] } },
    { id: 'q-labft', date: '2026-10-19', q: 'Quelle procédure interne appliquer en cas de suspicion LAB/FT sur un dossier client ?', domain: 'conformite', lang: 'fr', score: 38, cat: 3, sensitive: true, request: 'EXP-0139',
      answer: { synthetic: null, detailed: 'Le sujet est sensible (lutte contre le blanchiment et le financement du terrorisme) et le corpus de démonstration ne contient qu’un projet de procédure non encore validé. Aucune réponse spéculative n’est présentée.',
        sources: [src('nov-d2', 'Chapitre illustratif II', 'Les intermédiaires mettent en place des procédures internes de détection… (extrait fictif)')] } },
    { id: 'q-cea-couple', date: '2026-10-19', q: 'Quel plafond CEA appliquer pour un couple marié ?', domain: 'fiscalite', lang: 'fr', score: 64, cat: 2, request: 'EXP-0143',
      answer: { synthetic: 'Le scénario de démonstration prévoit un plafond de versement CEA paramétrable, mais aucune source intégrée ne précise son application à un couple marié.',
        detailed: 'Le paramètre du prototype est défini par personne dans le simulateur. Son application à un foyer reste à confirmer par un expert fiscal.',
        reservations: 'Réponse provisoire : une validation humaine est recommandée.',
        sources: [src('nov-d1', 'Art. illustratif 4', 'Les versements effectués sur un compte épargne en actions sont retenus dans la limite d’un plafond… (extrait fictif)')] } },
    { id: 'q-pv', date: '2026-10-18', q: 'Quels textes encadrent la fiscalité des plus-values de cession de titres cotés ?', domain: 'fiscalite', lang: 'fr', score: 92, cat: 1,
      answer: { synthetic: 'Deux documents intégrés au corpus de démonstration traitent du sujet : l’instruction illustrative du Ministère des Finances (MF-PV-2026) et le texte illustratif sur les revenus de capitaux mobiliers (JORT-2026-001).',
        detailed: 'L’instruction rappelle les modalités de détermination de la base imposable pour les personnes physiques résidentes ; le second texte regroupe les dispositions applicables aux revenus de capitaux mobiliers.',
        reservations: 'Score de fiabilité simulé. Ne constitue ni un avis fiscal certifié ni une citation officielle.',
        sources: [
          src('nov-2', 'Section illustrative 2 — Modalités de calcul', 'La plus-value imposable est déterminée par différence entre le prix de cession et le prix d’acquisition… (extrait fictif)'),
          src('nov-d1', 'Art. illustratif 4', 'Les dispositions du présent article s’appliquent aux revenus de capitaux mobiliers… (extrait fictif)'),
        ] } },
    { id: 'q-fr-ar', date: '2026-10-16', q: 'Quels sont les devoirs d’un intermédiaire en Bourse envers ses clients ?', domain: 'marche_financier', lang: 'fr', score: 84, cat: 1,
      answer: { synthetic: 'La circulaire de démonstration du CMF, rédigée en arabe, rappelle notamment le devoir d’information du client et l’adéquation des services proposés.',
        detailed: 'La source originale est en arabe : l’extrait est affiché dans sa langue, accompagné d’un résumé en français pour information.',
        reservations: 'Résumé fourni à titre indicatif ; seul le texte original fait foi.',
        sources: [src('nov-6', 'الفصل التوضيحي 3 — واجب الإعلام', 'يلتزم الوسيط بإعلام حريفه بصفة واضحة… (مقتطف تجريبي)', { translation: 'L’intermédiaire informe son client de manière claire… (traduction indicative d’un extrait fictif)' })] } },
    { id: 'q-ar', date: '2026-10-15', q: 'ما هي واجبات الوسطاء في البورصة تجاه الحرفاء؟', domain: 'marche_financier', lang: 'ar', score: 88, cat: 1,
      answer: { synthetic: 'وفقاً للوثائق التجريبية المدمجة في المدونة، يحدد المنشور التوضيحي واجبات الوسطاء في البورصة تجاه حرفائهم، ولا سيما واجب الإعلام وملاءمة الخدمات المقترحة.',
        detailed: 'هذه إجابة تجريبية مبنية على وثيقة توضيحية، ولا تمثل مرجعاً قانونياً رسمياً.',
        reservations: 'درجة الموثوقية محاكاة لأغراض العرض فقط.',
        sources: [src('nov-6', 'الفصل التوضيحي 3 — واجب الإعلام', 'يلتزم الوسيط بإعلام حريفه بصفة واضحة… (مقتطف تجريبي)')] } },
    { id: 'q-cea-consult', date: '2026-10-12', q: 'Existe-t-il une consultation validée sur le plafond du CEA ?', domain: 'fiscalite', lang: 'fr', score: 61, cat: 2, superseded: true,
      answer: { synthetic: 'Une réponse d’expert antérieure traite du CEA, mais elle s’appuie sur une version du texte qui a depuis été remplacée.',
        detailed: 'Parce qu’une des sources est une version remplacée, la réponse ne peut pas être présentée comme confirmée, même si le sujet est couvert.',
        reservations: 'Texte remplacé détecté : validation par un expert fiscal recommandée.',
        sources: [
          src('nov-d1', 'Art. illustratif 4', 'Les versements effectués sur un compte épargne en actions sont retenus dans la limite d’un plafond… (extrait fictif)'),
          { newsId: null, ref: 'Réf. démo JORT-2024-118', title: 'Ancienne version — dispositions relatives au CEA', passage: 'Art. illustratif 4 (version 2024)', excerpt: 'Version antérieure du texte, conservée pour l’historique. (extrait fictif)', date: '2024-01-03', lang: 'fr', auth: 'jort', textStatus: 'Remplacé', version: 'Version 2024, remplacée le 1 janv. 2026' },
        ] } },
    { id: 'q-reporting', date: '2026-10-10', q: 'Quelle est la périodicité du reporting des intermédiaires ?', domain: 'marche_financier', lang: 'fr', score: 90, cat: 1, generic: 'nov-1' },
    { id: 'q-effet', date: '2026-10-08', q: 'À partir de quelle date s’applique la circulaire sur le reporting ?', domain: 'marche_financier', lang: 'fr', score: 91, cat: 1, generic: 'nov-1' },
    { id: 'q-base', date: '2026-10-06', q: 'Comment est déterminée la base imposable d’une plus-value pour un résident ?', domain: 'fiscalite', lang: 'fr', score: 85, cat: 1, generic: 'nov-2' },
    { id: 'q-div', date: '2026-10-05', q: 'Comment traiter les dividendes dans la déclaration annuelle d’un client ?', domain: 'fiscalite', lang: 'fr', score: 58, cat: 2, request: 'EXP-0127',
      answer: { synthetic: 'La note illustrative sur la retenue à la source décrit les justificatifs à réunir, mais ne couvre pas tous les cas de figure de la déclaration annuelle.',
        detailed: 'Le traitement dépend de la situation du client ; la réponse a été transmise à un expert fiscal.', reservations: 'Réponse provisoire.',
        sources: [src('nov-d7', 'Point illustratif 3 — Justificatifs', 'Les revenus ayant supporté la retenue à la source sont justifiés par… (extrait fictif)')] } },
    { id: 'q-exo', date: '2026-10-03', q: 'Quelles sont les conditions générales d’exonération des plus-values ?', domain: 'fiscalite', lang: 'fr', score: 82, cat: 1, generic: 'nov-2' },
    { id: 'q-kyc', date: '2026-10-02', q: 'Combien de temps conserver les pièces d’identification d’un client ?', domain: 'procedures_internes', lang: 'fr', score: 22, cat: 3, noSource: true, request: 'EXP-0131',
      answer: { synthetic: null, detailed: 'Aucune source vérifiée du corpus de démonstration ne traite de la durée de conservation des pièces d’identification. La procédure d’ouverture de compte liste les pièces à recueillir, sans fixer de durée.', sources: [] } },
    { id: 'q-format', date: '2026-10-01', q: 'Sous quel format transmettre les états de reporting ?', domain: 'marche_financier', lang: 'fr', score: 87, cat: 1, generic: 'nov-1' },
  ]
  // Réponse générique (questions sans scénario détaillé) construite à partir de la nouveauté citée
  QUESTIONS.forEach((q) => {
    if (q.answer || !q.generic) return
    const n = NEWS.find((x) => x.id === q.generic)
    q.answer = { synthetic: `Le document de démonstration « ${n.title} » (${n.ref}) traite de cette question. ${n.summary}`, detailed: n.impact, reservations: 'Score de fiabilité simulé. Vérifier le texte officiel.', sources: [src(n.id, n.articles[0] || 'Document entier', n.summary + ' (extrait fictif)')] }
  })

  // ---------------------------------------------------------------- Demandes d'expertise d'Amine
  const REQUESTS = [
    { ref: 'EXP-0143', id: 'exp-demo-0143', qid: 'q-cea-couple', domain: 'fiscal', score: 64, motif: 'Validation humaine recommandée', expertId: 'u-exp-f-1', status: 'en_attente_comite',
      comment: 'Client marié : les deux époux envisagent chacun un CEA. Merci de confirmer l’application du plafond.',
      timeline: [['Demande envoyée au comité', '22 oct. 2026 · 16:05']] },
    { ref: 'EXP-0139', id: 'exp-1', seed: true, qid: 'q-labft', domain: 'juridique', score: 38, motif: 'Score de fiabilité insuffisant / sujet sensible', expertId: 'u-exp-j-1', status: 'assignee',
      comment: '',
      timeline: [['Demande envoyée au comité', '19 oct. 2026 · 09:00'], ['Approuvée par le comité (Nabil Gharbi), assignée à Karim Jlassi', '20 oct. 2026 · 11:00']] },
    { ref: 'EXP-0131', id: 'exp-demo-0131', qid: 'q-kyc', domain: 'juridique', score: 22, motif: 'Absence de source exploitable', expertId: 'u-exp-j-1', status: 'reponse_apportee',
      comment: 'Question posée par un client lors de l’ouverture de son compte.',
      timeline: [['Demande envoyée au comité', '2 oct. 2026 · 10:20'], ['Approuvée par le comité, assignée à Karim Jlassi', '3 oct. 2026 · 09:15'], ['Réponse de l’expert', '24 oct. 2026 · 16:40']],
      expert: { final: 'Dans le cadre de démonstration, les pièces d’identification sont conservées pendant la durée prévue par la procédure interne de connaissance client, à compter de la fin de la relation d’affaires.',
        reasoning: 'La procédure interne illustrative (étape 2) liste les pièces ; le règlement illustratif sur la conservation des enregistrements se complètent ; le décret illustratif sur les documents commerciaux fixe le cadre général.',
        references: ['Réf. démo AI-PROC-KYC-03 — Étape illustrative 2', 'Réf. démo CMF-RG-2025-12 — Art. illustratif 9', 'Réf. démo LEG-2025-447 — Art. illustratif 2'],
        reservations: 'Durées non précisées dans les documents de démonstration : à vérifier dans les textes officiels.',
        recommendations: 'Faire valider la politique d’archivage par la conformité.' } },
    { ref: 'EXP-0127', id: 'exp-demo-0127', qid: 'q-div', domain: 'fiscal', score: 58, motif: 'Validation humaine recommandée', expertId: 'u-exp-f-1', status: 'reponse_apportee',
      comment: '',
      timeline: [['Demande envoyée au comité', '5 oct. 2026 · 15:30'], ['Approuvée par le comité, assignée à Inès Bouaziz', '6 oct. 2026 · 10:00'], ['Réponse de l’expert', '12 oct. 2026 · 11:20']],
      expert: { final: 'Les dividendes ayant supporté une retenue à la source sont repris dans la déclaration avec leurs justificatifs ; le traitement exact dépend de la situation du client.',
        reasoning: 'La note illustrative MF-DIV-2026 décrit les justificatifs ; la situation du client détermine les rubriques concernées.',
        references: ['Réf. démo MF-DIV-2026 — Point illustratif 3'],
        reservations: 'Analyse fondée sur des documents de démonstration.', recommendations: 'Utiliser le module Déclaration annuelle pour vérifier les pièces attendues.' } },
  ]
  const EXP_STATUS = {
    en_attente_comite: ['En attente de validation du comité', 'warn'], assignee: ['Assignée à l’expert', 'info'], en_cours: ['En cours', 'info'],
    reponse_apportee: ['Réponse apportée', 'ok'], complements_demandes: ['Compléments demandés', 'warn'], refusee: ['Refusée', 'risk'], classee: ['Classée', 'neutral'],
  }
  const CAT = { 1: ['Réponse confirmée', 'ok', 'check'], 2: ['Validation nécessaire', 'warn', 'alert'], 3: ['À soumettre à un expert', 'risk', 'forward'] }

  // Demandes créées pendant la démonstration (stockées dans l'onglet)
  const KEY = 'bni-maquette-requests'
  const sessionRequests = () => { try { return JSON.parse(sessionStorage.getItem(KEY) || '[]') } catch { return [] } }
  const addRequest = (r) => { try { sessionStorage.setItem(KEY, JSON.stringify([r, ...sessionRequests()])) } catch {} }
  const nextRef = () => 'EXP-0' + (144 + sessionRequests().length)

  // Décisions prises dans l'espace comité pendant la session (voir data-comite.js)
  try {
    JSON.parse(sessionStorage.getItem('bni-maquette-published') || '[]').forEach((p) => { if (!NEWS.some((n) => n.id === p.id)) NEWS.unshift(p) })
    const over = JSON.parse(sessionStorage.getItem('bni-maquette-exp-status') || '{}')
    REQUESTS.forEach((r) => {
      const o = over[r.ref]
      if (!o) return
      Object.assign(r, { status: o.status || r.status, expertId: o.expertId || r.expertId, refusal: o.refusal || r.refusal, expert: o.expert || r.expert, complement: o.complement || r.complement })
      if (o.step) r.timeline = [...r.timeline, o.step]
    })
  } catch { /* stockage indisponible : données de départ */ }

  const fmt = (iso, opts = { day: 'numeric', month: 'short', year: 'numeric' }) => new Date(iso + 'T12:00:00').toLocaleDateString('fr-FR', opts)

  return { CORPUS_DATE, AUTH, DOMAINS, TYPES, NEWS_STATUS, NEWS, EXPERTS, QUESTIONS, REQUESTS, EXP_STATUS, CAT, sessionRequests, addRequest, nextRef, fmt }
})()
