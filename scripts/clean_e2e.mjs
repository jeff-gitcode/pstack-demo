#!/usr/bin/env node
/** Remove generated Level B E2E/Allure outputs; results/sample stays untouched. */
import { rmSync } from 'node:fs';
import { resolve } from 'node:path';

for (const dir of [
  'results/allure-results',
  'results/allure-report',
  'results/allure-single.html',
  'results/e2e-screenshots',
  'results/e2e-artifacts',
  'results/allure-verification',
]) {
  rmSync(resolve(import.meta.dirname, '..', dir), { recursive: true, force: true });
}
