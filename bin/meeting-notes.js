#!/usr/bin/env node
// Обёртка CLI: запускает python3 -m meeting_notes.cli из поставки пакета.
const { spawnSync } = require('child_process');
const path = require('path');

const py = process.env.MEETING_NOTES_PYTHON || 'python3';
const libDir = path.join(__dirname, '..', 'lib');
const res = spawnSync(py, ['-m', 'meeting_notes.cli', ...process.argv.slice(2)], {
  stdio: 'inherit',
  env: { ...process.env, PYTHONPATH: libDir + (process.env.PYTHONPATH ? ':' + process.env.PYTHONPATH : '') },
});
if (res.error) {
  console.error('Не удалось запустить Python:', res.error.message);
  process.exit(1);
}
process.exit(res.status === null ? 1 : res.status);
