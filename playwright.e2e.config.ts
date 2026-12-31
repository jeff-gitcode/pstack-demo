import { defineConfig } from '@playwright/test';

const port = Number(process.env.PSTACK_UI_PORT ?? 8765);
const resultsDir = process.env.JOURNEY_ALLURE_DIR ?? 'results/allure-results';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 90_000,
  workers: 1,
  fullyParallel: false,
  reporter: [
    ['list'],
    ['allure-playwright', { resultsDir }],
  ],
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    trace: 'on',
    screenshot: 'on',
    video: 'off',
    viewport: { width: 1440, height: 1000 },
  },
  webServer: {
    command: 'uv run python ui/app.py',
    url: `http://127.0.0.1:${port}/health`,
    reuseExistingServer: false,
    timeout: 30_000,
  },
  outputDir: 'results/e2e-artifacts',
});
