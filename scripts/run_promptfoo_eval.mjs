#!/usr/bin/env node
/** Run the local Ollama Promptfoo eval with telemetry/share/cache disabled. */
import { spawnSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';

const ROOT = resolve(import.meta.dirname, '..');
mkdirSync(resolve(ROOT, 'results/promptfoo'), { recursive: true });
const result = spawnSync(
  'promptfoo',
  [
    'eval',
    '-c',
    'evals/promptfoo/promptfooconfig.yaml',
    '-o',
    'results/promptfoo/eval.json',
    '--no-cache',
    '--no-share',
  ],
  {
    cwd: ROOT,
    stdio: 'inherit',
    env: {
      ...process.env,
      PROMPTFOO_DISABLE_TELEMETRY: '1',
      PROMPTFOO_DISABLE_UPDATE: '1',
      PROMPTFOO_CONFIG_DIR: resolve(ROOT, 'results/promptfoo/config'),
    },
  },
);
if (result.error) {
  console.error(result.error.message);
  process.exit(1);
}
process.exit(result.status ?? 1);
