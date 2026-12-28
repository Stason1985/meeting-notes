#!/usr/bin/env python3
"""MCP-сервер «Конспекты встреч RU» (meeting-notes-spru) на официальном Python SDK.

Запуск (stdio-транспорт):
    python3 server.py

Требуется SDK:
    pip install "mcp>=2.0,<3.0"

Инструменты:
    extract_meeting         — разбор текста встречи -> структурированный JSON
    meeting_notes_markdown  — конспект встречи в Markdown
    transcribe_audio        — распознавание речи в аудиофайле
    meeting_notes_from_audio— аудио -> Markdown + JSON
"""
from __future__ import annotations

import asyncio
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "lib"))

from mcp.server import MCPServer  # noqa: E402  (официальный MCP SDK)

from meeting_notes import asr as asr_mod  # noqa: E402
from meeting_notes.core import extract  # noqa: E402
from meeting_notes.render import render_markdown  # noqa: E402

__version__ = "0.1.2"

server = MCPServer(
    name="meeting-notes-spru",
    title="Конспекты встреч RU",
    version=__version__,
    instructions=(
        "Конспекты русскоязычных встреч: принимает текст или аудио и возвращает "
        "Markdown + JSON (решения, задачи с ответственными и сроками, риски, вопросы). "
        "Не выдумывает отсутствующие детали — неизвестное помечает явно."
    ),
)


@server.tool(
    name="extract_meeting",
    description="Разбирает текст русскоязычной встречи и возвращает JSON: участники, решения, задачи (ответственный, срок), риски, открытые вопросы и неизвестные данные.",
)
def extract_meeting(text: str, source: str = "text") -> dict:
    """Извлечь структуру встречи из текста."""
    result = extract(text, source=source)
    return result


@server.tool(
    name="meeting_notes_markdown",
    description="Делает конспект встречи в Markdown: решения, таблица задач с ответственными и сроками, риски, открытые вопросы, неизвестные данные.",
)
def meeting_notes_markdown(text: str, source: str = "text", include_transcript: bool = False) -> str:
    """Собрать Markdown-конспект по тексту встречи."""
    result = extract(text, source=source)
    return render_markdown(result, transcript=text if include_transcript else None)


@server.tool(
    name="transcribe_audio",
    description="Распознаёт речь в аудиофайле (wav/mp3/m4a/ogg, до 100 МБ) через whisper.cpp и возвращает текст встречи.",
)
def transcribe_audio(path: str, asr_url: str = "") -> dict:
    """Распознать аудиофайл в текст."""
    return asr_mod.transcribe_file(path, base_url=asr_url) if asr_url else asr_mod.transcribe_file(path)


@server.tool(
    name="meeting_notes_from_audio",
    description="Полный цикл по аудиофайлу встречи: распознавание речи -> конспект в Markdown и JSON (решения, задачи с ответственными и сроками, риски).",
)
def meeting_notes_from_audio(path: str, asr_url: str = "") -> dict:
    """Аудио -> Markdown + JSON конспект."""
    asr_result = asr_mod.transcribe_file(path, base_url=asr_url) if asr_url else asr_mod.transcribe_file(path)
    transcript = asr_result.get("text", "")
    result = extract(transcript, source=f"audio:{path}")
    return {"markdown": render_markdown(result), "data": result, "asr": asr_result}


@server.tool(
    name="health",
    description="Проверяет доступность сервера распознавания речи (ASR) и версию пакета.",
)
def health() -> dict:
    """Диагностика сервера и ASR."""
    try:
        asr_state = asr_mod.health()
    except Exception as e:  # noqa
        asr_state = {"ok": False, "error": str(e)}
    return {"ok": True, "version": __version__, "asr": asr_state}


def main() -> None:
    """Запуск MCP-сервера в stdio-режиме."""
    asyncio.run(server.run_stdio_async())


if __name__ == "__main__":
    main()
