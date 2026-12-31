#!/usr/bin/env node
/** Record real browser chapters for the pstack dashboard walkthrough. */
import { chromium } from '@playwright/test';
import { mkdirSync, readFileSync, renameSync, rmSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const ROOT = resolve(import.meta.dirname, '..');
const OUT = resolve(ROOT, 'results/journey-video');
const RAW = resolve(OUT, 'raw');
const FRAMES = resolve(OUT, 'frames');
const manifest = JSON.parse(readFileSync(resolve(OUT, 'manifest.json'), 'utf8'));
const baseURL = process.env.PSTACK_UI_BASE_URL ?? 'http://127.0.0.1:8770';

rmSync(RAW, { recursive: true, force: true });
rmSync(FRAMES, { recursive: true, force: true });
mkdirSync(RAW, { recursive: true });
mkdirSync(FRAMES, { recursive: true });

async function waitDecision(page, selector, expected) {
  await page.waitForFunction(([sel, want]) => {
    const el = document.querySelector(sel);
    return el && el.textContent.trim() === want;
  }, [selector, expected], { timeout: 30000 });
}

async function waitIncludes(page, selector, text) {
  await page.waitForFunction(([sel, needle]) => {
    const el = document.querySelector(sel);
    return el && el.textContent.includes(needle);
  }, [selector, text], { timeout: 30000 });
}

async function perform(page, chapter) {
  const frame = (name) => page.screenshot({ path: resolve(FRAMES, `${name}.png`), fullPage: true });
  if (chapter.id === 'catalog') {
    await page.goto(baseURL + '/');
    await waitIncludes(page, '#service-status', 'service: ok');
    await page.locator('#tab-catalog').click();
    await page.getByRole('button', { name: 'Run catalog' }).click();
    await waitIncludes(page, '#catalog-output', '"decision": "CATALOG"');
    await page.waitForTimeout(1700);
    await frame('catalog');
    await page.getByRole('button', { name: 'Run target probe' }).click();
    await waitIncludes(page, '#probe-status', 'probe 32/32 checks passed');
    await page.waitForTimeout(1700);
    await frame('probe');
    return;
  }
  if (chapter.id === 'plan') {
    await page.goto(baseURL + '/');
    await page.locator('#tab-plan').click();
    await page.locator('#plan-goal').fill('Implement CSV export for the report list with new behavior and tests');
    await page.locator('#plan-criteria').fill('CSV export matches the documented columns\nreport list still loads');
    await page.locator('#plan-constraints').fill('local-only\nno cloud credentials');
    await page.waitForTimeout(1200);
    await page.getByRole('button', { name: 'Build plan' }).click();
    await waitDecision(page, '#plan-decision', 'PLAN');
    await page.waitForTimeout(1400);
    await frame('plan');
    return;
  }
  if (chapter.id === 'verify') {
    await page.goto(baseURL + '/');
    await page.locator('#tab-verify').click();
    await page.getByRole('button', { name: 'Load verified example' }).click();
    await waitIncludes(page, '#verify-summary', 'Loaded verified_completion.json');
    await page.waitForTimeout(900);
    await page.getByRole('button', { name: 'Verify completion' }).click();
    await waitDecision(page, '#verify-decision', 'PASS');
    await page.waitForTimeout(1700);
    await frame('verify-pass');
    await page.getByRole('button', { name: 'Load unverified example' }).click();
    await waitIncludes(page, '#verify-summary', 'Loaded unverified_completion.json');
    await page.waitForTimeout(700);
    await page.getByRole('button', { name: 'Verify completion' }).click();
    await waitDecision(page, '#verify-decision', 'BLOCK');
    await page.waitForTimeout(1700);
    await frame('verify-block');
    return;
  }
  if (chapter.id === 'regression') {
    await page.goto(baseURL + '/');
    await page.locator('#tab-regression').click();
    await page.getByRole('button', { name: 'Run regression comparison' }).click();
    await waitIncludes(page, '#regression-summary', 'faulted regression detected: YES');
    await waitIncludes(page, '#regression-summary', 'reverted clean: YES');
    await page.waitForTimeout(1600);
    await frame('regression');
    return;
  }
  if (chapter.id === 'allure') {
    const report = resolve(ROOT, 'results/allure-single.html');
    await page.goto(pathToFileURL(report).href, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2300);
    await frame('allure-report');
    return;
  }
  throw new Error(`Unknown chapter id: ${chapter.id}`);
}

const browser = await chromium.launch();
try {
  for (const chapter of manifest.chapters) {
    const context = await browser.newContext({
      viewport: { width: 1280, height: 720 },
      recordVideo: { dir: RAW, size: { width: 1280, height: 720 } },
    });
    const page = await context.newPage();
    const video = page.video();
    const started = Date.now();
    try {
      await perform(page, chapter);
      const remaining = chapter.duration_ms - (Date.now() - started);
      if (remaining > 0) await page.waitForTimeout(remaining);
    } finally {
      await context.close();
    }
    const recordedPath = await video.path();
    const destination = resolve(RAW, `${chapter.id}.webm`);
    if (recordedPath !== destination) renameSync(recordedPath, destination);
    console.log(`recorded ${chapter.id}: ${chapter.duration_ms}ms target -> ${destination}`);
  }
} finally {
  await browser.close();
}
