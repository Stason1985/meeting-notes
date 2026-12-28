#!/usr/bin/env node
// MCP-сервер (stdio) «Конспекты встреч RU».
//
// Основной режим — официальный Python SDK (server.py, требуется pip install "mcp>=2.0,<3.0").
// Если SDK не установлен, используется запасной реализация без зависимостей
// (lib/meeting_notes/mcp_stdio.py) с тем же набором инструментов.
const { spawnSync } = require('child_process');
const path = require('path');

const py = process.env.MEETING_NOTES_PYTHON || 'python3';
const root = path.join(__dirname, '..');
const libDir = path.join(root, 'lib');
const env = {
  ...process.env,
  PYTHONPATH: libDir + (process.env.PYTHONPATH ? ':' + process.env.PYTHONPATH : ''),
};

const hasSdk = spawnSync(py, ['-c', 'import mcp'], { env }).status === 0;
const args = hasSdk ? [path.join(root, 'server.py')] : ['-m', 'meeting_notes.mcp_stdio'];
const res = spawnSync(py, args, { stdio: 'inherit', env });
process.exit(res.status === null ? 1 : res.status);
