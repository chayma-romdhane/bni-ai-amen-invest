// Pilotage minimal de Microsoft Edge (ou Chrome) en mode headless via le protocole DevTools.
// Aucune dépendance : WebSocket et fetch sont natifs dans Node 22.
import { spawn } from 'node:child_process'
import { existsSync, mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const CANDIDATES = [
  process.env.BROWSER,
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium',
].filter(Boolean)

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

export async function launch({ port = 9555 } = {}) {
  const exe = CANDIDATES.find((p) => existsSync(p))
  if (!exe) throw new Error('Aucun navigateur Chromium trouvé : définissez la variable BROWSER.')
  const profile = mkdtempSync(join(tmpdir(), 'bni-demo-'))
  const proc = spawn(exe, ['--headless=new', '--hide-scrollbars', '--force-color-profile=srgb', '--font-render-hinting=none',
    `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run', 'about:blank'], { stdio: 'ignore' })
  let tabs
  for (let i = 0; i < 80 && !tabs; i++) { try { const t = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (t.some((x) => x.type === 'page')) tabs = t } catch {} if (!tabs) await sleep(250) }
  if (!tabs) { proc.kill(); throw new Error('Le navigateur ne répond pas sur le port de débogage.') }
  const ws = new WebSocket(tabs.find((t) => t.type === 'page').webSocketDebuggerUrl)
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j })
  let id = 0
  const pending = new Map(), listeners = new Set()
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data)
    if (d.id && pending.has(d.id)) { const { resolve, reject } = pending.get(d.id); pending.delete(d.id); d.error ? reject(new Error(d.error.message)) : resolve(d.result) }
    else listeners.forEach((fn) => fn(d))
  }
  const send = (method, params = {}) => new Promise((resolve, reject) => { const i = ++id; pending.set(i, { resolve, reject }); ws.send(JSON.stringify({ id: i, method, params })) })
  await send('Page.enable'); await send('Runtime.enable')
  const errors = []
  listeners.add((d) => { if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text) })

  const page = {
    send, errors,
    async viewport(width, height, scale = 1) { await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: false }) },
    async goto(url) {
      const loaded = new Promise((r) => { const fn = (d) => { if (d.method === 'Page.loadEventFired') { listeners.delete(fn); r() } }; listeners.add(fn) })
      await send('Page.navigate', { url }); await loaded
      await page.eval('document.fonts.ready.then(() => true)'); await sleep(400)
    },
    async eval(expression) {
      const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text)
      return r.result.value
    },
    async shot({ format = 'png', quality, full = false } = {}) {
      const params = { format, captureBeyondViewport: full }
      if (quality) params.quality = quality
      if (full) {
        const { cssContentSize } = await send('Page.getLayoutMetrics')
        params.clip = { x: 0, y: 0, width: cssContentSize.width, height: cssContentSize.height, scale: 1 }
      }
      return Buffer.from((await send('Page.captureScreenshot', params)).data, 'base64')
    },
    async close() { try { ws.close() } catch {} proc.kill() },
  }
  return page
}
