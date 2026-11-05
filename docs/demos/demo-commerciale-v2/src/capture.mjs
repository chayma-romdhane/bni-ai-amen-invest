// Capture des écrans réels du prototype (maquettes HTML) pour la vidéo.
// Chaque capture : 1920 × 1080 CSS, densité ×2 (3840 × 2160 px) pour des zooms nets.
// Les « marques » sont les rectangles (en px CSS) des zones que la caméra virtuelle cadre ou met en évidence.
import { writeFileSync, mkdirSync } from 'node:fs'
import { launch, sleep } from './cdp.mjs'

const BASE = new URL('../../maquettes/', import.meta.url).href
const OUT = new URL('../build/captures/', import.meta.url)
mkdirSync(OUT, { recursive: true })

const QUESTION = 'Quels textes encadrent la fiscalité des plus-values de cession de titres cotés ?'

// Fonctions injectées dans chaque page pour désigner une zone
const HELPERS = `
  window.__el = (sel, txt) => [...document.querySelectorAll(sel)].filter((e) => e.offsetParent !== null && e.textContent.includes(txt)).sort((a, b) => a.textContent.length - b.textContent.length)[0]
  window.__rect = (els) => { els = [].concat(els).filter(Boolean); if (!els.length) return null
    const rs = els.map((e) => e.getBoundingClientRect()), x = Math.min(...rs.map((r) => r.left)), y = Math.min(...rs.map((r) => r.top))
    return { x, y, w: Math.max(...rs.map((r) => r.right)) - x, h: Math.max(...rs.map((r) => r.bottom)) - y } }
  window.__type = (t) => { const q = document.getElementById('q'); q.value = t; q.dispatchEvent(new Event('input', { bubbles: true })) }
  true`

// name, url, actions (JS à exécuter avant la capture), wait (ms), marks (expressions JS renvoyant un ou plusieurs éléments)
const SHOTS = [
  { name: 'dash', url: 'collab-tableau-de-bord.html', marks: {
    kpis: "document.querySelector('.kpi').parentElement", ask: "__el('.panel', 'Poser une question')", side: "__el('.panel', 'Consulter les nouveautés')",
    news: "__el('.panel', 'Actualités récentes')", experts: "__el('.panel', 'Dernières réponses validées')", hello: "__el('h1', 'Bonjour')" } },
  { name: 'assist-empty', url: 'collab-assistant.html', actions: ["document.getElementById('new-conv').click()"], marks: { composer: "document.querySelector('.composer')", chat: "document.querySelector('.chat')" } },
  ...Array.from({ length: 12 }, (_, i) => {
    const n = Math.round(QUESTION.length * (i + 1) / 12)
    return { name: `assist-type-${String(i + 1).padStart(2, '0')}`, url: 'collab-assistant.html', actions: ["document.getElementById('new-conv').click()", `__type(${JSON.stringify(QUESTION.slice(0, n))})`], marks: { composer: "document.querySelector('.composer')", input: "document.getElementById('q')", send: "document.getElementById('send')" } }
  }),
  { name: 'assist-think', url: 'collab-assistant.html', actions: ["document.getElementById('new-conv').click()", `__type(${JSON.stringify(QUESTION)})`, "document.getElementById('ask').requestSubmit()"], wait: 150,
    marks: { thinking: "document.querySelector('.thinking')", user: "document.querySelector('.msg-user')" } },
  { name: 'assist-answer', url: 'collab-assistant.html', actions: ["document.getElementById('new-conv').click()", `__type(${JSON.stringify(QUESTION)})`, "document.getElementById('ask').requestSubmit()"], wait: 1600,
    marks: { user: "document.querySelector('.msg-user')", status: "document.querySelector('.answer__status')", answer: "document.querySelector('.answer')",
      synth: "[__el('.answer *', 'Réponse synthétique'), document.querySelector('.lead-answer')]",
      refs: "(() => { const h = __el('.answer *', 'Références documentaires'); return [h, h && h.nextElementSibling] })()", foot: "document.querySelector('.answer__foot')" } },
  { name: 'kyc', url: 'collab-assistant.html?conv=q-kyc', marks: { status: "document.querySelector('.answer__status')", answer: "document.querySelector('.answer')", esc: "document.querySelector('[data-escalate]') || __el('.answer *', 'Demande EXP')" } },
  { name: 'kyc-modal', url: 'collab-assistant.html?conv=q-cea-consult', actions: ["document.querySelector('[data-escalate]').click()"], wait: 500, marks: { modal: "document.querySelector('#m-escalate .modal')" } },
  { name: 'expertises', url: 'collab-expertises.html', marks: { list: "__el('.panel', 'Demandes')", detail: "__el('.panel', 'Quel plafond CEA')",
    track: "(() => { const e = __el('*', 'Demande envoyée au comité'); return e && e.closest('ol,ul') })()" } },
  { name: 'expert', url: 'expert-question.html?ref=EXP-0140&role=expert_juridique', marks: { q: "__el('.panel', 'Question et contexte')", doc: "__el('.panel', 'Recherche documentaire')", write: "__el('.panel', 'Rédaction de la réponse')", title: "document.querySelector('h1')" } },
  { name: 'nouveautes', url: 'comite-nouveautes.html?id=nov-3&role=comite', marks: { list: "__el('.panel', 'Documents')", detail: "__el('.panel', 'Projet de mise à jour')",
    changes: "(() => { const h = __el('.panel *', 'Changements identifiés'); return [h, h && h.nextElementSibling] })()", validate: "document.querySelector('[data-act=validate]')", actions: "document.querySelector('[data-act=validate]').parentElement" } },
  { name: 'nouveautes-modal', url: 'comite-nouveautes.html?id=nov-3&role=comite', actions: ["document.querySelector('[data-act=validate]').click()"], wait: 500, marks: { modal: "document.querySelector('#m-validate .modal')" } },
  { name: 'base', url: 'comite-base-documentaire.html?role=comite', marks: { kpis: "__el('*', 'Documents intégrés').parentElement.parentElement", table: "document.querySelector('table')" } },
  { name: 'dossier', url: 'conseil-dossier.html?id=cli-1', marks: { stepper: "document.querySelector('#stepper')", step: "document.querySelector('.step-panel')", title: "document.querySelector('h1')" } },
  { name: 'cea', url: 'conseil-cea.html?id=cli-1', marks: { result: "document.querySelector('#result')", params: "__el('.panel', 'Paramètres de la simulation')", source: "document.querySelector('.notice')" } },
  { name: 'rapport-adv', url: 'conseil-rapport.html?id=cli-1', actions: ["(() => { const h = __el('h2', 'avantages fiscaux'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 120) })()"], wait: 400,
    marks: { head: "__el('h2', 'avantages fiscaux')", rec1: "document.querySelectorAll('.rec')[0]", gain: "document.querySelector('.rec__gain')" } },
  { name: 'rapport-opt', url: 'conseil-rapport.html?id=cli-1', actions: ["(() => { const h = __el('h2', 'optimisation fiscale'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 120) })()"], wait: 400,
    marks: { head: "__el('h2', 'optimisation fiscale')", rec1: "(() => { const h = __el('h2', 'optimisation fiscale'); return h.parentElement.querySelector('.rec') })()",
      chart: "(() => { const h = __el('h2', 'optimisation fiscale'); return h.parentElement.querySelector('.ba') })()" } },
  { name: 'rapport-cover', url: 'conseil-rapport.html?id=cli-1', marks: { doc: "document.querySelector('.doc')", cover: "document.querySelector('.cover')" } },
  { name: 'lettre', url: 'lettre-apercu.html?id=let-1', marks: { doc: "document.querySelector('.letter, .doc, article')" } },
  // Module conseil : parcours du dossier (étapes 5 et 6)
  { name: 'dossier-s5', url: 'conseil-dossier.html?id=cli-1', actions: Array(4).fill("document.getElementById('next').click()"),
    marks: { stepper: "document.querySelector('#stepper')", step: "document.querySelector('.step-panel')", table: "document.querySelector('.step-panel table')" } },
  { name: 'dossier-s6', url: 'conseil-dossier.html?id=cli-1', actions: Array(5).fill("document.getElementById('next').click()"),
    marks: { stepper: "document.querySelector('#stepper')", step: "document.querySelector('.step-panel')", kpis: "document.querySelector('.step-panel .kpis')", table: "document.querySelector('.step-panel table')" } },
  // Simulateurs : déclaration préremplie, impôt sur la fortune, intégration au rapport (dossier modifiable CLI-DEMO-004)
  { name: 'decl', url: 'conseil-declaration.html?id=cli-1', actions: ["document.getElementById('prepare').click()"], wait: 400,
    marks: { form: "document.querySelector('.form-doc')", calc: "document.getElementById('calc')" } },
  { name: 'fortune', url: 'conseil-fortune.html?id=cli-4', actions: ["(() => { const d = document.getElementById('decl'); window.scrollTo(0, d.getBoundingClientRect().top + scrollY - 560) })()"], marks: { result: "document.getElementById('result')", form: "document.querySelector('.form-doc')", inject: "document.getElementById('inject')" } },
  { name: 'fortune-done', url: 'conseil-fortune.html?id=cli-4', actions: ["(() => { const d = document.getElementById('decl'); window.scrollTo(0, d.getBoundingClientRect().top + scrollY - 560) })()", "document.getElementById('inject').click()"], wait: 350,
    marks: { form: "document.querySelector('.form-doc')", state: "document.querySelector('#decl .btn-row')", toast: "document.querySelector('.toast')" } },
  // Même onglet : le rapport de CLI-DEMO-004 affiche le résultat qui vient d'être intégré
  { name: 'rapport-cli4', url: 'conseil-rapport.html?id=cli-4', actions: ["(() => { const h = __el('h2', 'Impôt sur la fortune'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 140) })()"], wait: 400,
    marks: { head: "__el('h2', 'Impôt sur la fortune')", origin: "__el('h2', 'Impôt sur la fortune').parentElement.querySelector('.origin')", sec: "__el('h2', 'Impôt sur la fortune').parentElement" } },
  { name: 'rapport-valid', url: 'conseil-rapport.html?id=cli-3', actions: ["(() => { const h = __el('h2', 'Validation de l’expert'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 380) })()"], wait: 400,
    marks: { sec: "__el('h2', 'Validation de l’expert').parentElement", hyp: "__el('h2', 'Hypothèses').parentElement" } },
  // Version 2 : les briques IA (simulées) présentées comme des agents
  // Agent de veille : documents détectés, analyse automatique, puis validation du comité
  { name: 'ia-veille', url: 'comite-veille.html?role=comite', marks: { pipeline: "document.getElementById('pipeline')", table: "document.querySelector('table')", head: "document.querySelector('.page-head') || document.querySelector('h1')" } },
  { name: 'ia-analyse', url: 'comite-nouveautes.html?id=nov-3&role=comite', actions: ["(() => { const h = __el('h3', 'Résumé généré'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 260) })()"], wait: 400,
    marks: { summary: "__el('h3', 'Résumé généré').parentElement", impact: "__el('h3', 'Analyse d’impact').parentElement", changes: "__el('h3', 'Changements identifiés').parentElement", list: "__el('.panel', 'Documents')" } },
  // Expert : la réponse de l'agent assistant et les documents qu'il a cités arrivent avec la question
  { name: 'ia-expert', url: 'expert-question.html?ref=EXP-0140&role=expert_juridique', actions: ["(() => { const h = __el('h3', 'Réponse générée par l’IA'); window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 200) })()"], wait: 400,
    marks: { ai: "[__el('h3', 'Réponse générée par l’IA').parentElement, __el('h3', 'Sources récupérées').parentElement]", cited: "(() => { const t = __el('.tag', 'Citée par'); return t && t.closest('li') })()", write: "__el('.panel', 'Rédaction de la réponse')" } },
  // Agent de rédaction : génération du brouillon de lettre, puis édition
  { name: 'ia-lettre-gen', url: 'lettre-assistant.html', actions: ["(() => { const t = document.getElementById('f-title'); t.value = 'Lettre patrimoniale — novembre 2026'; t.dispatchEvent(new Event('input', { bubbles: true })) })()", "document.getElementById('next').click()", "document.querySelectorAll('[data-step=\"2\"] input[type=checkbox]').forEach((c) => { if (!c.checked) c.click() })", "document.getElementById('next').click()", "document.getElementById('gen').click()"], wait: 2200,
    marks: { step: "document.querySelector('.step-panel:not([hidden])')", gen: "document.getElementById('gen-steps')", stepper: "document.getElementById('stepper')" } },
  { name: 'ia-lettre-edit', url: 'lettre-assistant.html', actions: ["(() => { const t = document.getElementById('f-title'); t.value = 'Lettre patrimoniale — novembre 2026'; t.dispatchEvent(new Event('input', { bubbles: true })) })()", "document.getElementById('next').click()", "document.querySelectorAll('[data-step=\"2\"] input[type=checkbox]').forEach((c) => { if (!c.checked) c.click() })", "document.getElementById('next').click()", "document.getElementById('gen').click()", 'new Promise((r) => setTimeout(r, 2000))', "document.getElementById('next').click()"], wait: 600,
    marks: { edit: "document.querySelector('.step-panel:not([hidden]) .sec-edit')", mini: "document.querySelector('.mini')", stepper: "document.getElementById('stepper')" } },
]

const only = process.argv.slice(2)
const page = await launch({ port: 9557 })
await page.viewport(1920, 1080, 2)
const manifest = {}
for (const s of SHOTS.filter((s) => !only.length || only.some((o) => s.name.startsWith(o)))) {
  await page.goto(BASE + s.url)
  await page.eval(HELPERS)
  for (const a of s.actions || []) { await page.eval(a); await sleep(120) }
  await sleep(s.wait || 300)
  const marks = {}
  for (const [k, expr] of Object.entries(s.marks || {})) marks[k] = await page.eval(`__rect(${expr})`)
  writeFileSync(new URL(s.name + '.jpg', OUT), await page.shot({ format: 'jpeg', quality: 94 }))
  manifest[s.name] = { url: s.url, marks }
  const missing = Object.entries(marks).filter(([, r]) => !r).map(([k]) => k)
  console.log('capturé', s.name, missing.length ? 'marques introuvables : ' + missing.join(', ') : '', page.errors.splice(0).join(' / '))
}
await page.close()
// Fusion avec un manifeste existant (captures partielles)
let prev = {}
try { prev = JSON.parse((await import('node:fs')).readFileSync(new URL('captures.json', OUT), 'utf8')) } catch {}
writeFileSync(new URL('captures.json', OUT), JSON.stringify({ ...prev, ...manifest }, null, 1))
