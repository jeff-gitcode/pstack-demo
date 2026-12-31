import { test, expect } from '@playwright/test';
import { mkdirSync } from 'node:fs';

const SHOTS = 'results/e2e-screenshots';

test.beforeAll(() => mkdirSync(SHOTS, { recursive: true }));

test('UJ-E2E-01 catalog and target probe run real CLI subprocesses', async ({ page }, testInfo) => {
  await test.step('open dashboard and verify service health', async () => {
    await page.goto('/');
    await expect(page.locator('#service-status')).toContainText('service: ok');
  });

  await test.step('run catalog and inspect real counts', async () => {
    await page.locator('#tab-catalog').click();
    await page.getByRole('button', { name: 'Run catalog' }).click();
    await expect(page.locator('#catalog-output')).toContainText('"decision": "CATALOG"');
    await expect(page.locator('#catalog-output')).toContainText('24 principles');
    const cards = page.locator('#catalog-cards .metric');
    await expect(cards.filter({ hasText: 'principles' }).locator('strong')).toHaveText('24');
    await expect(cards.filter({ hasText: 'playbooks' }).locator('strong')).toHaveText('22');
    await expect(cards.filter({ hasText: 'skills' }).locator('strong')).toHaveText('60');
    await expect(cards.filter({ hasText: 'subagents' }).locator('strong')).toHaveText('2');
    await page.screenshot({ path: `${SHOTS}/uj-e2e-01-catalog.png`, fullPage: true });
    await testInfo.attach('UJ-E2E-01 catalog screenshot', {
      path: `${SHOTS}/uj-e2e-01-catalog.png`,
      contentType: 'image/png',
    });
  });

  await test.step('run target probe and observe 32/32 checks', async () => {
    await page.getByRole('button', { name: 'Run target probe' }).click();
    await expect(page.locator('#probe-status')).toContainText('probe 32/32 checks passed');
    await expect(page.locator('#probe-output')).toContainText('target probe: 32/32 checks passed');
    await page.screenshot({ path: `${SHOTS}/uj-e2e-01-probe.png`, fullPage: true });
    await testInfo.attach('UJ-E2E-01 probe screenshot', {
      path: `${SHOTS}/uj-e2e-01-probe.png`,
      contentType: 'image/png',
    });
  });
});

test('UJ-E2E-02 plan form routes a feature goal to the Feature playbook', async ({ page }, testInfo) => {
  await page.goto('/');
  await page.locator('#tab-plan').click();
  await page.locator('#plan-goal').fill(
    'Implement CSV export for the report list with new behavior and tests',
  );
  await page.locator('#plan-criteria').fill(
    'CSV export matches the documented columns\nreport list still loads',
  );
  await page.locator('#plan-constraints').fill('local-only\nno cloud credentials');
  await page.getByRole('button', { name: 'Build plan' }).click();

  await expect(page.locator('#plan-decision')).toHaveText('PLAN');
  await expect(page.locator('#plan-summary')).toContainText('Feature playbook');
  await expect(page.locator('#plan-output')).toContainText('"id": "feature"');
  await expect(page.locator('#plan-output')).toContainText('"criteria": [');
  await expect(page.locator('#plan-output')).toContainText('report list still loads');

  await page.screenshot({ path: `${SHOTS}/uj-e2e-02-plan.png`, fullPage: true });
  await testInfo.attach('UJ-E2E-02 plan screenshot', {
    path: `${SHOTS}/uj-e2e-02-plan.png`,
    contentType: 'image/png',
  });
});

test('UJ-E2E-03 verify form passes complete evidence and blocks missing evidence', async ({ page }, testInfo) => {
  await page.goto('/');
  await page.locator('#tab-verify').click();

  await page.getByRole('button', { name: 'Load verified example' }).click();
  await expect(page.locator('#verify-request')).toHaveValue(/"completion"/);
  await page.getByRole('button', { name: 'Verify completion' }).click();
  await expect(page.locator('#verify-decision')).toHaveText('PASS');
  await expect(page.locator('#verify-summary')).toContainText('2 done criteria verified');
  await expect(page.locator('#verify-output')).toContainText('"decision": "PASS"');
  await page.screenshot({ path: `${SHOTS}/uj-e2e-03-verify-pass.png`, fullPage: true });
  await testInfo.attach('UJ-E2E-03 PASS screenshot', {
    path: `${SHOTS}/uj-e2e-03-verify-pass.png`,
    contentType: 'image/png',
  });

  await page.getByRole('button', { name: 'Load unverified example' }).click();
  await page.getByRole('button', { name: 'Verify completion' }).click();
  await expect(page.locator('#verify-decision')).toHaveText('BLOCK');
  await expect(page.locator('#verify-summary')).toContainText('missing_evidence');
  await expect(page.locator('#verify-output')).toContainText('"decision": "BLOCK"');
  await page.screenshot({ path: `${SHOTS}/uj-e2e-03-verify-block.png`, fullPage: true });
  await testInfo.attach('UJ-E2E-03 BLOCK screenshot', {
    path: `${SHOTS}/uj-e2e-03-verify-block.png`,
    contentType: 'image/png',
  });
});

test('UJ-E2E-04 regression view detects faulted run and confirms reverted run', async ({ page }, testInfo) => {
  await page.goto('/');
  await page.locator('#tab-regression').click();
  await page.getByRole('button', { name: 'Run regression comparison' }).click();

  await expect(page.locator('#regression-summary')).toContainText('faulted regression detected: YES');
  await expect(page.locator('#regression-summary')).toContainText('reverted clean: YES');
  await expect(page.locator('#regression-output')).toContainText('REGRESSION: 11 scenario(s) regressed');
  await expect(page.locator('#regression-output')).toContainText('OK: no regression');
  await expect(page.locator('#regression-output')).toContainText('"faulted_regression": true');
  await expect(page.locator('#regression-output')).toContainText('"reverted_clean": true');

  await page.screenshot({ path: `${SHOTS}/uj-e2e-04-regression.png`, fullPage: true });
  await testInfo.attach('UJ-E2E-04 regression screenshot', {
    path: `${SHOTS}/uj-e2e-04-regression.png`,
    contentType: 'image/png',
  });
});
