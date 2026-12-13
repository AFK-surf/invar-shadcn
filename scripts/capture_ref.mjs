#!/usr/bin/env node
// Capture the live reference of a shadcn/ui component from ui.shadcn.com: its full example page
// (`/preview/radix/<slug>-example`, the registry's Radix components in the Nova style on the neutral theme, set in
// Geist), and for every case of the slug (a control in a state) a 3x crop of the control alone on the theme's
// background, centred in the case's cell, with its computed styles and geometry (metrics.json). Plain Node 22+ and a
// local Chrome over the DevTools protocol; no npm packages.
//
//   node scripts/capture_ref.mjs --slug button [--theme light|dark|both] [--out <dir>] [--force] [--only <case-id>] [--clock <iso>] [--timezone <tz>]
//   node scripts/capture_ref.mjs --page /docs/components/button [--name button-page] [--theme ...] [--out <dir>]
//
// `--page`: a page of the documentation site itself (the showcase's reference): the window (1440 x 900) and the page
// down to 3000 points at 3x, and the shell's measures (page.json: the header, the sidebar and its links, the content
// column, the title and its description, the preview frame and its tabs, the table of contents), into <out>/<name>/<theme>/.
//
// `docs` (a slug's in its category's cases: `order`, every example of its documentation page
// `/docs/components/radix/<slug>` in the page's order, and `skip`, those not drawn here): each example drawn a case
// `docs-<name>`, the preview's stage as the page shows it, the parity's
// main reference (the documentation is what the showcase rebuilds one to one); the cases above are kept beside them.
//
// Output (default $HOME/.cache/invar-shadcn-ref/<slug>/<theme>/): <case>.png (the cell at 3x), metrics.json, and
// img/<case>-<n>.png: every <img> of the case's element as the browser draws it, alone (metrics.json's `images`: its
// source, box and styles), for the twin to draw the same picture. A capture already on disk is reused unless --force: taken once, compared many times.
// Cases come from scripts/shadcn_cases.mjs. The reference's typefaces (Geist 400 / 500 / 600, Geist Mono 400) are the
// files in packages/shadcn_showcase/fonts, which the parity cells (packages/shadcn_shots) and the site both load.

import { mkdirSync, existsSync, writeFileSync, readFileSync, renameSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch } from './cdp_lib.mjs';
import { CASES, QUERY, docsCases } from './shadcn_cases.mjs';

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
    else if (k === '--page') a.page = next();
    else if (k === '--name') a.name = next();
    else if (k === '--clock') a.clock = next();
    else if (k === '--timezone') a.timezone = next();
    else if (k === '--help' || k === '-h') a.help = true;
    else throw new Error(`unknown argument ${k}`);
  }
  return a;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Before any page script: the colour scheme (next-themes reads localStorage.theme) and, where a slug freezes its
// clock (date-sensitive components like Calendar), a fixed wall clock so `new Date()` and `Date.now()` are deterministic.
const initScript = (theme, clockIso) => {
  const fixedMs = clockIso ? Date.parse(clockIso) : null;
  if (clockIso && Number.isNaN(fixedMs)) throw new Error(`invalid --clock ISO date: ${clockIso}`);
  const clockSnippet = fixedMs == null ? '' : `
    const OrigDate = Date;
    const FIXED_MS = ${fixedMs};
    function FixedDate(...args) {
      if (!new.target) return new OrigDate(FIXED_MS).toString();
      if (args.length === 0) return new OrigDate(FIXED_MS);
      return new OrigDate(...args);
    }
    FixedDate.prototype = OrigDate.prototype;
    Object.setPrototypeOf(FixedDate, OrigDate);
    FixedDate.now = () => FIXED_MS;
    FixedDate.UTC = OrigDate.UTC;
    FixedDate.parse = OrigDate.parse;
    window.Date = FixedDate;
  `;
  return `(() => { try { localStorage.setItem('theme', ${JSON.stringify(theme)}); } catch {}${clockSnippet} })();`;
};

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
  window.__metrics = (el, standalone = false) => {
    const root = box(el);
    const rel = (b, origin = root) => ({ x: +(b.x - origin.x).toFixed(2), y: +(b.y - origin.y).toFixed(2), w: +b.w.toFixed(2), h: +b.h.toFixed(2) });
    const parts = [];
    // A sidebar scrolls behind its pinned header and footer. A DOM box beyond
    // the scrollport or a screen-reader-only label has no ink in the capture.
    const visibleInFrame = (c, b) => {
      if (b.w <= 1 && b.h <= 1) return false;
      for (let a = c.parentElement; a; a = a.parentElement) {
        const cs = getComputedStyle(a);
        const r = a.getBoundingClientRect();
        if (cs.overflowY !== 'visible' && (b.y >= r.bottom || b.y + b.h <= r.top)) return false;
        if (cs.overflowX !== 'visible' && (b.x >= r.right || b.x + b.w <= r.left)) return false;
      }
      return true;
    };
    const walk = (n, depth, origin = root) => {
      for (const c of n.children) {
        const cs = getComputedStyle(c);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
        const b = box(c);
        if (b.w <= 0.5) continue;
        // Child rectangles use the frame viewport. Move the measurement origin
        // into that viewport, including the frame border. Cross-origin frames
        // have no accessible contentDocument.
        if (c.tagName === 'IFRAME' && c.contentDocument?.body) {
          walk(c.contentDocument.body, 0, { x: origin.x - b.x - c.clientLeft, y: origin.y - b.y - c.clientTop });
          continue;
        }
        if (origin !== root || standalone) {
          if (!visibleInFrame(c, b)) continue;
          if (b.x + b.w <= origin.x || b.x >= origin.x + root.w || b.y + b.h <= origin.y || b.y >= origin.y + root.h) continue;
          if (c.matches('button, a[href], input, [role=button]')) {
            parts.push({ kind: 'control', slot: c.getAttribute('data-slot'), box: rel(b, origin), label: c.getAttribute('aria-label') || own(c) });
          }
        }
        if (c.tagName.toLowerCase() === 'svg') {
          parts.push({ kind: 'icon', cls: String(c.getAttribute('class') || ''), box: rel(b, origin), color: cs.color });
          continue;
        }
        const words = [...c.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
        const s = style(c);
        if (words) parts.push({ kind: 'text', text: c.textContent.trim(), box: rel(b, origin), fontSize: s.fontSize, fontWeight: s.fontWeight, lineHeight: s.lineHeight, color: s.color });
        else if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.borderWidth > 0 || s.boxShadow !== 'none') parts.push({ kind: 'surface', slot: c.getAttribute('data-slot') || c.tagName.toLowerCase(), box: rel(b, origin), ...s });
        if (depth < (origin === root && !standalone ? 10 : 32)) walk(c, depth + 1, origin);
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
    return [...e.querySelectorAll('img')].filter((img) => img.complete && img.naturalWidth > 0 && img.getClientRects().length > 0).map((img, n) => {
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

// A documentation page's previews (its ComponentPreviews), the n-th the page's n-th example: `docs.order` lists them
// all, in the page's order, as its .mdx names them (a collapsed preview shows its code's first lines only, and an
// example's function is not always named after its file: the order is what says which preview it is).
const DOCS_HELPERS = `(() => {
  const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  window.__docsPreviews = () => [...document.querySelectorAll('[data-slot=component-preview]')];
  window.__docsNamed = (n) => { const p = window.__docsPreviews()[n]; const code = p && p.querySelector('[data-slot=code]');
    const m = ((code && code.textContent) || '').match(/function ([A-Z][A-Za-z0-9]*)/); return m ? norm(m[1]) : ''; };
  window.__norm = norm;
  return true;
})()`;

function docsUrl(slug) {
  return `https://ui.shadcn.com/docs/components/radix/${slug}`;
}

function previewUrl(slug, docs, name) {
  const view = docs.views?.[name];
  if (view) return view.startsWith('/') ? pageUrl(view) : `https://ui.shadcn.com/view/new-york-v4/${view}`;
  return docs.viewBase ? `${docs.viewBase}/${name}` : (docs.url || docsUrl(slug));
}

// A docs case: the stage of the documentation page's preview of example `name` (`[data-slot=preview]`, the example as
// the page shows it, without its frame or its code), taken whole at its own size: the twin draws the same example
// function in a stage of that size (packages/shadcn_examples' `stage`).
async function runDocsCase(page, slug, theme, name, docs, n) {
  // A guide can also show standalone registry examples. Keep their names
  // out of the preview count and the positional lookup on the docs page.
  const order = docs.order.filter((key) => !docs.views?.[key]);
  n = docs.order.slice(0, n).filter((key) => !docs.views?.[key]).length;
  const isView = Boolean(docs.viewBase || docs.views?.[name]);
  // The Typography page now redirects to Typeset and its RTL view is gone.
  // See docs/parity/surfaces.md for the pinned upstream server render.
  const archived = name === 'typography-rtl' && process.env.SHADCN_TYPOGRAPHY_RTL;
  const url = archived ? docsUrl('direction') : previewUrl(slug, docs, name);
  const sel = archived ? '[data-slot=preview][data-lang=ar] .preview' : isView ? 'div.bg-background' : (docs.selector || '[data-slot=component-preview]');
  await page.goto(url);
  await page.eval('document.fonts.ready.then(() => true)');
  await page.eval(`new Promise((r) => { const t0 = performance.now(); const tick = () => document.querySelector(${JSON.stringify(sel)}) || performance.now() - t0 > 10000 ? r(true) : requestAnimationFrame(tick); tick(); })`);
  await sleep(900);
  const dark = await page.eval('document.documentElement.classList.contains("dark")');
  if (dark !== (theme === 'dark')) throw new Error(`${slug} docs ${theme}: the page is not ${theme}`);
  await page.eval(HELPERS);
  let target;
  if (archived) {
    const source = readFileSync(archived, 'utf8');
    if (createHash('sha256').update(source).digest('hex') !== 'cf11123f6613bc1eb4628b15243410faea3100bdd0d6b4ea8e1affa20437e195') {
      throw new Error('expected the c666d3cf Arabic TypographyRtl server render');
    }
    // Both MDX previews request the same auto-height frame and default language.
    target = `document.querySelector('[data-slot=preview][data-lang=ar]')`;
    await page.eval(`(async () => {
      const stage = ${target}.querySelector('.preview.h-auto');
      stage.innerHTML = ${JSON.stringify(source)};
      const title = stage.querySelector('h1');
      if (stage.offsetWidth !== 638 || getComputedStyle(title).fontSize !== '36px' ||
          !getComputedStyle(title).fontFamily.includes('Arabic')) throw new Error('unexpected RTL typography styles');
      await document.fonts.ready;
    })()`);
  } else if (name === 'sidebar-rtl') {
    // The registry view owns both its selector and its fixed sidebar. Keep the full viewport.
    target = `document.querySelector('body > div.bg-background')`;
    const ready = await page.eval(`Boolean(${target}?.querySelector('[data-slot=sidebar-menu-button]'))`);
    if (!ready) throw new Error('missing sidebar-rtl menu');
  } else if (isView) {
    // Match shadcn_examples::stage / docs_case (638 x 288, or h-auto when listed in docs.autoHeight, 40 pt padding) on standalone /view/new-york-v4/<name> pages.
    const autoHeight = Boolean(docs.autoHeight && docs.autoHeight.includes(name));
    await page.eval(`(() => {
      const el = document.querySelector('div.bg-background');
      if (!el) throw new Error('missing div.bg-background');
      const selector = ${JSON.stringify(docs.viewSelector || '')};
      if (selector) {
        const plot = el.querySelector(selector);
        if (!plot) throw new Error('missing ' + selector);
        plot.style.cssText += 'width:100%;height:100%;max-height:none;max-width:none;aspect-ratio:auto';
        el.replaceChildren(plot);
      }
      el.style.width = '638px';
      el.style.height = ${autoHeight ? "'auto'" : `'${docs.viewHeight || 288}px'`};
      el.style.minHeight = ${autoHeight ? "'0px'" : `'${docs.viewHeight || 288}px'`};
      el.style.padding = '40px';
      el.style.display = 'flex';
      el.style.flexDirection = 'column';
      el.style.alignItems = 'center';
      el.style.justifyContent = ${autoHeight ? "'flex-start'" : "'center'"};
      el.style.boxSizing = 'border-box';
      return true;
    })()`);
    await sleep(docs.viewSelector ? 1800 : 120);
    target = `document.querySelector('div.bg-background')`;
  } else {
    await page.eval(DOCS_HELPERS);
    const count = await page.eval(`document.querySelectorAll(${JSON.stringify(sel)}).length`);
    if (n < 0 || count !== order.length) throw new Error(`docs-${name}: the page has ${count} previews, the order ${order.length} (${url})`);
    target = docs.selector
      ? `document.querySelectorAll(${JSON.stringify(sel)})[${n}]`
      : `window.__docsPreviews()[${n}].querySelector('[data-slot=preview]')`;
  }
  await page.eval(`(() => { ${target}.scrollIntoView({ block: 'center' }); return true; })()`);
  await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 2, y: 2 });
  await sleep(400);
  // Recharts lays out the legend before animating the two series. A loaded grid alone is an empty reference.
  if (name.startsWith('chart-example')) {
    await page.eval(`new Promise((resolve, reject) => {
      const chart = ${target};
      const bars = () => [...chart.querySelectorAll('.recharts-bar-rectangle path')];
      const timeout = setTimeout(() => { observer.disconnect(); reject(new Error('chart bars did not settle')); }, 10000);
      let settled;
      const changed = () => {
        clearTimeout(settled);
        const paths = bars();
        if (paths.length === 12 && paths.every(p => p.getBBox().height > 0)) {
          settled = setTimeout(() => { observer.disconnect(); clearTimeout(timeout); resolve(true); }, 250);
        }
      };
      const observer = new MutationObserver(changed);
      observer.observe(chart, { subtree: true, childList: true, attributes: true, attributeFilter: ['d'] });
      changed();
    })`);
  }
  if (name === 'sidebar-demo') {
    await page.eval(`(async () => {
      const frame = ${target}.querySelector('iframe');
      const ready = () => frame.contentDocument?.querySelector('[data-slot=sidebar-menu-button]');
      const start = performance.now();
      while (!ready()) {
        if (performance.now() - start > 10000) throw new Error('sidebar frame did not load');
        await new Promise(requestAnimationFrame);
      }
      await frame.contentDocument.fonts.ready;
      await Promise.all([...frame.contentDocument.images].map(img => img.decode()));
    })()`);
  }
  const metrics = await page.eval(`(() => window.__metrics(${target}, ${name === 'sidebar-rtl'}))()`);
  if ((name === 'sidebar-demo' || name === 'sidebar-rtl') && !['text', 'icon', 'control'].every(kind => metrics.parts.some(p => p.kind === kind))) {
    throw new Error('missing sidebar frame metrics');
  }
  const rect = await page.eval(`(() => {
    const e = ${target};
    window.__isolate([e], []);
    const b = e.getBoundingClientRect();
    return [b.x, b.y, b.width, b.height, window.scrollX, window.scrollY];
  })()`);
  await sleep(120);
  const x = Math.round(rect[0] * SCALE) / SCALE;
  const y = Math.round(rect[1] * SCALE) / SCALE;
  const w = Math.round(rect[2] * SCALE) / SCALE;
  const h = Math.round(rect[3] * SCALE) / SCALE;
  // These charts fit in the viewport. A beyond-viewport capture can restart the
  // responsive layout and leave just the grid and legend after the bars settled.
  if (name === 'sidebar-rtl' && (w !== 1024 || h !== 768)) throw new Error(`sidebar-rtl: unexpected viewport ${w}x${h}`);
  const png = await page.shot({ x: x + rect[4], y: y + rect[5], width: w, height: h }, name !== 'sidebar-rtl' && !name.startsWith('chart-example'));
  if (archived) metrics.source = { revision: 'c666d3cf', file: 'apps/v4/examples/radix/typography-rtl.tsx', frame: url };
  metrics.cell = { w, h, controlAt: { x: 0, y: 0 }, laidAt: { x: 0, y: 0 } };
  const images = await imagesOf(page, target, true);
  metrics.images = images.map(({ png: _, ...meta }) => meta);
  return { png, metrics, images: images.map((i) => i.png) };
}

function pageUrl(example) {
  if (example.startsWith('/')) return `https://ui.shadcn.com${example}`;
  return `https://ui.shadcn.com/preview/radix/${example}?${QUERY}`;
}

async function load(page, example, theme, retries = 2) {
  await page.goto(pageUrl(example));
  await page.eval('document.fonts.ready.then(() => true)');
  const isDocs = example.startsWith('/');
  const waitSel = isDocs ? '[data-slot=component-preview]' : '[data-slot=example]';
  await page.eval(`new Promise((r) => { const t0 = performance.now(); const tick = () => document.querySelector('${waitSel}') || performance.now() - t0 > 10000 ? r(true) : requestAnimationFrame(tick); tick(); })`);
  await sleep(700);
  const ok = await page.eval(`({ style: document.body.className, dark: document.documentElement.classList.contains('dark'), font: getComputedStyle(document.body).fontFamily })`);
  if (!ok.style && retries > 0 && !(await page.eval(`!!document.querySelector('${waitSel}')`))) {
    process.stderr.write(`  ${example} ${theme}: empty page, reloading (${retries} left)\n`);
    return load(page, example, theme, retries - 1);
  }
  if ((!isDocs && !/style-nova/.test(ok.style)) || ok.dark !== (theme === 'dark')) {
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
  const previous = opts.previous || {};
  const clock = opts.clock || spec.clock || null;
  const timezone = opts.timezone || spec.timezone || (clock ? 'UTC' : null);
  const page = await launch({ width: 1280, height: 900, scale: SCALE });
  try {
    if (timezone) await page.send('Emulation.setTimezoneOverride', { timezoneId: timezone });
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: initScript(theme, clock) });
    await page.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
    const info = spec.example ? await load(page, spec.example, theme) : { style: 'docs', dark: theme === 'dark' };
    const docs = spec.docs || { order: [], skip: [] };
    const dUrl = docs.viewBase || docs.url || docsUrl(slug);
    const out = { slug, theme, url: spec.example ? pageUrl(spec.example) : dUrl, page: info, ...(clock ? { clock, timezone } : {}), capturedAt: new Date().toISOString(), cases: { ...previous } };
    // Publish a case only after its PNG and any image assets have been written.
    const checkpoint = () => {
      const tmp = metricsPath + '.' + process.pid + '.tmp';
      writeFileSync(tmp, JSON.stringify(out, null, 2));
      renameSync(tmp, metricsPath);
    };
    for (const { name, index, id } of docsCases(docs)) {
      if (opts.only ? id !== opts.only : previous[id]) continue;
      try {
        if (name === 'sidebar-rtl') await page.size(1024, 768, SCALE);
        const { png, metrics, images } = await runDocsCase(page, slug, theme, name, docs, index);
        writeFileSync(join(outDir, `${id}.png`), png);
        if (images.length) mkdirSync(join(outDir, 'img'), { recursive: true });
        images.forEach((img, n) => writeFileSync(join(outDir, 'img', `${id}-${n}.png`), img));
        out.cases[id] = { note: `the documentation page's preview of ${name}`, forced: null, docs: name, url: previewUrl(slug, docs, name), ...metrics };
        process.stderr.write(`  ${slug}/${theme}/${id}: ${metrics.cell.w}x${metrics.cell.h}\n`);
      } catch (e) {
        out.cases[id] = { error: String(e.message || e) };
        process.stderr.write(`  ${slug}/${theme}/${id}: FAILED ${e.message}\n`);
      }
      if (name === 'sidebar-rtl') await page.size(1280, 900, SCALE);
      checkpoint();
    }
    for (const c of spec.cases) {
      if (opts.only ? c.id !== opts.only : previous[c.id]) continue;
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
      checkpoint();
    }
    return out;
  } finally {
    await page.close();
  }
}


// The shell's measures of a documentation page: each part found by what it is (a landmark, a heading, a tab list),
// its box and the styles that set its look.
const PAGE_MEASURES = `(() => {
  const box = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return { x: r.x + scrollX, y: r.y + scrollY, w: r.width, h: r.height, fontSize: cs.fontSize, lineHeight: cs.lineHeight,
      fontWeight: cs.fontWeight, letterSpacing: cs.letterSpacing, color: cs.color, background: cs.backgroundColor,
      border: cs.borderTopWidth + ' ' + cs.borderTopColor, radius: cs.borderTopLeftRadius, padding: cs.padding,
      text: (el.innerText || '').trim().split('\\n')[0].slice(0, 80) }; };
  const q = (s) => document.querySelector(s);
  const all = (s) => [...document.querySelectorAll(s)];
  const sideLinks = all('aside a, [data-slot=sidebar] a').slice(0, 12).map(box);
  const tocLinks = all('[data-slot=toc] a, nav[aria-label*="contents" i] a, .toc a').slice(0, 8).map(box);
  const tabs = all('[role=tablist]').slice(0, 2).map((t) => ({ list: box(t), tabs: [...t.querySelectorAll('[role=tab]')].map(box) }));
  const h1 = q('main h1, h1');
  return {
    viewport: { w: innerWidth, h: innerHeight }, docHeight: document.documentElement.scrollHeight,
    header: box(q('header')), sidebar: box(q('aside') || q('[data-slot=sidebar]')), sideLinks,
    main: box(q('main')), article: box(h1 && h1.parentElement ? h1.closest('div[class*=max-w], article, main > div') : null),
    breadcrumb: box(q('nav[aria-label=breadcrumb], [data-slot=breadcrumb]')),
    h1: box(h1), lead: box(h1 && h1.parentElement ? h1.parentElement.querySelector('p') : null),
    h2: all('main h2').slice(0, 6).map(box), tabs,
    preview: all('[data-slot=tabs-content], [role=tabpanel]').slice(0, 3).map(box),
    toc: box(q('[data-slot=toc]') || q('nav[aria-label*="contents" i]')), tocLinks,
    search: box(q('header button[class*=search], header [data-slot=command-trigger], header button')),
  };
})()`;

async function capturePage(path, name, theme, outRoot, force) {
  const dir = join(outRoot, name, theme);
  if (!force && existsSync(join(dir, 'page.json'))) {
    process.stderr.write(`${name} ${theme}: cached at ${dir} (--force to take it again)\n`);
    return { theme, dir, cached: true };
  }
  mkdirSync(dir, { recursive: true });
  const page = await launch({ width: 1440, height: 900, scale: SCALE });
  try {
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: initScript(theme) });
    const url = `https://ui.shadcn.com${path}`;
    await page.goto(url);
    await page.eval('document.fonts.ready.then(() => true)');
    await sleep(1500);
    const dark = await page.eval('document.documentElement.classList.contains("dark")');
    if (dark !== (theme === 'dark')) throw new Error(`${path} ${theme}: the page is not ${theme}`);
    const m = await page.eval(PAGE_MEASURES);
    writeFileSync(join(dir, 'window.png'), await page.shot({ x: 0, y: 0, width: 1440, height: 900 }, false));
    const h = Math.min(m.docHeight, 3000);
    writeFileSync(join(dir, 'page.png'), await page.shot({ x: 0, y: 0, width: 1440, height: h }, true));
    writeFileSync(join(dir, 'page.json'), JSON.stringify({ url, theme, capturedAt: new Date().toISOString(), ...m }, null, 2));
    return { theme, dir };
  } finally {
    await page.close();
  }
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  if (a.page) {
    const name = a.name || a.page.replace(/^\/+|\/+$/g, '').replace(/[^a-z0-9]+/gi, '-') || 'home';
    const themes = a.theme === 'both' ? ['light', 'dark'] : [a.theme];
    const results = [];
    for (const theme of themes) results.push(await capturePage(a.page, name, theme, a.out || join(ROOT, 'pages'), a.force));
    process.stdout.write(JSON.stringify({ ok: true, page: a.page, results }, null, 2) + '\n');
    return;
  }
  if (a.help || !a.slug) {
    process.stdout.write(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 14).map((l) => l.replace(/^\/\/ ?/, '')).join('\n') + '\n');
    process.exit(a.help ? 0 : 2);
  }
  const themes = a.theme === 'both' ? ['light', 'dark'] : [a.theme];
  const results = [];
  for (const theme of themes) {
    const dir = a.out ? join(a.out, a.slug, theme) : join(ROOT, a.slug, theme);
    const previous = {};
    const spec = CASES[a.slug];
    const path = join(dir, 'metrics.json');
    if (spec && (!a.force || a.only) && existsSync(path)) {
      const cached = JSON.parse(readFileSync(path, 'utf8'));
      const all = [...docsCases(spec.docs || { order: [], skip: [] }), ...spec.cases];
      for (const { id } of all) {
        const cell = cached.cases?.[id];
        if (cached.slug === a.slug && cached.theme === theme && cell && !cell.error &&
            existsSync(join(dir, id + '.png')) &&
            (cell.images || []).every((_, n) => existsSync(join(dir, 'img', id + '-' + n + '.png')))) {
          previous[id] = cell;
        }
      }
      if (!a.only && Object.keys(previous).length === all.length) {
        process.stderr.write(`${a.slug} ${theme}: cached at ${dir} (--force to take it again)\n`);
        results.push({ theme, dir, cached: true });
        continue;
      }
    }
    const out = await captureTheme(a.slug, theme, dir, { only: a.only, previous });
    const failed = Object.entries(out.cases).filter(([, v]) => v.error).map(([k]) => k);
    results.push({ theme, dir, cases: Object.keys(out.cases).length, failed });
  }
  process.stdout.write(JSON.stringify({ ok: results.every((r) => !r.failed || r.failed.length === 0), slug: a.slug, results }, null, 2) + '\n');
}

main().catch((e) => { process.stderr.write(String(e.stack || e) + '\n'); process.exit(1); });
