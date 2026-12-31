#!/usr/bin/env node
/** Generate Allure directory report + standalone single-file HTML from JOURNEY_ALLURE_DIR. */
import { existsSync, readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const require = createRequire(import.meta.url);
const ROOT = resolve(import.meta.dirname, '..');
const resultsDir = resolve(ROOT, process.env.JOURNEY_ALLURE_DIR ?? 'results/allure-results');
const reportDir = resolve(ROOT, 'results/allure-report');
const singleFile = resolve(ROOT, 'results/allure-single.html');

if (!existsSync(resultsDir) || readdirSync(resultsDir).length === 0) {
  console.error(`Allure results missing: ${resultsDir}`);
  process.exit(1);
}

const allure = require('allure-commandline');
const exitCode = await new Promise((resolveExit, rejectExit) => {
  const child = allure(['generate', '--clean', resultsDir, '-o', reportDir]);
  child.on('exit', resolveExit);
  child.on('error', rejectExit);
});
if (exitCode !== 0) {
  console.error(`allure generate exited ${exitCode}`);
  process.exit(exitCode);
}

function inlineAssets(html, dir) {
  return html.replace(/(href|src)="([^"]+)"/g, (match, attr, value) => {
    if (/^(https?:|data:|#|javascript:)/.test(value)) return match;
    const rel = value.split('#')[0].split('?')[0];
    const file = resolve(dir, rel);
    if (!existsSync(file)) return match;
    const ext = file.slice(file.lastIndexOf('.')).toLowerCase();
    if (ext === '.css') return `${attr}="data:text/css;base64,${readFileSync(file).toString('base64')}"`;
    if (ext === '.js') return `${attr}="data:text/javascript;base64,${readFileSync(file).toString('base64')}"`;
    if (['.png', '.svg', '.jpg', '.jpeg', '.gif', '.woff2'].includes(ext)) {
      const mime = ext === '.svg' ? 'image/svg+xml' : ext === '.woff2' ? 'font/woff2' : `image/${ext.slice(1)}`;
      return `${attr}="data:${mime};base64,${readFileSync(file).toString('base64')}"`;
    }
    return match;
  });
}

mkdirSync(resolve(ROOT, 'results'), { recursive: true });
const index = resolve(reportDir, 'index.html');
const single = inlineAssets(readFileSync(index, 'utf8'), reportDir);
writeFileSync(singleFile, single, 'utf8');
console.log(`Allure directory: ${reportDir}`);
console.log(`Allure single-file: ${singleFile} (${Buffer.byteLength(single)} bytes)`);
