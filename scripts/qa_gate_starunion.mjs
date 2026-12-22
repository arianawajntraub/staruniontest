#!/usr/bin/env node
/**
 * Compuerta obligatoria de QA web — Star Union S.R.L.
 * Cero dependencias externas (Node 24 + WebSocket nativo + Google Chrome local via CDP).
 *
 * Modos:
 *   node scripts/qa_gate_starunion.mjs                  -> Estático + Git + Chrome real 375x812 y 1440x900
 *   node scripts/qa_gate_starunion.mjs --static-only    -> Solo chequeos estáticos, Git, ortografía y enlaces
 *   node scripts/qa_gate_starunion.mjs --update-baseline -> Actualiza scripts/qa_link_baseline.json si la corrida pasa (o con --static-only)
 */

import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import os from "node:os";
import { execFileSync, spawn } from "node:child_process";

const ROOT = process.cwd();
const BASELINE_PATH = path.join(ROOT, "scripts", "qa_link_baseline.json");
const CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

const RAW_ARGS = process.argv.slice(2);
const ARGS = new Set(RAW_ARGS);
const STATIC_ONLY = ARGS.has("--static-only");
const UPDATE_BASELINE = ARGS.has("--update-baseline");
const SHOT_ARG = RAW_ARGS.find((a) => a.startsWith("--screenshots="));
const SCREENSHOTS_DIR = SHOT_ARG ? path.resolve(SHOT_ARG.slice("--screenshots=".length)) : null;
const ONLY_ARG = RAW_ARGS.find((a) => a.startsWith("--only="));
const ONLY_SET = ONLY_ARG
  ? new Set(ONLY_ARG.slice("--only=".length).split(",").map((s) => s.trim()).filter(Boolean))
  : null;

const PUBLIC_PAGES = [
  "index.html",
  "certificacion-iso/index.html",
  "la-empresa/index.html",
  "cotizar/index.html",
  "postulaciones/index.html",
  "licitaciones-y-pliegos/index.html",
  "enlaces/index.html",
  "limpieza-industrial/index.html",
  "oficinas-corporativas/index.html",
  "universidades-y-clubes/index.html",
  "consorcios/index.html",
  "clinicas-y-hospitales/index.html",
  "grandes-superficies/index.html",
  "limpieza-en-altura/index.html",
  "servicios-especiales/index.html",
  "buenos-aires-amba/index.html",
  "bahia-blanca/index.html",
  "neuquen-vaca-muerta/index.html",
  "trelew/index.html",
  "puerto-madryn/index.html",
  "cobertura-y-operaciones-multi-sede/index.html",
  "cobertura-regional-unificada/index.html",
];

const EXTRA_STATIC_PAGES = ["dossier/index.html"];
const ALL_STATIC_PAGES = [...PUBLIC_PAGES, ...EXTRA_STATIC_PAGES];

const NON_STANDARD_NAV_PAGES = new Set([
  "cotizar/index.html",
  "postulaciones/index.html",
  "enlaces/index.html",
  "dossier/index.html",
]);

const BANNED_RULES = [
  [/\b0810\b/i, "0810"],
  [/4602-4906/, "4602-4906"],
  [/5263-0286/, "5263-0286"],
  [/2275-9369/, "2275-9369_visible"],
  [/\b5S\b/, "5S"],
  [/\bGMP\b/, "GMP"],
  [/\bBPM\b/, "BPM"],
  [/\bHACCP\b/, "HACCP"],
  [/LAV\/LUT/i, "LAV/LUT"],
  [/\bSENASA\b/, "SENASA"],
  [/\bARAA\b/, "ARAA"],
  [/tuv-iso-9001-qr\.png/i, "old_qr"],
  [/\+\s*de\s*500/i, "+ de 500"],
  [/\b2010\b/, "2010"],
  [/Cero Ausentismo/i, "Cero Ausentismo"],
  [/cabina de arenado/i, "cabina de arenado"],
  [/\bfranquicia\b/i, "franquicia"],
  [/\bAFIP\b/, "AFIP"],
  [/Juan\s+(?:A\.\s+)?Repetto/i, "Juan Repetto"],
  [/\bC1440\b/, "C1440"],
  [/\bPergamino\b/i, "Pergamino"],
  [/Chomba gris/i, "Chomba gris"],
  [/\bARCIEL\b/, "ARCIEL"],
  [/Referencias y Trayectoria Comprobable/, "TitleCase Referencias"],
];

const PROPER_AFTER_COLON = new Set([
  "Star", "Union", "Guaminí", "CABA", "GBA", "AMBA", "Argentina", "Buenos",
  "Bahía", "Neuquén", "Vaca", "Trelew", "Puerto", "Madryn", "La", "Plata",
  "Zárate", "Patagonia", "Chubut", "Río", "TÜV", "Rheinland", "ISO", "ARCA",
  "ART", "LCT", "SRT", "EPP", "GPS", "PDF", "WhatsApp", "Google", "LinkedIn",
  "Instagram", "Facebook", "YouTube", "Perfit", "Certipedia", "Cleany",
  "Hospital", "María", "Universidad", "Aeropuerto", "Parque", "Polo", "Toyota",
  "Bain", "New", "Biosidus", "Martín", "Gómez", "Ej", "B2B", "RRHH", "Compras",
  "Vista",
]);

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".pdf": "application/pdf",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".ttf": "font/ttf",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
};

function isExternalOrDynamic(ref) {
  return /^(https?:|mailto:|tel:|javascript:|data:|#|\$\{|\{\{)/i.test(ref);
}

function resolveLocal(pagePath, ref) {
  const clean = ref.split("?")[0].split("#")[0];
  if (!clean) return null;
  if (clean.startsWith("/")) {
    return path.normalize(clean.replace(/^\/+/, ""));
  }
  return path.normalize(path.join(path.dirname(pagePath), clean));
}

function runStaticGate() {
  const errors = [];
  const warnings = [];
  const linkCounts = {};

  // 1. JS syntax check
  const jsFile = "assets/js/starunion-b2b.js";
  try {
    execFileSync(process.execPath, ["--check", jsFile], { stdio: "pipe" });
  } catch (e) {
    errors.push(`JS_SYNTAX ${jsFile}: ${e.stderr?.toString().trim() || e.message}`);
  }

  // 2. Git tracked files
  let tracked = new Set();
  try {
    const out = execFileSync("git", ["ls-files"], { encoding: "utf8" });
    tracked = new Set(out.split(/\r?\n/).filter(Boolean));
  } catch (e) {
    warnings.push(`GIT_LS_FILES_SKIP: ${e.message}`);
  }

  // 3. Load link baseline
  let baseline = null;
  if (fs.existsSync(BASELINE_PATH)) {
    try {
      baseline = JSON.parse(fs.readFileSync(BASELINE_PATH, "utf8"));
    } catch (e) {
      errors.push(`BASELINE_PARSE_ERR: ${e.message}`);
    }
  }

  let jsonLdOk = 0;
  let navOk = 0;
  let navTotal = 0;

  for (const p of ALL_STATIC_PAGES) {
    const abs = path.join(ROOT, p);
    if (!fs.existsSync(abs)) {
      errors.push(`MISSING_PAGE ${p}`);
      continue;
    }
    const raw = fs.readFileSync(abs, "utf8");
    const isDossier = p === "dossier/index.html";
    const noComments = raw.replace(/<!--[\s\S]*?-->/g, "");
    const noScriptsNoStyles = noComments
      .replace(/<script[\s\S]*?<\/script>/gi, "")
      .replace(/<style[\s\S]*?<\/style>/gi, "");

    // Local <img src>, <source src>, <video poster>, <a href>
    const refPatterns = [
      { re: /<img[^>]+src=["']([^"']+)["']/gi, kind: "IMG" },
      { re: /<source[^>]+src=["']([^"']+)["']/gi, kind: "SOURCE" },
      { re: /<video[^>]+poster=["']([^"']+)["']/gi, kind: "POSTER" },
      { re: /<a[^>]+href=["']([^"']+)["']/gi, kind: "HREF" },
    ];
    for (const { re, kind } of refPatterns) {
      for (const m of noComments.matchAll(re)) {
        const ref = m[1].trim();
        if (isExternalOrDynamic(ref)) continue;
        const resolved = resolveLocal(p, ref);
        if (!resolved) continue;
        if (!fs.existsSync(path.join(ROOT, resolved))) {
          errors.push(`${kind}_404 ${p}: ${ref} -> ${resolved}`);
        } else if (tracked.size > 0 && !tracked.has(resolved) && !fs.statSync(path.join(ROOT, resolved)).isDirectory()) {
          errors.push(`UNTRACKED_IN_GIT ${p}: ${resolved}`);
        }
      }
    }

    // Link count regression
    const aCount = [...noComments.matchAll(/<a\b[^>]*href=["'][^"']+["']/gi)].length;
    linkCounts[p] = aCount;
    if (baseline && typeof baseline[p] === "number" && aCount < baseline[p] && !UPDATE_BASELINE) {
      errors.push(`LINK_REGRESSION ${p}: ${aCount} links (baseline ${baseline[p]})`);
    }

    // JSON-LD validation
    for (const m of raw.matchAll(/<script\s+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
      try {
        JSON.parse(m[1].trim());
        jsonLdOk++;
      } catch (e) {
        errors.push(`JSONLD_ERR ${p}: ${e.message}`);
      }
    }

    // Stray escaped quotes \" outside <script>
    const linesNoScript = raw.replace(/<script[\s\S]*?<\/script>/gi, (s) => "\n".repeat((s.match(/\n/g) || []).length)).split(/\r?\n/);
    linesNoScript.forEach((line, idx) => {
      if (line.includes('\\"')) {
        errors.push(`STRAY_ESCAPED_QUOTE ${p}:${idx + 1}: ${line.trim().slice(0, 100)}`);
      }
    });

    // Required head/meta tags
    if (!isDossier) {
      if (!raw.includes('lang="es-AR"')) errors.push(`MISSING_LANG ${p}`);
      if (!raw.includes('name="format-detection"')) errors.push(`MISSING_FORMAT_DETECTION ${p}`);
      if (!raw.includes("G-YDDJQHK8VC")) errors.push(`MISSING_GA4 ${p}`);
      if (!raw.includes("zwqttk7mln")) errors.push(`MISSING_CLARITY ${p}`);
    }

    // Mobile nav markup
    if (!NON_STANDARD_NAV_PAGES.has(p)) {
      navTotal++;
      const ok = [
        'id="mobile-nav-toggle"',
        'aria-expanded="false"',
        'data-icon="open"',
        'data-icon="close"',
        'id="mobile-nav-drawer"',
      ].every((k) => raw.includes(k));
      if (ok) navOk++;
      else errors.push(`NAV_MISSING ${p}`);
    }

    // font-light banned
    if (!isDossier) {
      const flCount = (raw.match(/\bfont-light\b/g) || []).length;
      if (flCount > 0) errors.push(`FONT_LIGHT ${p}: ${flCount}`);
    }

    // Inline pill <span> without box display
    if (!isDossier) {
      const spanLines = noScriptsNoStyles.split(/\r?\n/);
      spanLines.forEach((line, idx) => {
        for (const m of line.matchAll(/<span\s+[^>]*class="([^"]*)"[^>]*>([^<]{5,})<\/span>/g)) {
          const tokens = new Set(m[1].split(/\s+/));
          const hasBg = [...tokens].some((t) => t.startsWith("bg-"));
          const hasPad = [...tokens].some((t) => t.startsWith("px-") || t.startsWith("p-") || t.startsWith("py-"));
          const hasBox = ["inline-block", "block", "inline-flex", "flex", "grid", "hidden"].some((t) => tokens.has(t));
          if (hasBg && hasPad && !hasBox) {
            errors.push(`INLINE_PILL ${p}:${idx + 1}: "${m[2].trim().slice(0, 45)}"`);
          }
        }
      });
    }

    // Banned Biblia terms (visible text, excluding wa.me technical URLs)
    const noWa = raw.replace(/https:\/\/wa\.me\/5491122759369[^\s"'<>]*/g, "");
    const visibleText = noWa
      .replace(/<script[\s\S]*?<\/script>/gi, " ")
      .replace(/<style[\s\S]*?<\/style>/gi, " ")
      .replace(/<!--[\s\S]*?-->/g, " ")
      .replace(/<[^>]+>/g, " ");
    for (const [re, label] of BANNED_RULES) {
      if (re.test(visibleText)) {
        errors.push(`BANNED(${label}) ${p}`);
      }
    }

    // Colon + uppercase common noun (skip internal draft & dossier for minor prose)
    if (!isDossier && p !== "cobertura-regional-unificada/index.html") {
      const rawLines = raw.split(/\r?\n/);
      rawLines.forEach((line, idx) => {
        if (/("@|https?:\/\/|content=|application\/ld\+json|gtag\(|dataLayer|\/\/\s)/i.test(line)) return;
        const txt = line.replace(/<[^>]+>/g, "");
        for (const m of txt.matchAll(/([A-Za-zÁÉÍÓÚÑáéíóúñ0-9)"»]+):\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)/g)) {
          const word = m[2];
          if (PROPER_AFTER_COLON.has(word)) continue;
          errors.push(`COLON_CAPITAL ${p}:${idx + 1}: "${m[0]}"`);
        }
      });
    }
  }

  return { errors, warnings, linkCounts, jsonLdOk, navOk, navTotal };
}

function startStaticServer() {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        const reqPath = decodeURIComponent((req.url || "/").split("?")[0]);
        let filePath = path.join(ROOT, reqPath);
        if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
          filePath = path.join(filePath, "index.html");
        }
        if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath)) {
          res.writeHead(404);
          res.end("Not found");
          return;
        }
        const ext = path.extname(filePath).toLowerCase();
        const mime = MIME_TYPES[ext] || "application/octet-stream";
        const stat = fs.statSync(filePath);
        const range = req.headers.range;
        if (range && ext === ".mp4") {
          const m = /bytes=(\d+)-(\d*)/.exec(range);
          if (m) {
            const start = parseInt(m[1], 10);
            const end = m[2] ? Math.min(parseInt(m[2], 10), stat.size - 1) : stat.size - 1;
            res.writeHead(206, {
              "Content-Range": `bytes ${start}-${end}/${stat.size}`,
              "Accept-Ranges": "bytes",
              "Content-Length": end - start + 1,
              "Content-Type": mime,
            });
            fs.createReadStream(filePath, { start, end }).pipe(res);
            return;
          }
        }
        res.writeHead(200, { "Content-Type": mime, "Content-Length": stat.size });
        fs.createReadStream(filePath).pipe(res);
      } catch (e) {
        res.writeHead(500);
        res.end(String(e));
      }
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.seq = 0;
    this.pending = new Map();
    this.handlers = new Map();
  }
  async connect() {
    await new Promise((resolve, reject) => {
      const to = setTimeout(() => reject(new Error("CDP WS connect timeout")), 10000);
      this.ws.addEventListener("open", () => { clearTimeout(to); resolve(); });
      this.ws.addEventListener("error", (e) => { clearTimeout(to); reject(e); });
    });
    this.ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method && this.handlers.has(msg.method)) {
        for (const fn of this.handlers.get(msg.method)) fn(msg.params);
      }
    });
  }
  on(method, fn) {
    if (!this.handlers.has(method)) this.handlers.set(method, []);
    this.handlers.get(method).push(fn);
  }
  clearHandlers() {
    this.handlers.clear();
  }
  send(method, params = {}) {
    const id = ++this.seq;
    return new Promise((resolve, reject) => {
      const to = setTimeout(() => {
        if (this.pending.has(id)) {
          this.pending.delete(id);
          reject(new Error(`CDP timeout: ${method}`));
        }
      }, 20000);
      this.pending.set(id, {
        resolve: (v) => { clearTimeout(to); resolve(v); },
        reject: (e) => { clearTimeout(to); reject(e); },
      });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

async function launchChrome() {
  if (!fs.existsSync(CHROME_PATH)) {
    throw new Error(`No se encontró Chrome en ${CHROME_PATH}`);
  }
  const userDir = fs.mkdtempSync(path.join(os.tmpdir(), "su-qa-chrome-"));
  const proc = spawn(
    CHROME_PATH,
    [
      "--headless=new",
      "--remote-debugging-port=0",
      "--disable-gpu",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--no-first-run",
      "--no-default-browser-check",
      `--user-data-dir=${userDir}`,
      "about:blank",
    ],
    { stdio: ["ignore", "ignore", "pipe"] }
  );

  const port = await new Promise((resolve, reject) => {
    let stderr = "";
    const to = setTimeout(() => reject(new Error(`Chrome no expuso puerto CDP. stderr=${stderr}`)), 15000);
    proc.stderr.on("data", (chunk) => {
      const s = chunk.toString();
      stderr += s;
      const m = /DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)\//.exec(s);
      if (m) {
        clearTimeout(to);
        resolve(parseInt(m[1], 10));
      }
    });
    proc.once("exit", (code) => {
      clearTimeout(to);
      reject(new Error(`Chrome salió temprano (code=${code}). stderr=${stderr}`));
    });
  });

  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const pageTarget = targets.find((t) => t.type === "page") || targets[0];
  if (!pageTarget?.webSocketDebuggerUrl) {
    proc.kill("SIGKILL");
    throw new Error("No se encontró target page en Chrome CDP");
  }
  const cdp = new CDPClient(pageTarget.webSocketDebuggerUrl);
  await cdp.connect();
  return {
    cdp,
    close: () => {
      cdp.close();
      try { proc.kill("SIGTERM"); } catch {}
      setTimeout(() => { try { proc.kill("SIGKILL"); } catch {} }, 1000).unref();
      try { fs.rmSync(userDir, { recursive: true, force: true }); } catch {}
    },
  };
}

async function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function auditPageInChrome(cdp, baseUrl, pageRel, viewport) {
  const { width, height, mobile } = viewport;
  const label = `${pageRel} @ ${width}x${height}`;
  const issues = [];

  cdp.clearHandlers();
  const sameOriginHttpErrors = [];
  const consoleErrors = [];
  const pageExceptions = [];

  cdp.on("Network.responseReceived", (params) => {
    const u = params.response?.url || "";
    const status = params.response?.status || 0;
    if (u.startsWith(baseUrl) && status >= 400) {
      if (!u.endsWith("/favicon.ico")) {
        sameOriginHttpErrors.push(`${status} ${u.replace(baseUrl, "")}`);
      }
    }
  });
  cdp.on("Runtime.exceptionThrown", (params) => {
    const desc = params.exceptionDetails?.exception?.description || params.exceptionDetails?.text || "JS exception";
    pageExceptions.push(desc.split("\n")[0].slice(0, 140));
  });
  cdp.on("Runtime.consoleAPICalled", (params) => {
    if (params.type === "error") {
      const text = (params.args || []).map((a) => a.value ?? a.description ?? "").join(" ").slice(0, 140);
      if (text) consoleErrors.push(text);
    }
  });

  await cdp.send("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: 1,
    mobile,
  });

  let loaded = false;
  const loadPromise = new Promise((resolve) => {
    const to = setTimeout(() => resolve(false), 12000);
    cdp.on("Page.loadEventFired", () => {
      loaded = true;
      clearTimeout(to);
      resolve(true);
    });
  });

  const url = `${baseUrl}/${pageRel}`;
  await cdp.send("Page.navigate", { url });
  await loadPromise;
  await sleep(600);

  // Scroll through entire page to trigger lazy-loaded images, then snap cleanly back to top (avoiding smooth-scroll lag)
  await cdp.send("Runtime.evaluate", {
    awaitPromise: true,
    expression: `(async () => {
      const htmlEl = document.documentElement;
      const prevSB = htmlEl.style.scrollBehavior;
      htmlEl.style.scrollBehavior = 'auto';
      const h = htmlEl.scrollHeight;
      for (let y = 0; y <= h; y += 650) {
        window.scrollTo(0, y);
        await new Promise(r => setTimeout(r, 80));
      }
      window.scrollTo(0, 0);
      await new Promise(r => setTimeout(r, 250));
      htmlEl.style.scrollBehavior = prevSB;
      if (document.fonts && document.fonts.ready) {
        await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 2000))]);
      }
    })()`,
  });

  const res = await cdp.send("Runtime.evaluate", {
    returnByValue: true,
    expression: `(() => {
      // Check Tailwind loaded (check generated --tw- CSS variables, avoiding false negative if page has no .hidden in DOM)
      const twLoaded = [...document.querySelectorAll('style')].some((s) => s.textContent && s.textContent.includes('--tw-'));

      const innerW = window.innerWidth;
      const scrollW = document.documentElement.scrollWidth;
      const overflow = scrollW - innerW;
      const offenders = [];
      if (overflow > 1) {
        const els = document.querySelectorAll('body *');
        for (const el of els) {
          const cs = getComputedStyle(el);
          if (cs.display === 'none' || cs.visibility === 'hidden') continue;
          const r = el.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) continue;
          if (r.right > innerW + 2) {
            offenders.push({
              tag: el.tagName.toLowerCase() + (el.id ? '#' + el.id : ''),
              right: Math.round(r.right),
              width: Math.round(r.width),
              text: (el.innerText || el.getAttribute('alt') || '').trim().replace(/\\s+/g, ' ').slice(0, 40)
            });
            if (offenders.length >= 5) break;
          }
        }
      }

      const brokenImages = [];
      for (const img of document.querySelectorAll('img')) {
        const cs = getComputedStyle(img);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        // Skip hidden ancestors
        if (!img.offsetParent && cs.position !== 'fixed') continue;
        if (!img.complete || img.naturalWidth === 0) {
          brokenImages.push(img.getAttribute('src') || '(no src)');
        }
      }

      const splitInlinePills = [];
      for (const sp of document.querySelectorAll('span')) {
        const cs = getComputedStyle(sp);
        if (cs.display !== 'inline') continue;
        if (!sp.offsetParent) continue;
        const bg = cs.backgroundColor;
        if (!bg || bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') continue;
        if (sp.getClientRects().length > 1) {
          splitInlinePills.push(sp.textContent.trim().replace(/\\s+/g, ' ').slice(0, 45));
        }
      }

      const thinBodyText = [];
      for (const el of document.querySelectorAll('p, li')) {
        if (!el.offsetParent) continue;
        const txt = el.textContent.trim();
        if (txt.length < 15) continue;
        const cs = getComputedStyle(el);
        const fw = parseInt(cs.fontWeight, 10);
        if (fw && fw < 400) {
          thinBodyText.push(fw + ': ' + txt.slice(0, 35));
          if (thinBodyText.length >= 3) break;
        }
      }

      const tinyProse = [];
      if (innerW >= 1024) {
        for (const el of document.querySelectorAll('p')) {
          if (!el.offsetParent || el.closest('footer')) continue;
          const txt = el.textContent.trim().replace(/\\s+/g, ' ');
          if (txt.length < 55) continue;
          const fs = parseFloat(getComputedStyle(el).fontSize);
          if (fs && fs < 13.5) {
            tinyProse.push(fs.toFixed(1) + 'px: ' + txt.slice(0, 40));
            if (tinyProse.length >= 4) break;
          }
        }
      }

      const shortVideos = [];
      if (innerW <= 480) {
        for (const v of document.querySelectorAll('video')) {
          if (!v.offsetParent) continue;
          const r = v.getBoundingClientRect();
          if (r.height < 240) {
            shortVideos.push(Math.round(r.width) + 'x' + Math.round(r.height));
          }
        }
      }

      let navTest = 'skip';
      const toggle = document.getElementById('mobile-nav-toggle');
      const drawer = document.getElementById('mobile-nav-drawer');
      if (innerW <= 480 && toggle && drawer) {
        const iconOpen = toggle.querySelector('[data-icon="open"]');
        const iconClose = toggle.querySelector('[data-icon="close"]');
        toggle.click();
        const openedOk = !drawer.classList.contains('hidden')
          && toggle.getAttribute('aria-expanded') === 'true'
          && iconClose && getComputedStyle(iconClose).display !== 'none'
          && iconOpen && getComputedStyle(iconOpen).display === 'none';
        toggle.click();
        const closedOk = drawer.classList.contains('hidden')
          && toggle.getAttribute('aria-expanded') === 'false';
        navTest = (openedOk && closedOk) ? 'ok' : ('FAIL open=' + openedOk + ' close=' + closedOk);
      }

      return { twLoaded, innerW, scrollW, scrollH: document.documentElement.scrollHeight, overflow, offenders, brokenImages, splitInlinePills, thinBodyText, tinyProse, shortVideos, navTest };
    })()`,
  });

  const d = res.result?.value;
  if (!d) {
    issues.push(`EVAL_EMPTY ${label}`);
    return { label, issues, twLoaded: false };
  }

  if (SCREENSHOTS_DIR) {
    fs.mkdirSync(SCREENSHOTS_DIR, { recursive: true });
    const slug = pageRel.replace(/\/index\.html$/, "").replace(/\.html$/, "").replace(/[^a-z0-9_-]+/gi, "_") || "home";
    const totalH = Math.max(height, d.scrollH || height);
    const clips = mobile
      ? [
          { name: `${slug}__mob_1.jpg`, y: 0, h: Math.min(1600, totalH) },
          ...(totalH > 1700 ? [{ name: `${slug}__mob_2.jpg`, y: 1600, h: Math.min(1600, totalH - 1600) }] : []),
          ...(totalH > 3300 ? [{ name: `${slug}__mob_3.jpg`, y: 3200, h: Math.min(1600, totalH - 3200) }] : []),
        ]
      : [{ name: `${slug}__desk_1.jpg`, y: 0, h: Math.min(1300, totalH) }];

    for (const c of clips) {
      try {
        const shot = await cdp.send("Page.captureScreenshot", {
          format: "jpeg",
          quality: 80,
          captureBeyondViewport: true,
          clip: { x: 0, y: c.y, width, height: c.h, scale: 1 },
        });
        if (shot?.data) {
          fs.writeFileSync(path.join(SCREENSHOTS_DIR, c.name), Buffer.from(shot.data, "base64"));
        }
      } catch (e) {
        issues.push(`SHOT_ERR ${label} (${c.name}): ${e.message}`);
      }
    }
  }
  if (!d.twLoaded) issues.push(`TAILWIND_NOT_LOADED ${label}`);
  if (d.overflow > 1) {
    const offStr = d.offenders.map((o) => `${o.tag}(r=${o.right},w=${o.width},"${o.text}")`).join("; ");
    issues.push(`OVERFLOW(+${d.overflow}px) ${label}: ${offStr}`);
  }
  for (const img of d.brokenImages) issues.push(`BROKEN_IMG ${label}: ${img}`);
  for (const pill of d.splitInlinePills) issues.push(`SPLIT_PILL ${label}: "${pill}"`);
  for (const t of d.thinBodyText) issues.push(`THIN_TEXT ${label}: ${t}`);
  for (const tp of (d.tinyProse || [])) issues.push(`MIN_PROSE_FONT ${label}: ${tp}`);
  for (const v of d.shortVideos) issues.push(`SHORT_MOBILE_VIDEO ${label}: ${v}`);
  if (d.navTest !== "skip" && d.navTest !== "ok") issues.push(`MOBILE_NAV_FAIL ${label}: ${d.navTest}`);
  for (const he of sameOriginHttpErrors) issues.push(`HTTP_ERR ${label}: ${he}`);
  for (const pe of pageExceptions) issues.push(`PAGE_EXC ${label}: ${pe}`);
  for (const ce of consoleErrors) {
    // Ignore third-party network noise when not same-origin
    issues.push(`CONSOLE_ERR ${label}: ${ce}`);
  }
  if (!loaded) issues.push(`LOAD_TIMEOUT ${label}`);

  return { label, issues, twLoaded: d.twLoaded };
}

async function main() {
  console.log("=== COMPUERTA DE QA WEB · STAR UNION ===");
  const st = runStaticGate();
  console.log(`Estático: ${ALL_STATIC_PAGES.length} páginas | NAV=${st.navOk}/${st.navTotal} | JSON-LD=${st.jsonLdOk} | errores=${st.errors.length}`);
  for (const w of st.warnings) console.log(`  WARN: ${w}`);
  for (const e of st.errors) console.log(`  ERROR: ${e}`);

  let chromeErrors = [];
  let chromeRan = 0;

  if (!STATIC_ONLY) {
    console.log("\n--- Fase Chrome real (375×812 y 1440×900) ---");
    const { server, baseUrl } = await startStaticServer();
    let chrome = null;
    try {
      chrome = await launchChrome();
      await chrome.cdp.send("Page.enable");
      await chrome.cdp.send("Runtime.enable");
      await chrome.cdp.send("Network.enable");

      const viewports = [
        { width: 375, height: 812, mobile: true },
        { width: 1440, height: 900, mobile: false },
      ];

      const pagesToAudit = ONLY_SET
        ? PUBLIC_PAGES.filter((p) => ONLY_SET.has(p) || ONLY_SET.has(p.replace(/\/index\.html$/, "")))
        : PUBLIC_PAGES;

      for (const pageRel of pagesToAudit) {
        const pageIssues = [];
        for (const vp of viewports) {
          const r = await auditPageInChrome(chrome.cdp, baseUrl, pageRel, vp);
          chromeRan++;
          pageIssues.push(...r.issues);
        }
        const status = pageIssues.length === 0 ? "PASS" : "FAIL";
        console.log(`  [${status}] ${pageRel}${pageIssues.length ? ` (${pageIssues.length})` : ""}`);
        for (const iss of pageIssues) console.log(`     - ${iss}`);
        chromeErrors.push(...pageIssues);
      }
    } finally {
      if (chrome) chrome.close();
      server.close();
    }
  }

  const totalErrors = st.errors.length + chromeErrors.length;

  if (UPDATE_BASELINE && totalErrors === 0) {
    fs.writeFileSync(BASELINE_PATH, JSON.stringify(st.linkCounts, null, 2) + "\n", "utf8");
    console.log(`\nBaseline de enlaces actualizado -> ${path.relative(ROOT, BASELINE_PATH)}`);
  } else if (UPDATE_BASELINE) {
    console.log("\nNo se actualizó el baseline porque hay errores.");
  }

  console.log(`\nRESUMEN FINAL: estático=${st.errors.length} errores | chrome=${chromeRan} chequeos, ${chromeErrors.length} errores | TOTAL=${totalErrors}`);
  process.exit(totalErrors === 0 ? 0 : 1);
}

main().catch((err) => {
  console.error("FATAL QA GATE:", err.message || err);
  process.exit(2);
});
