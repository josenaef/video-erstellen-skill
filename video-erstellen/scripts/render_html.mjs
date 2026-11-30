// Rendert eine HTML-Szenendatei Bild für Bild zu Standbildern oder zu einem MP4.
// Braucht nur Node 22+, Google Chrome (oder Chromium, Edge, Brave) und ffmpeg. Keine npm-Pakete.
//
//   node render_html.mjs still <szenen.html> <ausgabeordner> <t1> [t2 ...]     t = Sekunden im ganzen Video
//   node render_html.mjs video <szenen.html> <ausgabe.mp4> [--audio voice.wav] [--fps 30]
//        [--size 1920x1080] [--hold 2.2] [--fade 1] [--von 0] [--bis 12.5] [--crf 17]
//   --hold: so lange bleibt das Schlussbild nach dem letzten Wort stehen. --fade: Sekunden, über die das
//   Video am Ende ins Schwarz ausblendet (0 = kein Ausblenden). Das Ausblenden liegt innerhalb von --hold.
//
// Vertrag mit der Seite:
//   window.ready   Promise, das erfüllt ist, sobald Schriften und Bilder geladen sind
//   window.seek(t) stellt die ganze Seite auf die Zeit t (Sekunden). Reine Funktion von t.
//   window.TL.total  Gesamtlänge in Sekunden (aus timeline.js)
// Der Browser wird über das DevTools-Protokoll gesteuert (WebSocket ist in Node 22 eingebaut).

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [mode, htmlArg, outArg, ...rest] = process.argv.slice(2);
if (!['still', 'video'].includes(mode) || !htmlArg || !outArg) {
  console.error('Aufruf: node render_html.mjs still <szenen.html> <ordner> <t...>\n' +
                '        node render_html.mjs video <szenen.html> <ausgabe.mp4> [--audio x.wav] [--fps 30] [--size 1920x1080] [--hold 2.2] [--von s] [--bis s]');
  process.exit(2);
}
const opt = { fps: '30', size: '1920x1080', hold: '2.2', fade: '1', crf: '17' }, times = [];
for (let i = 0; i < rest.length; i++) {
  if (rest[i].startsWith('--')) opt[rest[i].slice(2)] = rest[++i]; else times.push(+rest[i]);
}
const [W, H] = opt.size.split('x').map(Number), FPS = +opt.fps;
const html = resolve(htmlArg);
if (!existsSync(html)) { console.error('Datei nicht gefunden: ' + html); process.exit(2); }

function findChrome() {
  const c = [process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'];
  const hit = c.find(p => p && existsSync(p));
  if (!hit) { console.error('Kein Chrome gefunden. Pfad über die Umgebungsvariable CHROME_PATH angeben.'); process.exit(2); }
  return hit;
}

const profile = mkdtempSync(join(tmpdir(), 'render-html-'));
const chrome = spawn(findChrome(), ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
  '--allow-file-access-from-files', '--force-color-profile=srgb', '--hide-scrollbars', '--no-first-run',
  '--no-default-browser-check', '--mute-audio', `--window-size=${W},${H}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let chromeEnde = false;
chrome.on('exit', () => { chromeEnde = true; });
// Chrome sauber beenden, auf sein Ende warten und erst dann das temporäre Profil löschen
async function ende(code) {
  try { await Promise.race([send('Browser.close'), new Promise(r => setTimeout(r, 2000))]); } catch {}
  for (let i = 0; i < 40 && !chromeEnde; i++) await new Promise(r => setTimeout(r, 100));
  if (!chromeEnde) { try { chrome.kill('SIGKILL'); } catch {} await new Promise(r => setTimeout(r, 300)); }
  for (let i = 0; i < 5; i++) { try { rmSync(profile, { recursive: true, force: true, maxRetries: 3 }); break; } catch { await new Promise(r => setTimeout(r, 200)); } }
  process.exit(code);
}
process.on('SIGINT', () => ende(130)); process.on('SIGTERM', () => ende(143));
process.on('exit', () => { if (!chromeEnde) { try { chrome.kill('SIGKILL'); } catch {} } });      // auch bei unerwartetem Abbruch

const wsUrl = await new Promise((res, rej) => {
  let buf = '';
  const timer = setTimeout(() => rej(new Error('Chrome hat nicht gestartet')), 30000);
  chrome.stderr.on('data', d => {
    buf += d;
    const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) { clearTimeout(timer); res(m[1]); }
  });
  chrome.on('exit', c => rej(new Error('Chrome beendet, Code ' + c)));
}).catch(async e => { console.error(e.message); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(1); });

const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('Keine Verbindung zu Chrome')); });
let seq = 0, loaded;
const pending = new Map();
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const { res, rej } = pending.get(m.id); pending.delete(m.id);
    m.error ? rej(new Error(m.error.message)) : res(m.result);
  } else if (m.method === 'Page.loadEventFired') loaded?.();
  else if (m.method === 'Runtime.exceptionThrown')
    console.error('FEHLER IN DER SEITE:', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
};
const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
  const id = ++seq; pending.set(id, { res, rej });
  ws.send(JSON.stringify({ id, method, params, sessionId }));
});

const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const S = (m, p) => send(m, p, sessionId);
await S('Page.enable'); await S('Runtime.enable');
await S('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
const onLoad = new Promise(r => { loaded = r; });
await S('Page.navigate', { url: pathToFileURL(html).href });
await onLoad;

async function evaluate(expression) {
  const r = await S('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
}
// Module mit await (etwa ein 3D-Modell, das geladen wird) setzen ready und seek erst nach dem Load-Ereignis.
// Darum bis zu 60 Sekunden warten, bevor ein Fehlen gemeldet wird.
for (let i = 0; i < 600 && await evaluate(`typeof window.ready === 'undefined' || typeof window.seek === 'undefined'`); i++)
  await new Promise(r => setTimeout(r, 100));
for (const need of ['ready', 'seek']) {
  if (await evaluate(`typeof window.${need}`) === 'undefined') {
    console.error(`Die Seite definiert window.${need} nicht. Siehe Vertrag oben in diesem Skript.`); await ende(1);
  }
}
try { await evaluate('Promise.resolve(window.ready).then(() => true)'); }
catch (e) { console.error('Die Seite meldet einen Fehler beim Laden:\n' + e.message); await ende(1); }
const shot = async (t, quality) => {
  await evaluate(`seek(${t})`);
  const r = await S('Page.captureScreenshot', { format: 'jpeg', quality });
  return Buffer.from(r.data, 'base64');
};

if (mode === 'still') {
  mkdirSync(outArg, { recursive: true });
  if (!times.length) { console.error('Keine Zeitpunkte angegeben.'); await ende(2); }
  try {
    for (const t of times) {
      const p = join(outArg, `t${t.toFixed(2).padStart(7, '0')}.jpg`);
      writeFileSync(p, await shot(t, 88));
      console.log(p);
    }
  } catch (e) { console.error('Fehler in der Seite:\n' + e.message); await ende(1); }
} else {
  mkdirSync(dirname(resolve(outArg)), { recursive: true });
  const total = await evaluate('window.TL && TL.total');
  if (!total) { console.error('window.TL.total fehlt. Zuerst stimme.py laufen lassen (erzeugt timeline.js).'); await ende(1); }
  const von = +(opt.von ?? 0), ganz = opt.bis === undefined;
  const bis = ganz ? total + (+opt.hold) : +opt.bis, len = bis - von;
  // Das Schlussbild bleibt --hold Sekunden stehen und blendet aus (nur wenn bis zum Ende gerendert wird)
  const fd = Math.min(+opt.fade, +opt.hold);
  const vf = ganz && fd > 0 ? ['-vf', `fade=t=out:st=${(len - fd).toFixed(3)}:d=${fd}`] : [];
  const audio = opt.audio ? ['-ss', String(von), '-i', resolve(opt.audio)] : [];
  const amap = opt.audio ? ['-map', '1:a', '-af', 'apad', '-c:a', 'aac', '-b:a', '192k'] : [];
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-', ...audio,
    '-map', '0:v', ...amap, '-c:v', 'libx264', '-preset', 'medium', '-crf', opt.crf, '-pix_fmt', 'yuv420p', ...vf,
    '-t', len.toFixed(3), '-movflags', '+faststart', resolve(outArg)], { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.ceil(len * FPS), t0 = Date.now();
  // Stirbt ffmpeg vorzeitig (z. B. Tondatei fehlt), sofort abbrechen statt auf die Leitung zu warten
  let ffCode = null;
  const ffEnde = new Promise(r => ff.on('close', c => { ffCode = c; r(c); }));
  ff.stdin.on('error', () => {});
  try {
    for (let i = 0; i < frames && ffCode === null; i++) {
      const buf = await shot(Math.min(von + i / FPS, total - 0.001), 95);
      if (ffCode !== null) break;
      if (!ff.stdin.write(buf)) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), ffEnde]);
      if (i % 150 === 0) console.log(`${i}/${frames} Bilder`);
    }
  } catch (e) { console.error('Fehler in der Seite:\n' + e.message); try { ff.kill(); } catch {} await ende(1); }
  if (ffCode === null) ff.stdin.end();
  const code = await ffEnde;
  if (code !== 0) { console.error('ffmpeg ist mit Fehler beendet (Code ' + code + '). Meldung siehe oben.'); await ende(1); }
  console.log(`fertig: ${resolve(outArg)} (${len.toFixed(1)} s, ${frames} Bilder, ${((Date.now() - t0) / 1000).toFixed(0)} s Renderzeit)`);
}
await ende(0);
