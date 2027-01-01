#!/usr/bin/env node
/**
 * Playwright Full-Site Smoke & Overflow Gate for JEV_fengliu.
 * Verifies every built HTML page at Desktop (1440x900) and Mobile (390x844):
 * - HTTP 200, non-empty <title>, 100% Umami analytics coverage
 * - 0 pageerror, 0 console.error, 0 failed local requests
 * - 0 horizontal overflow (scrollWidth <= clientWidth + 2)
 * - 0 broken images (all local img src files exist + visible images naturalWidth > 0)
 * - Core handbook interactions (Cmd+K search modal, dark theme toggle)
 *
 * Usage:
 *   NODE_PATH=/tmp/pw-smoke/node_modules node scripts/smoke_test.mjs _site
 */

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright-core');

const DIST_DIR = path.resolve(process.argv[2] || '_site');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.json': 'application/json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
};

function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
  ].filter(Boolean);
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

function collectHtmlRoutes(dir, base = '') {
  const routes = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    const rel = path.posix.join(base, entry.name);
    if (entry.isDirectory()) {
      routes.push(...collectHtmlRoutes(full, rel));
    } else if (entry.name.endsWith('.html')) {
      if (entry.name === 'index.html') {
        routes.push(base ? `/${base}/` : '/');
      } else {
        routes.push(`/${rel}`);
      }
    }
  }
  return routes.sort();
}

function startServer() {
  const server = http.createServer((req, res) => {
    const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
    let filePath = path.join(DIST_DIR, urlPath);
    if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
      filePath = path.join(filePath, 'index.html');
    }
    if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
      res.writeHead(404);
      res.end('Not Found');
      return;
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
    fs.createReadStream(filePath).pipe(res);
  });
  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

async function checkOverflow(page) {
  return page.evaluate(() => {
    const cw = document.documentElement.clientWidth;
    const sw = document.documentElement.scrollWidth;
    return { overflow: sw - cw, cw, sw };
  });
}

async function main() {
  if (!fs.existsSync(DIST_DIR)) {
    console.error(`ERROR: site directory not found: ${DIST_DIR}`);
    process.exit(1);
  }

  const routes = collectHtmlRoutes(DIST_DIR);
  const { server, baseUrl } = await startServer();
  const executablePath = findChrome();
  const browser = await chromium.launch({
    ...(executablePath ? { executablePath } : {}),
    headless: true,
    args: ['--no-sandbox', '--disable-gpu'],
  });

  const blockExternal = (route) => {
    const url = route.request().url();
    if (url.startsWith(baseUrl) || url.startsWith('data:') || url.startsWith('blob:')) {
      route.continue();
    } else {
      route.abort();
    }
  };

  const ctxDesktop = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const ctxMobile = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await ctxDesktop.route('**/*', blockExternal);
  await ctxMobile.route('**/*', blockExternal);

  const dPage = await ctxDesktop.newPage();
  const mPage = await ctxMobile.newPage();
  const failures = [];

  for (const r of routes) {
    const consoleErrors = [];
    const pageErrors = [];
    const failedLocal = [];

    const onConsole = (msg) => {
      if (msg.type() === 'error') {
        const txt = msg.text();
        if (!txt.includes('ERR_FAILED') && !txt.includes('umami') && !txt.includes('goatcounter') && !txt.includes('busuanzi')) {
          consoleErrors.push(txt);
        }
      }
    };
    const onPageError = (err) => pageErrors.push(err.message);
    const onReqFailed = (req) => {
      if (req.url().startsWith(baseUrl)) failedLocal.push(`${req.url().replace(baseUrl, '')} (${req.failure()?.errorText})`);
    };
    const onResponse = (res) => {
      if (res.url().startsWith(baseUrl) && res.status() >= 400) {
        failedLocal.push(`${res.url().replace(baseUrl, '')} (HTTP ${res.status()})`);
      }
    };

    dPage.on('console', onConsole);
    dPage.on('pageerror', onPageError);
    dPage.on('requestfailed', onReqFailed);
    dPage.on('response', onResponse);

    const resp = await dPage.goto(`${baseUrl}${r}`, { waitUntil: 'load', timeout: 30000 });
    await dPage.waitForTimeout(80);
    const dOv = await checkOverflow(dPage);
    const meta = await dPage.evaluate(() => {
      const imgs = Array.from(document.querySelectorAll('img')).map((img) => {
        const rect = img.getBoundingClientRect();
        const visibleInViewport = rect.width > 0 && rect.height > 0 && rect.top < window.innerHeight && rect.bottom > 0;
        return {
          src: img.getAttribute('src') || '',
          complete: img.complete,
          naturalWidth: img.naturalWidth,
          lazy: img.getAttribute('loading') === 'lazy',
          visibleInViewport,
        };
      });
      return {
        title: (document.title || '').trim(),
        hasAnalytics: !!document.querySelector('script[src*="umami"]'),
        imgs,
      };
    });

    dPage.off('console', onConsole);
    dPage.off('pageerror', onPageError);
    dPage.off('requestfailed', onReqFailed);
    dPage.off('response', onResponse);

    // Check every image src: if local file, verify file exists on disk; if eager or in viewport, verify naturalWidth > 0
    const brokenImgs = [];
    const routeDir = r.endsWith('/') ? r : path.posix.dirname(r);
    for (const im of meta.imgs) {
      if (im.src.startsWith('data:')) {
        if (!im.complete || im.naturalWidth === 0) brokenImgs.push('data-uri-broken');
      } else if (!/^https?:\/\//i.test(im.src)) {
        const resolved = path.posix.normalize(path.posix.join(routeDir, im.src));
        const diskPath = path.join(DIST_DIR, resolved);
        if (!fs.existsSync(diskPath)) {
          brokenImgs.push(`${im.src} (missing)`);
        } else if ((!im.lazy || im.visibleInViewport) && (!im.complete || im.naturalWidth === 0)) {
          brokenImgs.push(`${im.src} (zero-width)`);
        }
      }
    }

    const mPageErrors = [];
    const onMErr = (err) => mPageErrors.push(err.message);
    mPage.on('pageerror', onMErr);
    await mPage.goto(`${baseUrl}${r}`, { waitUntil: 'load', timeout: 30000 });
    await mPage.waitForTimeout(80);
    const mOv = await checkOverflow(mPage);
    mPage.off('pageerror', onMErr);

    if ((resp?.status() || 0) !== 200) failures.push(`${r}: HTTP ${resp?.status()}`);
    if (!meta.title) failures.push(`${r}: missing <title>`);
    if (!meta.hasAnalytics) failures.push(`${r}: missing Umami analytics script`);
    if (consoleErrors.length) failures.push(`${r}: console errors (${consoleErrors.join('; ')})`);
    if (pageErrors.length || mPageErrors.length) failures.push(`${r}: page errors (${[...pageErrors, ...mPageErrors].join('; ')})`);
    if (failedLocal.length) failures.push(`${r}: failed local reqs (${failedLocal.join('; ')})`);
    if (brokenImgs.length) failures.push(`${r}: broken images (${brokenImgs.slice(0, 5).join(', ')})`);
    if (dOv.overflow > 2) failures.push(`${r}: desktop overflow +${dOv.overflow}px`);
    if (mOv.overflow > 2) failures.push(`${r}: mobile overflow +${mOv.overflow}px`);
  }

  // Interactive smoke check on homepage: Cmd+K search & Dark theme toggle
  await dPage.goto(`${baseUrl}/`, { waitUntil: 'load' });
  await dPage.click('#open-search');
  const searchOpen = await dPage.evaluate(() => document.getElementById('search-dlg')?.open === true);
  if (!searchOpen) failures.push('/: search dialog did not open');
  await dPage.click('#close-search');
  await dPage.click('#theme-toggle');
  const darkOk = await dPage.evaluate(() => document.documentElement.getAttribute('data-theme') === 'dark');
  if (!darkOk) failures.push('/: dark theme toggle did not switch to dark');

  await browser.close();
  server.close();

  if (failures.length) {
    console.error(`Playwright smoke test FAILED (${failures.length} issues across ${routes.length} pages):`);
    for (const f of failures) console.error(`  - ${f}`);
    process.exit(1);
  }
  console.log(`Playwright smoke test PASSED (${routes.length} pages, 0 errors, 0 overflow, 100% analytics, interactive checks OK)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
