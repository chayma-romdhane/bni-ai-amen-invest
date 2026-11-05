// Rendu image par image de src/composition.html, puis encodage MP4 (H.264 + AAC) avec ffmpeg.
//   node src/render.mjs                 → build/bni-ai-demo.mp4 puis copie dans bni-ai-demo-v3.mp4
//   node src/render.mjs --stills 3,12.5 → images de contrôle PNG dans build/stills/
//   node src/render.mjs --from 20 --to 30 → extrait de contrôle build/extrait.mp4 (avec le son)
import { spawn, execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { launch } from './cdp.mjs'

const ROOT = new URL('../', import.meta.url)
const path = (rel) => fileURLToPath(new URL(rel, ROOT))
const arg = (name) => { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : undefined }
const TL = JSON.parse(readFileSync(path('build/timeline.json'), 'utf8'))
const MARKS = JSON.parse(readFileSync(path('build/captures/captures.json'), 'utf8'))

function ffmpegPath() {
  if (process.env.FFMPEG) return process.env.FFMPEG
  const py = existsSync(path('.venv/Scripts/python.exe')) ? path('.venv/Scripts/python.exe') : existsSync(path('.venv/bin/python')) ? path('.venv/bin/python') : 'python'
  return execFileSync(py, ['-c', 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())']).toString().trim()
}

const page = await launch({ port: 9578 })
await page.viewport(1920, 1080, 1)
await page.goto(new URL('src/composition.html', ROOT).href)
await page.eval(`init(${JSON.stringify(TL)}, ${JSON.stringify(MARKS)})`)
if (page.errors.length) throw new Error(page.errors.join('\n'))

const stills = arg('stills')
if (stills) {
  mkdirSync(path('build/stills'), { recursive: true })
  for (const s of stills.split(',').map(Number)) {
    await page.eval(`render(${s})`)
    writeFileSync(path(`build/stills/t${String(s.toFixed(2)).padStart(6, '0')}.png`), await page.shot())
    console.log('image', s)
  }
  await page.close(); process.exit(0)
}

const from = Number(arg('from') ?? 0), to = Number(arg('to') ?? TL.duration)
const preview = arg('from') !== undefined || arg('to') !== undefined
const out = path(preview ? 'build/extrait.mp4' : 'build/bni-ai-demo.mp4')
const first = Math.round(from * TL.fps), last = Math.min(TL.frames, Math.round(to * TL.fps))
const ff = spawn(ffmpegPath(), ['-y', '-loglevel', 'error',
  '-f', 'image2pipe', '-framerate', String(TL.fps), '-c:v', 'mjpeg', '-i', '-',
  '-ss', String(from), '-t', String((last - first) / TL.fps), '-i', path('build/audio.wav'),
  ...(preview ? [] : ['-i', path('build/bni-ai-demo.srt')]),
  '-map', '0:v', '-map', '1:a', ...(preview ? [] : ['-map', '2:s']),
  // Captures JPEG en plage complète BT.601 → vidéo standard : plage limitée, BT.709
  '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
  '-c:v', 'libx264', '-preset', preview ? 'veryfast' : 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709', '-r', String(TL.fps),
  '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
  ...(preview ? [] : ['-c:s', 'mov_text', '-metadata:s:s:0', 'language=fra', '-metadata:s:s:0', 'title=Français']),
  '-metadata', 'title=BNI-AI — Bibliothèque Normative Intelligente (démonstration v3, agents IA)', '-movflags', '+faststart', '-t', String((last - first) / TL.fps), out], { stdio: ['pipe', 'inherit', 'inherit'] })
const done = new Promise((r, j) => ff.on('close', (c) => (c ? j(new Error('ffmpeg a échoué : ' + c)) : r())))

const t0 = Date.now()
for (let f = first; f < last; f++) {
  await page.eval(`render(${f / TL.fps})`)
  const jpg = await page.shot({ format: 'jpeg', quality: 93 })
  if (!ff.stdin.write(jpg)) await new Promise((r) => ff.stdin.once('drain', r))
  if (f % 150 === 0) console.log(`image ${f}/${last} — ${((Date.now() - t0) / 1000).toFixed(0)} s`)
}
ff.stdin.end()
await done
await page.close()
if (!preview) { copyFileSync(out, path('bni-ai-demo-v3.mp4')); copyFileSync(path('build/bni-ai-demo.srt'), path('bni-ai-demo-v3.srt')) }
console.log('Terminé :', preview ? out : path('bni-ai-demo-v3.mp4'), `(${((Date.now() - t0) / 1000).toFixed(0)} s)`)
