# Установка и проверка

## npm (рекомендуется)

```bash
npm i meeting-notes-spru
npx meeting-notes-spru --check
```

Требуется Python 3.9+ в PATH (только стандартная библиотека, pip-пакеты не нужны).
Если Python называется иначе:

```bash
export MEETING_NOTES_PYTHON=/usr/bin/python3.12
```

## Проверка в чистом окружении

```bash
export HOME=/tmp/meeting-notes-home
export MEETING_NOTES_PYTHON=$(command -v python3)
npx -y meeting-notes-spru@0.1.0 --check
```

`--check` = реальный разбор русской встречи + живой вызов ASR + сквозной
конвейер «аудио → конспект». Код возврата 0 — всё работает.

## Установка из исходников

```bash
git clone https://github.com/Stason1985/meeting-notes.git
cd meeting-notes
PYTHONPATH=lib python3 -m meeting_notes.cli --text examples/meeting-ru.txt
PYTHONPATH=lib python3 -m meeting_notes.cli --check
```

## MCP (stdio) в Claude Desktop / Cursor / агентах

```json
{
  "mcpServers": {
    "meeting-notes": {
      "command": "npx",
      "args": ["-y", "meeting-notes-spru-mcp"],
      "env": { "MEETING_NOTES_ASR_URL": "https://asr-szhmi.spru.run" }
    }
  }
}
```

MCP-сервер (`server.py`) использует официальный Python SDK: `mcp>=2.0,<3.0`.
Без установленного пакета `mcp` бинарь сам переключается на встроенный
зависимо-безопасный сервер с теми же инструментами. Установить SDK вручную:

```bash
pip install -r requirements-mcp.txt
```

## MCP (Streamable HTTP) — общий эндпоинт Spru

Путь: `/mcp/meeting-notes` (публичный адрес: `https://spru-skills-mcp.spru.run`)

```json
{
  "mcpServers": {
    "meeting-notes": {
      "type": "http",
      "url": "https://spru-skills-mcp.spru.run/mcp/meeting-notes/mcp"
    }
  }
}
```

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `MEETING_NOTES_ASR_URL` | `https://asr-szhmi.spru.run` | адрес ASR-сервиса |
| `MEETING_NOTES_PYTHON` | `python3` | интерпретатор Python |
