// A minimal Chrome DevTools Protocol client: launches the local Chrome headless and drives one page over its
// WebSocket. Node 22+ only (global WebSocket and fetch); no npm packages.

import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, rmSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { join } from 'node:path';

const CANDIDATES = [
  process.env.CHROME_BIN,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
].filter(Boolean);

// Headless shells a Playwright install left behind (newest first). They are tried before the browsers above (a
// desktop Chrome's headless start can hang on its profile folders); CHROME_BIN, when set, is the only one tried.
function headlessShells() {
  const roots = [join(homedir(), 'Library', 'Caches', 'ms-playwright'), join(homedir(), '.cache', 'ms-playwright')];
  const found = [];
  for (const root of roots) {
    if (!existsSync(root)) continue;
    for (const d of readdirSync(root).filter((n) => n.startsWith('chromium_headless_shell-')).sort().reverse()) {
      for (const sub of ['chrome-headless-shell-mac-arm64', 'chrome-headless-shell-mac-x64', 'chrome-headless-shell-linux64']) {
        found.push(join(root, d, sub, 'chrome-headless-shell'));
      }
    }
  }
  return found;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Whether any process of the group `pgid` (a Chrome started as its own group) is still there.
function groupAlive(pgid) {
  try { process.kill(-pgid, 0); return true; } catch (e) { return e.code === 'EPERM'; }
}

export async function launch({ width = 1280, height = 900, scale = 3 } = {}) {
  const order = process.env.CHROME_BIN ? CANDIDATES : [...headlessShells(), ...CANDIDATES];
  const bin = order.find((p) => existsSync(p));
  if (!bin) throw new Error('no Chrome found; set CHROME_BIN');
  const profile = mkdtempSync(join(tmpdir(), 'shadcn-cdp-'));
  const proc = spawn(bin, [
    '--headless=new', '--use-mock-keychain', '--password-store=basic', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
    '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio',
    '--font-render-hinting=none', `--window-size=${width},${height}`, 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'], detached: true });
  const port = await new Promise((resolve, reject) => {
    let err = '';
    const timer = setTimeout(() => reject(new Error('Chrome did not open DevTools')), 20000);
    proc.stderr.on('data', (c) => {
      err += c;
      const m = err.match(/DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)\//);
      if (m) { clearTimeout(timer); resolve(m[1]); }
    });
    proc.once('exit', (code) => reject(new Error(`Chrome exited early (${code}): ${err}`)));
  });
  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const target = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0;
  const waiting = new Map();
  const listeners = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && waiting.has(msg.id)) {
      const { resolve, reject } = waiting.get(msg.id);
      waiting.delete(msg.id);
      msg.error ? reject(new Error(`${msg.error.message}`)) : resolve(msg.result);
    } else if (msg.method) {
      for (const l of listeners) l(msg);
    }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const n = ++id;
    waiting.set(n, { resolve, reject });
    ws.send(JSON.stringify({ id: n, method, params }));
  });
  const page = {
    send,
    on: (fn) => listeners.push(fn),
    async eval(expr) {
      const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
      return r.result.value;
    },
    async goto(url) {
      // A one-off listener, taken off again once the page has loaded.
      const loaded = new Promise((r) => {
        const once = (m) => {
          if (m.method !== 'Page.loadEventFired') return;
          const i = listeners.indexOf(once);
          if (i >= 0) listeners.splice(i, 1);
          r();
        };
        listeners.push(once);
      });
      await send('Page.navigate', { url });
      await loaded;
    },
    async size(w, h, s = scale) {
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: s, mobile: false });
    },
    // `beyond` false keeps the viewport as it is (a capture beyond it resizes it for a moment, which closes what
    // closes on a resize: a Radix select's content).
    async shot(clip, beyond = true) {
      const r = await send('Page.captureScreenshot', {
        format: 'png', captureBeyondViewport: beyond,
        ...(clip ? { clip: { ...clip, scale: 1 } } : {}),
      });
      return Buffer.from(r.data, 'base64');
    },
    // Chrome's helpers (renderer, GPU, network) write into the profile until they are gone, so the profile is removed
    // only once Chrome has closed itself and every process of its own group (it is started as one) has ended.
    async close() {
      const exited = proc.exitCode !== null || proc.signalCode !== null
        ? Promise.resolve()
        : new Promise((r) => proc.once('exit', r));
      try { await Promise.race([send('Browser.close'), sleep(2000)]); } catch {}
      try { ws.close(); } catch {}
      if (await Promise.race([exited.then(() => true), sleep(10000).then(() => false)]) === false) {
        proc.kill('SIGKILL');
        await exited;
      }
      // What is left of its group (helpers mid-exit): ended, and waited for.
      for (let i = 0; i < 100 && groupAlive(proc.pid); i++) {
        try { process.kill(-proc.pid, i < 50 ? 'SIGTERM' : 'SIGKILL'); } catch {}
        await sleep(50);
      }
      rmSync(profile, { recursive: true, force: true });
    },
  };
  await send('Page.enable');
  await send('Runtime.enable');
  await page.size(width, height, scale);
  return page;
}
