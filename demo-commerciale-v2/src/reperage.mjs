// Repérage : capture rapide (1x) des écrans candidats du prototype pour choisir les séquences.
import { writeFileSync, mkdirSync } from 'node:fs'
import { launch } from './cdp.mjs'

const BASE = new URL('../../maquettes/', import.meta.url).href
const OUT = new URL('../build/reperage/', import.meta.url)
mkdirSync(OUT, { recursive: true })
const pages = process.argv.slice(2)
const page = await launch({ port: 9556 })
await page.viewport(1920, 1080, 1)
for (const p of pages) {
  await page.goto(BASE + p)
  const name = p.replace(/[^a-z0-9]+/gi, '_').slice(0, 60)
  writeFileSync(new URL(name + '.png', OUT), await page.shot())
  console.log('ok', name, page.errors.length ? 'ERREURS ' + page.errors.join(' / ') : '')
}
await page.close()
