#!/usr/bin/env node
/** Browser-verify Allure single-file + HTTP-served reports and Playwright trace attachments. */
import { createServer } from 'node:http';
import { createServer as createNetServer } from 'node:net';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { extname, resolve } from 'node:path';
import { chromium } from '@playwright/test';

const ROOT = resolve(import.meta.dirname, '..');
const resultsDir = resolve(ROOT, process.env.JOURNEY_ALLURE_DIR ?? 'results/allure-results');
const reportDir = resolve(ROOT, 'results/allure-report');
const singleFile = resolve(ROOT, 'results/allure-single.html');
const verifyDir = resolve(ROOT, 'results/allure-verification');
mkdirSync(verifyDir, { recursive: true });

if (!existsSync(singleFile) || !existsSync(reportDir)) {
  console.error('Allure reports missing; run npm run allure first');
  process.exit(1);
}
if (!existsSync(resultsDir)) {
  console.error(`Allure results missing: ${resultsDir}`);
  process.exit(1);
}

const mime = (path) => ({
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.txt': 'text/plain', '.zip': 'application/zip',
}[extname(path)] ?? 'application/octet-stream');

const server = createServer((req, res) => {
  const urlPath = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
  let file = resolve(reportDir, `.${urlPath === '/' ? '/index.html' : urlPath}`);
  if (!file.startsWith(reportDir)) { res.writeHead(403); res.end(); return; }
  if (!existsSync(file) || statSync(file).isDirectory()) file = resolve(reportDir, 'index.html');
  res.writeHead(200, { 'content-type': mime(file) });
  res.end(readFileSync(file));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });

  await page.goto(`file:///${singleFile.replace(/\\/g, '/')}`);
  await page.waitForSelector('body', { timeout: 15_000 });
  await page.waitForTimeout(1600);
  const singleText = await page.locator('body').innerText();
  if (!/Allure|Total|Suites|UJ-E2E/i.test(singleText)) {
    throw new Error(`single-file report missing expected content: ${singleText.slice(0, 300)}`);
  }
  await page.screenshot({ path: resolve(verifyDir, 'single-file.png'), fullPage: true });
  console.log(`Allure single-file VERIFIED: file:///${singleFile.replace(/\\/g, '/')}`);

  await page.goto(`http://127.0.0.1:${port}/`);
  await page.waitForTimeout(1600);
  const httpText = await page.locator('body').innerText();
  if (!/Allure|Total|Suites|UJ-E2E/i.test(httpText)) {
    throw new Error(`HTTP report missing expected content: ${httpText.slice(0, 300)}`);
  }
  await page.screenshot({ path: resolve(verifyDir, 'directory-http.png'), fullPage: true });
  console.log(`Allure HTTP VERIFIED: http://127.0.0.1:${port}/`);

  const files = readdirSync(resultsDir);
  const screenshots = files.filter((f) => f.endsWith('-attachment.png'));
  const traces = files.filter((f) => f.endsWith('-attachment.zip'));
  const resultFiles = files.filter((f) => f.endsWith('-result.json'));
  if (resultFiles.length !== 4) throw new Error(`Expected 4 Allure results, got ${resultFiles.length}`);
  const statuses = resultFiles.map((f) => JSON.parse(readFileSync(resolve(resultsDir, f), 'utf8')).status);
  if (!statuses.every((s) => s === 'passed')) throw new Error(`Not all Allure results passed: ${statuses.join(', ')}`);
  if (screenshots.length < 4 || traces.length !== 4) {
    throw new Error(`Expected screenshots >= 4 and traces = 4; got screenshots=${screenshots.length}, traces=${traces.length}`);
  }
  for (const zip of traces) {
    const bytes = readFileSync(resolve(resultsDir, zip));
    if (bytes[0] !== 0x50 || bytes[1] !== 0x4b || !bytes.includes(Buffer.from('trace.trace'))) {
      throw new Error(`Invalid Playwright trace archive: ${zip}`);
    }
  }

  const tracePort = await new Promise((resolvePort, rejectPort) => {
    const probe = createNetServer();
    probe.once('error', rejectPort);
    probe.listen(0, '127.0.0.1', () => {
      const chosen = probe.address().port;
      probe.close(() => resolvePort(chosen));
    });
  });
  const traceArchive = resolve(resultsDir, traces[0]);
  const traceServer = spawn(
    resolve(ROOT, 'node_modules/.bin/playwright'),
    ['show-trace', traceArchive, '-h', '127.0.0.1', '-p', String(tracePort)],
    { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] },
  );
  let traceOutput = '';
  traceServer.stdout.on('data', (chunk) => { traceOutput += chunk.toString(); });
  traceServer.stderr.on('data', (chunk) => { traceOutput += chunk.toString(); });
  try {
    let ready = false;
    for (let attempt = 0; attempt < 60; attempt += 1) {
      try {
        const response = await fetch(`http://127.0.0.1:${tracePort}/`, { redirect: 'manual' });
        if (response.status < 500) { ready = true; break; }
      } catch {}
      await new Promise((r) => setTimeout(r, 250));
    }
    if (!ready) throw new Error(`Trace viewer did not start on port ${tracePort}: ${traceOutput}`);
    await page.goto(`http://127.0.0.1:${tracePort}/`, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2200);
    const traceText = await page.locator('body').innerText();
    if (!/Playwright|Trace|Actions|Snapshots|Network|Call/i.test(traceText)) {
      throw new Error(`Trace viewer page missing expected UI: ${traceText.slice(0, 300)}`);
    }
    await page.screenshot({ path: resolve(verifyDir, 'trace-viewer.png'), fullPage: true });
    console.log(`Playwright Trace Viewer VERIFIED: http://127.0.0.1:${tracePort}/ (${traces[0]})`);
  } finally {
    traceServer.kill('SIGTERM');
  }

  const summary = {
    results: resultFiles.length,
    passed: statuses.length,
    screenshots,
    traces,
    singleFile: { path: singleFile, bytes: statSync(singleFile).size, verified: true },
    directoryReport: { path: reportDir, verified: true, httpPort: port },
    traceArchivesValidated: traces.length,
    traceViewerOpened: true,
    traceViewerScreenshot: resolve(verifyDir, 'trace-viewer.png'),
  };
  writeFileSync(resolve(verifyDir, 'summary.json'), JSON.stringify(summary, null, 2) + '\n');
  console.log(`Allure results: ${resultFiles.length} passed; screenshots: ${screenshots.length}; traces: ${traces.length} (trace.trace confirmed; Trace Viewer opened)`);
  console.log(`Verification screenshots: ${resolve(verifyDir, 'single-file.png')}, ${resolve(verifyDir, 'directory-http.png')}, ${resolve(verifyDir, 'trace-viewer.png')}`);
} finally {
  await browser.close();
  await new Promise((r) => server.close(r));
}
