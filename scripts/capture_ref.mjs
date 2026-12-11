#!/usr/bin/env node
// Capture the live reference of a shadcn/ui component from ui.shadcn.com: its full example page
// (`/preview/radix/<slug>-example`, the registry's Radix components in the Nova style on the neutral theme, set in
// Geist), and for every case of the slug (a control in a state) a 3x crop of the control alone on the theme's
// background, centred in the case's cell, with its computed styles and geometry (metrics.json). Plain Node 22+ and a
// local Chrome over the DevTools protocol; no npm packages.
//
//   node scripts/capture_ref.mjs --slug button [--theme light|dark|both] [--out <dir>] [--force] [--only <case-id>]
//
// Output (default $HOME/.cache/invar-shadcn-ref/<slug>/<theme>/): <case>.png (the cell at 3x), metrics.json, and
// img/<case>-<n>.png: every <img> of the case's element as the browser draws it, alone (metrics.json's `images`: its
// source, box and styles), for the twin to draw the same picture. A capture already on disk is reused unless --force: taken once, compared many times.
// Cases come from scripts/shadcn_cases.mjs. The reference's typeface (Geist 400 / 500 / 600) is kept in
// $HOME/.cache/invar-shadcn-ref/fonts for the Invar parity cells (packages/shadcn_shots).

import { mkdirSync, existsSync, writeFileSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch } from './cdp_lib.mjs';
import { CASES, QUERY } from './shadcn_cases.mjs';

const SCALE = 3;
const ROOT = join(homedir(), '.cache', 'invar-shadcn-ref');

function parseArgs(argv) {
  const a = { theme: 'both', force: false };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => argv[++i];
    if (k === '--slug') a.slug = next();
    else if (k === '--theme') a.theme = next();
    else if (k === '--out') a.out = next();
    else if (k === '--only') a.only = next();
    else if (k === '--force') a.force = true;
    else if (k === '--help' || k === '-h') a.help = true;
    else throw new Error(`unknown argument ${k}`);
  }
  return a;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Before any page script: the colour scheme (next-themes reads localStorage.theme).
const initScript = (theme) => `(() => { try { localStorage.setItem('theme', ${JSON.stringify(theme)}); } catch {} })();`;

// Page-side helpers, installed once per load.
const HELPERS = `(() => {
  // Shown: drawn, with some size each way and more than a point one way. A screen reader's 1 x 1 copy (sr-only, a
  // hidden native select) is not; a 1 pt rule or handle (a Resizable's, a Separator) is.
  const vis = (el) => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    return cs.visibility !== 'hidden' && cs.display !== 'none' && r.width > 0.5 && r.height > 0.5 && Math.max(r.width, r.height) > 1.5; };
  const own = (el) => (el.innerText || '').split('\\n').map((s) => s.trim()).filter(Boolean)[0] || '';
  const exampleOf = (title) => [...document.querySelectorAll('[data-slot=example]')].find((e) => {
    const t = e.firstElementChild; return t && t.getAttribute('data-slot') !== 'example-content' && t.textContent.trim() === title; });
  window.__find = (spec) => {
    const scope = spec.example ? exampleOf(spec.example) : document;
    if (!scope) return null;
    const all = [...scope.querySelectorAll(spec.sel || 'button')];
    const hits = all.filter((el) => (spec.text == null || own(el) === spec.text || el.getAttribute('aria-label') === spec.text || el.getAttribute('placeholder') === spec.text) && (spec.hidden || vis(el)));
    return hits[spec.nth || 0] || null;
  };
  const px = (s) => parseFloat(s) || 0;
  const box = (el) => { const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; };
  const style = (el) => { const c = getComputedStyle(el); return {
    width: px(c.width), height: px(c.height),
    padding: [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft].map(px),
    borderRadius: c.borderTopLeftRadius, borderWidth: px(c.borderTopWidth), borderColor: c.borderTopColor,
    backgroundColor: c.backgroundColor, color: c.color, opacity: c.opacity, fontFamily: c.fontFamily,
    fontSize: px(c.fontSize), fontWeight: c.fontWeight, letterSpacing: c.letterSpacing, lineHeight: c.lineHeight,
    boxShadow: c.boxShadow, gap: c.columnGap, transform: c.transform } };
  window.__metrics = (el) => {
    const root = box(el);
    const rel = (b) => ({ x: +(b.x - root.x).toFixed(2), y: +(b.y - root.y).toFixed(2), w: +b.w.toFixed(2), h: +b.h.toFixed(2) });
    const parts = [];
    const walk = (n, depth) => {
      for (const c of n.children) {
        const cs = getComputedStyle(c);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
        if (c.getBoundingClientRect().width <= 0.5) continue;
        if (c.tagName.toLowerCase() === 'svg') {
          parts.push({ kind: 'icon', cls: String(c.getAttribute('class') || ''), box: rel(box(c)), color: cs.color });
          continue;
        }
        const words = [...c.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
        const s = style(c);
        if (words) parts.push({ kind: 'text', text: c.textContent.trim(), box: rel(box(c)), fontSize: s.fontSize, fontWeight: s.fontWeight, lineHeight: s.lineHeight, color: s.color });
        else if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.borderWidth > 0 || s.boxShadow !== 'none') parts.push({ kind: 'surface', slot: c.getAttribute('data-slot') || c.tagName.toLowerCase(), box: rel(box(c)), ...s });
        if (depth < 10) walk(c, depth + 1);
      }
    };
    walk(el, 0);
    // The element's own words (a button's label is a text node of the button itself).
    if ([...el.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim())) {
      const r = document.createRange();
      const t = [...el.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim());
      r.selectNodeContents(t);
      const b = r.getBoundingClientRect();
      parts.push({ kind: 'text', text: t.textContent.trim(), box: rel({ x: b.x, y: b.y, w: b.width, h: b.height }) });
    }
    return { box: { w: +root.w.toFixed(2), h: +root.h.toFixed(2) }, style: style(el), parts,
      slot: el.getAttribute('data-slot'), dataset: { ...el.dataset }, disabled: !!el.disabled,
      focusVisible: el.matches(':focus-visible') };
  };
  window.__isolate = (els, keep) => {
    // What is captured alone on the theme's background: everything hidden but the kept elements (and what they hold),
    // the page's own ground the theme's background. Hidden is not drawn yet still laid out, so nothing moves.
    const st = document.createElement('style');
    st.textContent = 'html{background:var(--background)!important}body{visibility:hidden!important;background:transparent!important}' +
      '.iso-keep{visibility:visible!important}nextjs-portal,[data-tailwind-indicator]{display:none!important}';
    document.head.appendChild(st);
    for (const el of [...els, ...keep.flatMap((s) => [...document.querySelectorAll(s)])]) if (el) el.classList.add('iso-keep');
  };
  return true;
})()`;

async function runCase(page, c) {
  const ctl = { ...c.find };
  const at = async (spec) => {
    const r = await page.eval(`(() => { const e = window.__find(${JSON.stringify(spec)}); if (!e) return null; e.scrollIntoView({ block: 'center' }); const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; })()`);
    if (!r) throw new Error(`${c.id}: nothing matches ${JSON.stringify(spec)}`);
    return r;
  };
  const mouse = (type, x, y) => page.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1, buttons: type === 'mouseReleased' ? 0 : 1 });
  const key = async (k, code, keyCode, text) => {
    await page.send('Input.dispatchKeyEvent', { type: text ? 'keyDown' : 'rawKeyDown', key: k, code, windowsVirtualKeyCode: keyCode, text });
    await page.send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: keyCode });
  };
  await at(ctl);
  for (const step of c.steps || []) {
    if (step.wait) await sleep(step.wait);
    if (step.click) {
      const [x, y] = await at(step.click === true ? ctl : step.click);
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
      await mouse('mousePressed', x, y);
      await mouse('mouseReleased', x, y);
      if (!step.stay) await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 2, y: 2 });
    }
    if (step.hover) {
      const [x, y] = await at(step.hover === true ? ctl : step.hover);
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    }
    if (step.focus) {
      // Keyboard modality first (a Shift press), then focus: :focus-visible follows the keyboard.
      await key('Shift', 'ShiftLeft', 16);
      await page.eval(`(() => { const e = window.__find(${JSON.stringify(step.focus === true ? ctl : step.focus)}); e.focus(); return true; })()`);
    }
    if (step.key) await key(...step.key);
    if (step.eval) await page.eval(`(() => { ${step.eval}; return true; })()`);
    if (step.type) await page.send('Input.insertText', { text: step.type });
    if (step.attr) {
      const [name, value] = step.attr;
      await page.eval(`(() => { const e = window.__find(${JSON.stringify({ ...ctl, hidden: true })}); if (${JSON.stringify(value)} === null) e.removeAttribute(${JSON.stringify(name)}); else e.setAttribute(${JSON.stringify(name)}, ${JSON.stringify(value)}); return true; })()`);
    }
    if (step.until) {
      const t0 = Date.now();
      for (;;) {
        if (await page.eval(`!!(${step.until})`)) break;
        if (Date.now() - t0 > (step.timeout || 8000)) throw new Error(`${c.id}: timed out waiting for ${step.until}`);
        await sleep(30);
      }
    }
  }
  // The element measured: the control, or `target` (a portal's content) once it shows.
  const target = c.target ? `document.querySelector(${JSON.stringify(c.target)})` : `window.__find(${JSON.stringify({ ...ctl, hidden: true })})`;
  // Settle: its box unchanged over a few frames (animations at rest).
  let last = '';
  let same = 0;
  const t0 = Date.now();
  while (same < 4 && Date.now() - t0 < 5000) {
    await sleep(60);
    const now = await page.eval(`(() => { const e = ${target}; if (!e) return 'none'; const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map((v) => v.toFixed(2)).join(',') + getComputedStyle(e).opacity; })()`);
    same = now === last ? same + 1 : 0;
    last = now;
  }
  await sleep(c.shotDelay ?? 150);
  const metrics = await page.eval(`(() => { const e = ${target}; return window.__metrics(e); })()`);
  const rect = await page.eval(`(() => {
    const e = ${target};
    const els = [e${c.union ? `, document.querySelector(${JSON.stringify(c.union)})` : ''}].filter(Boolean);
    window.__isolate(els, ${JSON.stringify(c.keep || [])});
    const b = e.getBoundingClientRect();
    let x0 = b.x, y0 = b.y, x1 = b.right, y1 = b.bottom;
    ${c.union ? `const u = document.querySelector(${JSON.stringify(c.union)}).getBoundingClientRect(); x0 = Math.min(x0, u.x); y0 = Math.min(y0, u.y); x1 = Math.max(x1, u.right); y1 = Math.max(y1, u.bottom);` : ''}
    return [b.x, b.y, b.width, b.height, x0, y0, x1 - x0, y1 - y0, window.scrollX, window.scrollY];
  })()`);
  await sleep(120);
  const [cw, ch] = c.cell;
  // The cell centred on the captured region, snapped to device pixels; `anchor` 'top' puts the region's top `pad` in.
  const cx = rect[4] + rect[6] / 2;
  const cy = rect[5] + rect[7] / 2;
  const x = Math.round((cx - cw / 2) * SCALE) / SCALE;
  const y = c.anchor === 'top' ? Math.round((rect[5] - (c.pad ?? 16)) * SCALE) / SCALE : Math.round((cy - ch / 2) * SCALE) / SCALE;
  // The clip is in the document's coordinates: the page's scroll added back.
  const png = await page.shot({ x: x + rect[8], y: y + rect[9], width: cw, height: ch }, !c.inViewport);
  // Where the control is in the cell: drawn (`controlAt`: Chrome paints a box at its layout position rounded to a whole
  // CSS pixel, a progress bar laid out at y 255.5 drawn from 256) and laid out (`laidAt`: where its words are set from,
  // which Chrome does not round).
  metrics.cell = {
    w: cw, h: ch,
    controlAt: { x: +(Math.round(rect[0]) - x).toFixed(2), y: +(Math.round(rect[1]) - y).toFixed(2) },
    laidAt: { x: +(rect[0] - x).toFixed(2), y: +(rect[1] - y).toFixed(2) },
  };
  const images = await imagesOf(page, target, !c.inViewport);
  metrics.images = images.map(({ png: _, ...meta }) => meta);
  return { png, metrics, images: images.map((i) => i.png) };
}

// Every <img> the measured element holds, as the browser draws it (its own `filter` and `object-fit` with it), alone
// on a transparent ground and unclipped (its own corners and what holds it cut nothing: the twin cuts it with its own
// corners): a twin draws the same picture. Each with where it came from, its box (from the element's top left), and
// the styles the browser drew it by.
async function imagesOf(page, target, beyond) {
  const found = await page.eval(`(() => {
    const e = ${target};
    const root = e.getBoundingClientRect();
    return [...e.querySelectorAll('img')].filter((img) => img.complete && img.naturalWidth > 0).map((img, n) => {
      img.setAttribute('data-ref-img', String(n));
      const b = img.getBoundingClientRect();
      const cs = getComputedStyle(img);
      return { n, src: img.currentSrc || img.src, natural: [img.naturalWidth, img.naturalHeight],
        box: { x: +(b.x - root.x).toFixed(2), y: +(b.y - root.y).toFixed(2), w: +b.width.toFixed(2), h: +b.height.toFixed(2) },
        filter: cs.filter, objectFit: cs.objectFit, objectPosition: cs.objectPosition, borderRadius: cs.borderTopLeftRadius,
        opacity: cs.opacity };
    });
  })()`);
  if (!found.length) return [];
  await page.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  const out = [];
  try {
    for (const meta of found) {
      const r = await page.eval(`(() => {
        const st = document.createElement('style');
        st.id = 'ref-img-alone';
        st.textContent = 'html,body{background:transparent!important}*{visibility:hidden!important;overflow:visible!important;clip-path:none!important}' +
          '[data-ref-img="${meta.n}"]{visibility:visible!important;border-radius:0!important;opacity:1!important}';
        document.head.appendChild(st);
        const b = document.querySelector('[data-ref-img="${meta.n}"]').getBoundingClientRect();
        return [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height];
      })()`);
      await sleep(80);
      const png = await page.shot({ x: r[0], y: r[1], width: r[2], height: r[3] }, beyond);
      await page.eval(`(() => { document.getElementById('ref-img-alone').remove(); return true; })()`);
      out.push({ ...meta, png });
    }
  } finally {
    await page.send('Emulation.setDefaultBackgroundColorOverride', {});
  }
  return out;
}

function pageUrl(example) {
  return `https://ui.shadcn.com/preview/radix/${example}?${QUERY}`;
}

async function load(page, example, theme) {
  await page.goto(pageUrl(example));
  await page.eval('document.fonts.ready.then(() => true)');
  await page.eval(`new Promise((r) => { const t0 = performance.now(); const tick = () => document.querySelector('[data-slot=example]') || performance.now() - t0 > 10000 ? r(true) : requestAnimationFrame(tick); tick(); })`);
  await sleep(700);
  const ok = await page.eval(`({ style: document.body.className, dark: document.documentElement.classList.contains('dark'), font: getComputedStyle(document.body).fontFamily })`);
  if (!/style-nova/.test(ok.style) || ok.dark !== (theme === 'dark')) {
    throw new Error(`${example} ${theme}: the page is not Nova ${theme} (body "${ok.style}", dark ${ok.dark})`);
  }
  await page.eval(HELPERS);
  return ok;
}

async function captureTheme(slug, theme, outDir, opts) {
  const spec = CASES[slug];
  if (!spec) throw new Error(`no cases for ${slug} in scripts/shadcn_cases.mjs`);
  mkdirSync(outDir, { recursive: true });
  const metricsPath = join(outDir, 'metrics.json');
  const previous = existsSync(metricsPath) ? JSON.parse(readFileSync(metricsPath, 'utf8')).cases || {} : {};
  const page = await launch({ width: 1280, height: 900, scale: SCALE });
  try {
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: initScript(theme) });
    await page.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
    const info = await load(page, spec.example, theme);
    const out = { slug, theme, url: pageUrl(spec.example), page: info, capturedAt: new Date().toISOString(), cases: opts.only ? { ...previous } : {} };
    for (const c of spec.cases) {
      if (opts.only && c.id !== opts.only) continue;
      await load(page, spec.example, theme);
      try {
        const { png, metrics, images } = await runCase(page, c);
        writeFileSync(join(outDir, `${c.id}.png`), png);
        if (images.length) mkdirSync(join(outDir, 'img'), { recursive: true });
        images.forEach((img, n) => writeFileSync(join(outDir, 'img', `${c.id}-${n}.png`), img));
        out.cases[c.id] = { note: c.note || '', forced: c.forced || null, ...metrics };
        process.stderr.write(`  ${slug}/${theme}/${c.id}: ${metrics.box.w}x${metrics.box.h}\n`);
      } catch (e) {
        out.cases[c.id] = { error: String(e.message || e) };
        process.stderr.write(`  ${slug}/${theme}/${c.id}: FAILED ${e.message}\n`);
      }
    }
    writeFileSync(metricsPath, JSON.stringify(out, null, 2));
    return out;
  } finally {
    await page.close();
  }
}

// Geist's static faces and Geist Mono's as TrueType (what Core Text and the other hosts take; the files Google Fonts
// serves, unmodified, as the documentation site sets its code in), fetched once.
const FACES = [
  { family: 'Geist', file: 'Geist', weights: [400, 500, 600] },
  { family: 'Geist+Mono', file: 'GeistMono', weights: [400] },
];

async function ensureFonts(dir) {
  const want = FACES.flatMap((f) => f.weights.map((w) => `${f.file}-${w}.ttf`));
  if (want.every((n) => existsSync(join(dir, n)))) return;
  mkdirSync(dir, { recursive: true });
  for (const face of FACES) {
    if (face.weights.every((w) => existsSync(join(dir, `${face.file}-${w}.ttf`)))) continue;
    // A plain user agent is served TrueType rather than WOFF2.
    const cssRes = await fetch(`https://fonts.googleapis.com/css2?family=${face.family}:wght@${face.weights.join(';')}`, { headers: { 'user-agent': 'Wget/1.21' } });
    if (!cssRes.ok) throw new Error(`fonts: the stylesheet of ${face.family} answered ${cssRes.status}`);
    const css = await cssRes.text();
    for (const block of css.split('@font-face').slice(1)) {
      const w = (block.match(/font-weight:\s*(\d+)/) || [])[1];
      const url = (block.match(/url\(([^)]+)\)/) || [])[1];
      if (!w || !url) continue;
      const res = await fetch(url);
      if (!res.ok) throw new Error(`fonts: ${url} answered ${res.status}`);
      writeFileSync(join(dir, `${face.file}-${w}.ttf`), Buffer.from(await res.arrayBuffer()));
    }
  }
  const missing = want.filter((n) => !existsSync(join(dir, n)));
  if (missing.length) throw new Error(`fonts: ${missing.join(', ')} not fetched into ${dir}`);
  process.stderr.write(`fonts: Geist and Geist Mono kept in ${dir}\n`);
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  if (a.help || !a.slug) {
    process.stdout.write(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 14).map((l) => l.replace(/^\/\/ ?/, '')).join('\n') + '\n');
    process.exit(a.help ? 0 : 2);
  }
  await ensureFonts(join(ROOT, 'fonts'));
  const themes = a.theme === 'both' ? ['light', 'dark'] : [a.theme];
  const results = [];
  for (const theme of themes) {
    const dir = a.out ? join(a.out, a.slug, theme) : join(ROOT, a.slug, theme);
    if (!a.force && !a.only && existsSync(join(dir, 'metrics.json'))) {
      process.stderr.write(`${a.slug} ${theme}: cached at ${dir} (--force to take it again)\n`);
      results.push({ theme, dir, cached: true });
      continue;
    }
    const out = await captureTheme(a.slug, theme, dir, { only: a.only });
    const failed = Object.entries(out.cases).filter(([, v]) => v.error).map(([k]) => k);
    results.push({ theme, dir, cases: Object.keys(out.cases).length, failed });
  }
  process.stdout.write(JSON.stringify({ ok: results.every((r) => !r.failed || r.failed.length === 0), slug: a.slug, results }, null, 2) + '\n');
}

main().catch((e) => { process.stderr.write(String(e.stack || e) + '\n'); process.exit(1); });
