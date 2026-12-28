#!/usr/bin/env node
// MCP-сервер (stdio) «Конспекты встреч RU».
const { spawnSync } = require('child_process');
const path = require('path');

const py = process.env.MEETING_NOTES_PYTHON || 'python3';
const libDir = path.join(__dirname, '..', 'lib');
const res = spawnSync(py, ['-m', 'meeting_notes.mcp_stdio'], {
  stdio: 'inherit',
  env: { ...process.env, PYTHONPATH: libDir + (process.env.PYTHONPATH ? ':' + process.env.PYTHONPATH : '') },
});
process.exit(res.status === null ? 1 : res.status);
