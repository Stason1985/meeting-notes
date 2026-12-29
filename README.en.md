# Meeting Notes RU (meeting-notes-spru)

<!-- skills.sh -->
[![skills.sh](https://skills.sh/Stason1985/meeting-notes)](https://skills.sh/Stason1985/meeting-notes) · [skills.sh listing](https://skills.sh/Stason1985/meeting-notes) · [meeting-notes-spru on npm](https://www.npmjs.com/package/meeting-notes-spru)

## Install into an AI agent (skills.sh)

```bash
npx skills add Stason1985/meeting-notes
```

### All 21 S.T. skills in one command

```bash
npx -y @szhmi/st-skills
```
npx -y @szhmi/st-skills

Or from GitHub (the same set of 21 skills):
```bash
npx -y skills add Stason1985/st-skills
```

Installs the whole line (21 skills) into `~/.agents/skills`: meeting notes, SQL, cold email, video,
design, landing pages, motion, brand, documents, leads, research, price tracking and checks.
Site: <https://st-skills.ru> · agent catalog: <https://spru-skills-mcp.spru.run/.well-known/ai-catalog.json>

Разбирает русскую встречу (текст или аудио) на решения, задачи, риски и открытые вопросы. Installing the skill is free.

The same skill as an npm package (npx, nothing to install in your project):

```bash
npx meeting-notes-spru --help
```


Turns a Russian-language meeting — **text or audio** — into four structured slices:

- **decisions** — what was settled;
- **tasks** — with owners and deadlines;
- **risks** — what may go wrong;
- **open questions** — what stayed unanswered.

Output is **Markdown** (for humans) plus **JSON** (for CRM, task trackers, agents).

Core rule: **nothing is invented**. If the call mentioned no deadline or no owner,
the field stays empty and the gap is listed under "Чего нет в тексте".

## Install

```bash
npm i meeting-notes-spru
```

Requires Python 3.9+ (standard library only, no pip dependencies). Verify:

```bash
npx meeting-notes-spru --check
```

`--check` does real work: it parses a Russian meeting from `examples/`, counts
decisions/tasks/risks and — if the audio sample is present — actually uploads it
to the ASR service and builds an end-to-end summary.

## Usage

### Text

```bash
npx meeting-notes-spru --text transcript.txt --out ./notes
```

Produces `notes.md`, `notes.json`, `transcript.txt` in `./notes`.
Add `--json` to print JSON to stdout.

### Audio

```bash
npx meeting-notes-spru --audio meeting.ogg --out ./notes
```

Audio is transcribed by the ASR service (`https://asr-szhmi.spru.run/asr` by
default; override with `--asr-url` or `MEETING_NOTES_ASR_URL`), then parsed by
the same engine. Formats: ogg/opus, mp3, m4a, wav — up to 100 MB.

### As an MCP server (stdio)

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

Tools: `extract_meeting`, `meeting_notes_markdown`, `transcribe_audio`,
`meeting_notes_from_audio`, `health`.

The MCP server is built on the official Python SDK (`mcp>=2.0,<3.0`, file
`server.py`). If the `mcp` package is not installed, the binary automatically
falls back to the bundled dependency-free JSON-RPC server
(`lib/meeting_notes/mcp_stdio.py`) with the same tools. Install the SDK
manually with `pip install -r requirements-mcp.txt`.

### Shared Spru MCP endpoint

`/mcp/meeting-notes` — the same tools over Streamable HTTP.
Public URL: `https://spru-skills-mcp.spru.run/mcp/meeting-notes/mcp`.

## Example

```
Стас: Тогда по бюджету. Ирина отвечает за медиаплан, срок до 20 января.
Ирина: Нужно согласовать креативы с агентством, я возьму это на себя, до пятницы.
Ирина: Риск в том, что бюджет может не хватит на рекламный запуск.
Стас: Договорились: пилот стартует 1 февраля, Мария отвечает за договор с банком, срок 25 января.
```

| Task | Owner | Deadline |
|---|---|---|
| Ирина отвечает за медиаплан | Ирина | 20 января |
| согласовать креативы с агентством | Ирина | пятница |
| пилот стартует 1 февраля (decision) | Мария | 25 января |

More samples live in `examples/`.

## How it works

1. Dialogue is split into turns by `Name:` labels; without labels the text is
   split into sentences.
2. **Decisions** are found by markers: «решили», «договорились», «приняли решение»,
   «утвердили», «зафиксировали».
3. **Tasks** by markers: «нужно», «прошу», «отвечает за», «подготовит», «назначен».
4. **Owner** is only taken from explicit constructions («ответственный — X»,
   «прошу X», «X отвечает/подготовит/напишет», «я возьму на себя»). The speaker of
   the turn is not treated as the owner by default.
5. **Deadline** from dates («20 января», «01.02»), weekdays, «следующей неделе»,
   «концу месяца», «в течение двух дней».
6. **Risks** by «риск», «боюсь», «не уверен», «не хватит»; mitigation is pulled
   out when «запасной план» / «способ снизить» is present.
7. Everything not found lands in `unknowns` — a deliberate list of gaps.

## Limitations

- Parsing is rule-based, not LLM-based: it does not paraphrase or rewrite.
- Dialogues with several speakers and no `Name:` labels parse worse — an owner
  cannot be guessed, so the field stays empty.
- Speech recognition is a separate service; audio does not work offline.

## License

MIT

### The full S.T. line (21 skills)

| Skill | npm | Repository |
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
| trust-check | `@szhmi/trust-check-spru` | pending |
| text-humanizer | `@szhmi/text-humanizer-spru` | pending |
| model-router | `@szhmi/model-router-spru` | pending |
| project-map | `@szhmi/project-map-spru` | pending |
| minimal-code | `@szhmi/minimal-code-spru` | pending |
| plan-verify | `@szhmi/plan-verify-spru` | pending |

Install everything with one command: `npx -y @szhmi/st-skills`
