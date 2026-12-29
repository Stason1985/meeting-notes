# Конспекты встреч RU (meeting-notes-spru)

<!-- skills.sh -->
[![skills.sh](https://skills.sh/Stason1985/meeting-notes)](https://skills.sh/Stason1985/meeting-notes) · [каталог skills.sh](https://skills.sh/Stason1985/meeting-notes) · [meeting-notes-spru на npm](https://www.npmjs.com/package/meeting-notes-spru)

## Установка в ИИ-агента (skills.sh)

```bash
npx skills add Stason1985/meeting-notes
```

### Все 21 навык S.T. одной командой

```bash
npx -y @szhmi/st-skills
```
npx -y @szhmi/st-skills

Или из GitHub (тот же набор из 21 навыка):
```bash
npx -y skills add Stason1985/st-skills
```

Ставит всю линейку (21 навык) в `~/.agents/skills`: конспекты, SQL, рассылки, видео, дизайн,
лендинги, анимация, бренд, документы, лиды, исследования, цены и проверки.
Сайт линейки: <https://st-skills.ru> · каталог для агентов: <https://spru-skills-mcp.spru.run/.well-known/ai-catalog.json>

Разбирает русскую встречу (текст или аудио) на решения, задачи, риски и открытые вопросы. Установка скилла бесплатная.

Тот же скилл как npm-пакет (npx, без установки в проект):

```bash
npx meeting-notes-spru --help
```


Разбирает русскую встречу — **текст или аудио** — на четыре среза:

- **решения** — что зафиксировали;
- **задачи** — с ответственными и сроками;
- **риски** — что может помешать;
- **открытые вопросы** — что осталось без ответа.

На выходе — **Markdown** (для человека) и **JSON** (для CRM, трекера задач, агента).

Главное правило: **ничего не выдумывается**. Если в разговоре не было срока или
ответственного — поле остаётся пустым и попадает в раздел «Чего нет в тексте».

## Установка

```bash
npm i meeting-notes-spru
```

Нужен Python 3.9+ (только стандартная библиотека, без pip-зависимостей).
Проверка:

```bash
npx meeting-notes-spru --check
```

`--check` делает настоящую работу: разбирает русскую встречу из `examples/`,
считает решения/задачи/риски и, если есть аудио-пример, реально отправляет его
на ASR и собирает сквозной конспект.

## Использование

### Текст

```bash
npx meeting-notes-spru --text transcript.txt --out ./notes
```

В `./notes` появятся `notes.md`, `notes.json`, `transcript.txt`.
Только JSON в stdout — флаг `--json`.

### Аудио

```bash
npx meeting-notes-spru --audio meeting.ogg --out ./notes
```

Аудио распознаётся сервисом ASR (по умолчанию `https://asr-szhmi.spru.run/asr`,
меняется флагом `--asr-url` или переменной `MEETING_NOTES_ASR_URL`),
дальше работает тот же разбор.

Форматы: ogg/opus, mp3, m4a, wav — до 100 МБ.

### Как MCP-сервер (stdio)

```json
{
  "mcpServers": {
    "meeting-notes": {
      "command": "npx",
      "args": ["-y", "meeting-notes-spru-mcp"]
    }
  }
}
```

MCP-сервер написан на официальном Python SDK (`mcp>=2.0,<3.0`, файл `server.py`).
Если в окружении нет пакета `mcp`, бинарь сам переключается на встроенный
зависимо-безопасный JSON-RPC-сервер (`lib/meeting_notes/mcp_stdio.py`) с теми же
инструментами. Установить SDK вручную:

```bash
pip install -r requirements-mcp.txt
```

Инструменты:

| Инструмент | Что делает |
|---|---|
| `extract_meeting` | транскрипт → структура (решения, задачи, риски, вопросы) |
| `meeting_notes_markdown` | транскрипт → готовый Markdown |
| `transcribe_audio` | аудиофайл → текст (ASR) |
| `meeting_notes_from_audio` | аудиофайл → конспект (Markdown + JSON) |
| `health` | статус сервера и доступность ASR |

### Общий MCP-эндпоинт Spru

`/mcp/meeting-notes` — те же инструменты по Streamable HTTP.
Готовый публичный адрес: `https://spru-skills-mcp.spru.run/mcp/meeting-notes/mcp`.

## Пример входных данных

```
Стас: Тогда по бюджету. Ирина отвечает за медиаплан, срок до 20 января.
Ирина: Нужно согласовать креативы с агентством, я возьму это на себя, до пятницы.
Ирина: Риск в том, что бюджет может не хватит на рекламный запуск.
Стас: Договорились: пилот стартует 1 февраля, Мария отвечает за договор с банком, срок 25 января.
```

Что получится:

| Задача | Ответственный | Срок |
|---|---|---|
| Ирина отвечает за медиаплан | Ирина | 20 января |
| согласовать креативы с агентством | Ирина | пятница |
| пилот стартует 1 февраля (решение) | Мария | 25 января |

Больше примеров — в `examples/`.

## Как это работает

1. **Диалог** делится на реплики по подписи «Имя:». Если подписей нет — текст
   режется на предложения.
2. **Решения** ищутся по маркерам: «решили», «договорились», «приняли решение»,
   «утвердили», «зафиксировали».
3. **Задачи** — по маркерам: «нужно», «прошу», «отвечает за», «подготовит»,
   «назначен» и т. п.
4. **Ответственный** берётся только из явных конструкций: «ответственный — X»,
   «прошу X», «X отвечает/подготовит/напишет», «я возьму на себя». Спикер
   реплики сам по себе ответственным не считается.
5. **Срок** ищется по датам («20 января», «01.02», «25.01»), дням недели,
   «следующей неделе», «концу месяца», «в течение двух дней».
6. **Риски** — по словам «риск», «боюсь», «не уверен», «не хватит».
   Митигация вытаскивается, если есть «способ снизить…», «запасной план».
7. Всё, что не найдено, попадает в `unknowns` — это осознанный список пробелов.

## Ограничения

- Разбор детерминированный (правила), а не LLM: он не пересказывает и не
  переписывает формулировки — только вытаскивает структуру.
- Диалоги с более чем двумя участниками без подписей «Имя:» разбираются хуже:
  определить ответственного без имени нельзя, и поле останется пустым.
- Распознавание речи — отдельный сервис; офлайн-режим для аудио не поддерживается.

## Лицензия

MIT

### Все навыки линейки S.T. (21)

| Навык | npm | Репозиторий |
|---|---|---|
| meeting-notes | `meeting-notes-spru` | github.com/Stason1985/meeting-notes |
| sql-assistant | `sql-assistant-spru` | github.com/Stason1985/sql-assistant-spru |
| cold-email | `cold-email-spru` | github.com/Stason1985/cold-email-spru |
| video-studio | `video-studio-spru` | github.com/Stason1985/video-studio-spru |
| design-audit | `design-audit-spru` | github.com/Stason1985/design-audit |
| landing-composer | `landing-composer-spru` | github.com/Stason1985/landing-composer |
| motion-rules | `motion-rules-spru` | github.com/Stason1985/motion-rules |
| brand-system | `brand-system-spru` | github.com/Stason1985/brand-system |
| page-anatomy | `@szhmi/page-anatomy-spru` | github.com/Stason1985/page-anatomy |
| doc-extract | `@szhmi/doc-extract-spru` | github.com/Stason1985/doc-extract |
| pdf-report | `@szhmi/pdf-report-spru` | github.com/Stason1985/pdf-report |
| spreadsheet-insights | `@szhmi/spreadsheet-insights-spru` | github.com/Stason1985/spreadsheet-insights |
| lead-qualifier | `@szhmi/lead-qualifier-spru` | github.com/Stason1985/lead-qualifier |
| research-brief | `@szhmi/research-brief-spru` | github.com/Stason1985/research-brief |
| price-tracker | `@szhmi/price-tracker-spru` | github.com/Stason1985/price-tracker |
| trust-check | `@szhmi/trust-check-spru` | готовится |
| text-humanizer | `@szhmi/text-humanizer-spru` | готовится |
| model-router | `@szhmi/model-router-spru` | готовится |
| project-map | `@szhmi/project-map-spru` | готовится |
| minimal-code | `@szhmi/minimal-code-spru` | готовится |
| plan-verify | `@szhmi/plan-verify-spru` | готовится |

Установить всё одной командой: `npx -y @szhmi/st-skills`
