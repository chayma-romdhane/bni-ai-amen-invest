import type { AiAnswer, RegulatoryNovelty, SourceRef } from '@/types'
import { finalizeAiAnswer } from '@/utils/reliability'

export const CORPUS_UPDATED = '2026-10-15'

function demoSource(partial: Omit<SourceRef, 'isDemo'>): SourceRef {
  return { ...partial, isDemo: true }
}

export function simulateAiAnswer(
  question: string,
  novelties: RegulatoryNovelty[],
): AiAnswer {
  const q = question.toLowerCase().trim()
  const isArabic = /[\u0600-\u06FF]/.test(question)
  const integrated = novelties.filter((n) => n.status === 'integre' || n.status === 'valide')

  if (
    q.includes('plus-value') ||
    q.includes('plus value') ||
    q.includes('cession de titres') ||
    q.includes('fiscalité des plus')
  ) {
    const nov = integrated.find((n) => n.id === 'nov-2')
    return finalizeAiAnswer({
      synthetic:
        'Selon le corpus de démonstration BNI-AI, plusieurs documents fictifs intégrés décrivent un cadre illustratif pour le traitement fiscal des plus-values de cession de titres cotés.',
      detailed:
        'La réponse s’appuie sur des références de démonstration validées dans le prototype. Elle rappelle les principes généraux simulés (base taxable indicative, modalités de calcul fictives) et invite à vérifier les textes officiels avant toute application.',
      reservations:
        'Score de fiabilité simulé. Ne constitue pas un avis fiscal certifié ni une citation officielle.',
      sources: [
        demoSource({
          id: 'src-pv-1',
          title: nov?.title ?? '[Démo] Note illustrative — Fiscalité des plus-values',
          reference: 'Réf. démo MF-PV-2026',
          excerpt:
            'Extrait fictif à des fins de démonstration : les modalités indicatives de calcul des plus-values sur titres cotés sont décrites dans ce document pédagogique.',
          date: nov?.publicationDate ?? '2026-08-01',
          url: 'https://www.finances.gov.tn',
          language: 'fr',
        }),
      ],
      reliabilityScore: 0.92,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'fr',
    })
  }

  if (
    q.includes('intermédiaire') ||
    q.includes('intermediaire') ||
    q.includes('obligations réglementaires') ||
    q.includes('reporting')
  ) {
    const nov = integrated.find((n) => n.id === 'nov-1')
    return finalizeAiAnswer({
      synthetic:
        'Réponse provisoire : le corpus de démonstration contient des éléments relatifs aux obligations des intermédiaires en Bourse, notamment un document fictif de reporting.',
      detailed:
        'Les sources disponibles couvrent partiellement la question. Une validation humaine est recommandée avant toute décision opérationnelle, en particulier pour les procédures internes Amen Invest.',
      reservations: 'Fiabilité intermédiaire simulée — validation expert recommandée.',
      sources: [
        demoSource({
          id: 'src-ib-1',
          title: nov?.title ?? '[Démo] Circulaire illustrative — Obligations de reporting',
          reference: 'Réf. démo CMF-2026-09',
          excerpt:
            'Extrait fictif : les intermédiaires en Bourse doivent transmettre des états périodiques selon les formats et délais décrits dans ce document de démonstration.',
          date: nov?.publicationDate ?? '2026-09-15',
          url: 'https://www.cmf.tn',
          language: 'fr',
        }),
      ],
      reliabilityScore: 0.68,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'fr',
    })
  }

  if (
    q.includes('lab') ||
    q.includes('blanchiment') ||
    q.includes('suspicion') ||
    q.includes('procédure interne') ||
    q.includes('procedure interne')
  ) {
    return finalizeAiAnswer({
      synthetic:
        'Les sources disponibles ne permettent pas de fournir une réponse suffisamment fiable. Pour obtenir une réponse adaptée à votre situation, veuillez consulter un expert juridique ou fiscal.',
      detailed:
        'Le sujet évoqué est sensible ou insuffisamment couvert par le corpus de démonstration. Aucune réponse spéculative n’est présentée comme confirmée.',
      sources: [],
      reliabilityScore: 0.35,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'fr',
    })
  }

  if (isArabic || q.includes('وسطاء') || q.includes('بورصة') || q.includes('ضريبة')) {
    const nov = integrated.find((n) => n.language === 'ar') ?? integrated[0]
    if (q.includes('ضريبة') || q.includes('جبائية')) {
      return finalizeAiAnswer({
        synthetic:
          'وفقًا لقاعدة العرض التوضيحي في BNI-AI، تتوفر مراجع تجريبية حول الإطار الجبائي لبعض عمليات التفويت في الأوراق المالية المدرجة.',
        detailed:
          'هذه الإجابة تجريبية فقط وليست استشارة جبائية معتمدة. يُرجى التحقق من النصوص الرسمية قبل أي تطبيق عملي.',
        reservations: 'نسبة موثوقية محاكاة لأغراض العرض.',
        sources: [
          demoSource({
            id: 'src-ar-1',
            title: nov?.title ?? '[Démo] منشور توضيحي',
            reference: 'REF-DEMO-AR-01',
            excerpt: 'مقتطف تجريبي لأغراض العرض التوضيحي فقط، وليس اقتباسًا رسميًا.',
            date: nov?.publicationDate ?? '2026-06-20',
            url: nov?.authorityUrl,
            language: 'ar',
          }),
        ],
        reliabilityScore: 0.84,
        corpusUpdatedAt: CORPUS_UPDATED,
        language: 'ar',
      })
    }
    return finalizeAiAnswer({
      synthetic:
        'إجابة مؤقتة بالعربية استنادًا إلى وثائق تجريبية مدمجة في النموذج الأولي حول واجبات الوسطاء في البورصة.',
      detailed: 'يُنصح بالتحقق البشري قبل الاعتماد على هذه الإجابة في سياق مهني.',
      sources: [
        demoSource({
          id: 'src-ar-2',
          title: nov?.title ?? '[Démo] منشور توضيحي — واجبات الوسطاء',
          reference: 'REF-DEMO-AR-02',
          excerpt: 'مقتطف تجريبي يوضح التزامات إبلاغية لأغراض العرض فقط.',
          date: nov?.publicationDate ?? '2026-06-20',
          url: 'https://www.cmf.tn',
          language: 'ar',
        }),
      ],
      reliabilityScore: 0.61,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'ar',
    })
  }

  if (q.includes('cea') || q.includes('compte épargne') || q.includes('compte epargne')) {
    return finalizeAiAnswer({
      synthetic:
        'Réponse provisoire : le simulateur CEA du prototype utilise des paramètres fiscaux configurables. Les plafonds et avantages affichés sont des valeurs de démonstration.',
      detailed:
        'Aucune règle légale n’est inventée ici. Les paramètres doivent être renseignés et validés par un expert fiscal avant toute utilisation métier.',
      sources: [
        demoSource({
          id: 'src-cea',
          title: '[Démo] Paramètres fiscaux configurables — CEA',
          reference: 'PARAM-CEA-DEMO',
          excerpt: 'Plafond et hypothèses configurables dans le module fiscal du prototype.',
          date: '2026-10-01',
          language: 'fr',
        }),
      ],
      reliabilityScore: 0.58,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'fr',
    })
  }

  if (q.includes('consultation validée') || q.includes('consultation validee') || q.includes('existe-t-il')) {
    return finalizeAiAnswer({
      synthetic:
        'Oui, le prototype contient des réponses d’experts capitalisées et des nouveautés validées pouvant servir de retour d’expérience documentaire.',
      detailed:
        'Consultez l’historique des demandes d’expertise et la base des nouveautés intégrées. Les contenus restent des données de démonstration.',
      sources: integrated.slice(0, 2).map((n, i) =>
        demoSource({
          id: `src-exist-${i}`,
          title: n.title,
          reference: n.references?.[0] ?? n.id,
          excerpt: n.summary,
          date: n.publicationDate,
          url: n.authorityUrl,
          language: n.language,
        }),
      ),
      reliabilityScore: 0.81,
      corpusUpdatedAt: CORPUS_UPDATED,
      language: 'fr',
    })
  }

  return finalizeAiAnswer({
    synthetic:
      'Les sources disponibles ne permettent pas de fournir une réponse suffisamment fiable. Pour obtenir une réponse adaptée à votre situation, veuillez consulter un expert juridique ou fiscal.',
    detailed:
      'Aucune source vérifiée n’a été trouvée dans le corpus de démonstration pour cette question. Le prototype n’émet pas de réponse spéculative présentée comme certaine.',
    sources: [],
    reliabilityScore: 0.22,
    corpusUpdatedAt: CORPUS_UPDATED,
    language: isArabic ? 'ar' : 'fr',
  })
}
