"""Ядро разбора конспекта встречи (русский язык).

Правила детерминированные: из текста извлекаются только те решения, задачи,
риски и сроки, для которых в тексте есть явные маркеры. Неизвестное
помечается как `null` / "не указан" — ничего не додумывается.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Optional

# --- слова, которые не являются именами ------------------------------------
STOPWORDS = {
    "ну", "да", "ок", "окей", "хорошо", "отлично", "понятно", "согласен", "согласны",
    "договорились", "спасибо", "привет", "понял", "поняла", "так", "тогда", "и", "а",
    "но", "итак", "кстати", "смотри", "слушайте", "ребята", "коллеги", "всем", "все",
    "вопрос", "вопросы", "решение", "решения", "задача", "задачи", "план", "планы",
    "риск", "риски", "итог", "итоги", "факт", "факты", "важное", "также", "потом",
    "потому", "значит", "если", "когда", "пока", "конечно", "точно", "давайте",
    "давай", "вот", "один", "много", "мало", "не", "нет", "да", "по", "про", "из",
    "за", "до", "на", "под", "над", "при", "без", "через", "для", "против", "о",
    "об", "от", "поэтому", "кроме", "после", "перед", "между", "в", "во", "со",
    "ещё", "еще", "кто", "что", "который", "которая", "которые", "это", "этот",
    "эта", "эти", "тогда", "ещё", "мочь", "надо", "нужно", "наконец", "кстати",
    "предлагаю", "предложил", "предлагает", "считаю", "кажется", "видимо", "вероятно",
    "итог", "суть", "смысл", "вопрос", "вопросы", "тема", "цель", "цели", "проблема",
    "проблемы", "задача", "задачи", "решение", "решения", "срок", "сроки", "дедлайн",
    "присутствуют", "встречаемся", "встреча", "совещание", "созвон", "звонок", "планёрка",
    "планерка", "обсудили", "обсуждаем", "перешли", "итогом", "вкратце", "коротко",
    "по статусу", "статус", "статусы", "теперь", "дальше", "кроме того", "плюс",
    "минус", "зато", "однако", "хотя", "если", "иначе", "потому что", "так как",
}

MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
    "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11,
    "декабря": 12, "январь": 1, "февраль": 2, "март": 3, "апрель": 4, "май": 5,
    "июнь": 6, "июль": 7, "август": 8, "сентябрь": 9, "октябрь": 10,
    "ноябрь": 11, "декабрь": 12,
}

WEEKDAY_FORMS = [
    "понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье",
    "понедельника", "вторника", "среды", "четверга", "пятницы", "субботы",
    "воскресенья", "понедельнику", "вторнику", "среде", "четвергу", "пятницу",
    "субботу", "воскресенье",
]

DECISION_MARKERS = [
    "решили", "приняли решение", "принято решение", "договорились", "постановили",
    "утвердили", "утверждаем", "зафиксировали", "фиксируем", "решение —",
    "остановились на", "запускаем", "подтвердили", "согласовали", "итог:",
]

TASK_MARKERS = [
    "нужно", "необходимо", "надо", "прошу", "поручается", "поручаю", "берёт на себя",
    "берет на себя", "беру на себя", "ответственный", "ответственным", "назначаем",
    "назначен", "подготовит", "отправит", "задача", "задачу", "задачи", "возьми",
    "возьмите", "нужно будет", "просьба", "отвечает за", "напишет", "напиши",
    "проверит", "проверь", "создаст", "запустит", "согласовать", "оформить",
    "уточнить", "выяснить", "взял на себя", "взяла на себя", "взять на себя",
    "взял", "взяла", "возьмёт на себя", "возьмёт", "возьми на себя", "беру на себя",
]

# маркеры, которые убираются из начала фразы (глаголы и названия оставляем)
TASK_LEAD_MARKERS = [
    "нужно будет", "нужно", "необходимо", "надо", "прошу", "поручается", "поручаю",
    "берёт на себя", "берет на себя", "беру на себя", "ответственным", "ответственный",
    "назначен", "назначаем", "задача", "задачу", "задачи", "просьба", "возьмите",
    "возьми",
]

RISK_MARKERS = [
    "риск", "риски", "боюсь", "опасаемся", "проблема", "не уверен", "не уверена",
    "может не получиться", "может не успеть", "под угрозой", "сорвём", "сорвется",
    "тревож", "опасение", "не получится", "не хватит", "нет времени", "сложность",
]

OWNER_VERBS = ["отвечает", "берет на себя", "берёт на себя",
               "взял на себя", "взяла на себя", "взять на себя", "взял", "взяла", "подготовит", "сделает",
               "отправит", "позвонит", "напишет", "проверит", "создаст", "запустит",
               "оформит", "уточнит", "выяснит", "закрывает", "ведёт", "ведет"]

DEADLINE_STOP = ("месяц", "месяца", "месяцев", "неделя", "недели", "неделю", "недель",
                  "квартал", "год", "года", "день", "дня", "дней", "час", "часа")


@dataclass
class Item:
    text: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    confidence: str = "medium"
    speaker: Optional[str] = None
    source: str = ""
    extra: dict = field(default_factory=dict)


def _has_marker(low: str, markers: list[str]) -> bool:
    """Проверка маркера по границам слова («запустит» ≠ «запустить»)."""
    for mk in markers:
        if re.search(r"(?<![А-ЯЁа-яё])" + re.escape(mk) + r"(?![А-ЯЁа-яё])", low):
            return True
    return False


def _split_lines(text: str) -> list[str]:
    return [l.strip() for l in text.splitlines() if l.strip()]


def parse_dialogue(text: str) -> list[dict]:
    """Разбирает текст на реплики. Реплика = {speaker, text}."""
    out: list[dict] = []
    speaker_re = re.compile(r"^([А-ЯЁЁA-Z][\w .\-]{0,40}?)\s*:\s+(.*)$")
    cur_speaker = None
    for line in _split_lines(text):
        m = speaker_re.match(line)
        if m and _is_speaker_label(m.group(1)):
            cur_speaker = m.group(1).strip()
            out.append({"speaker": cur_speaker, "text": m.group(2).strip()})
        else:
            out.append({"speaker": cur_speaker, "text": line})
    return [u for u in out if u["text"]]


def _is_speaker_label(label: str) -> bool:
    label = label.strip()
    if not label or len(label) > 40:
        return False
    if label.lower() in STOPWORDS:
        return False
    words = label.split()
    if len(words) > 2:
        return False
    return all(re.fullmatch(r"[А-ЯЁЁ][а-яё\-]{1,20}", w) for w in words)


def _sentences(text: str) -> list[str]:
    # точка без пробела перед следующей заглавной: «...до пятницы.Мария подготовит...»
    text = re.sub(r"(?<=[.!?…])(?=[А-ЯЁ])", " ", text)
    parts = re.split(r"(?<=[.!?…])\s+", text)
    return [p.strip(" \t•-*—–") for p in parts if p.strip(" \t•-*—–")]


def _clean_name(tok: str) -> Optional[str]:
    tok = tok.strip(" ,.;:—-«»\"'()")
    if not tok:
        return None
    if tok.startswith("@"):
        return tok
    if not re.fullmatch(r"[А-ЯЁ][а-яё\-]{1,20}", tok):
        return None
    if tok in STOPWORDS or tok.lower() in MONTHS:
        return None
    return tok


def find_people(text: str, speakers: Optional[list[str]] = None) -> list[str]:
    """Участники: спикеры диалога + имена, встречающиеся в тексте дважды."""
    counts: dict[str, int] = {}
    for m in re.finditer(r"[А-ЯЁ][а-яё]{1,20}\b", text):
        tok = m.group(0)
        if tok in STOPWORDS or tok.lower() in MONTHS:
            continue
        before = text[:m.start()]
        prev = re.search(r"([А-ЯЁа-яёA-Za-z]+)\s*$", before)
        prev = prev.group(1).lower() if prev else ""
        # «по Крыму», «в Москве» — это место, а не человек
        if prev in {"по", "в", "во", "на", "из", "для", "к", "о", "об", "от",
                    "у", "за", "до", "при", "над", "под", "про", "без", "через",
                    "все", "всю", "весь", "наш", "наша", "мои", "мой", "только",
                    "весь", "каждый", "любой"}:
            continue
        counts[tok] = counts.get(tok, 0) + 1
    people = []
    for s in (speakers or []):
        s = _clean_name(s)
        if s and s not in people:
            people.append(s)
    for tok, c in counts.items():
        if c >= 2 and tok not in people:
            people.append(tok)
    for tok in re.findall(r"@([A-Za-z0-9_]{2,30})", text):
        if "@" + tok not in people:
            people.append("@" + tok)
    return people


def _find_owner(sentence: str, speaker: Optional[str]) -> tuple[Optional[str], str]:
    """Возвращает (имя, уверенность). Ничего не придумывает."""
    # 1. «ответственный — X»
    m = re.search(r"(?:ответственн\w*|исполнител\w*|владелец задачи)\s*[:—\-]?\s*"
                  r"([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?|@[A-Za-z0-9_]+)", sentence)
    if m:
        return _clean_name(m.group(1)), "high"
    # 2. «прошу X», «поручаю X»
    m = re.search(r"(?:прошу|поручаю)\s+([А-ЯЁ][а-яё\-]+|@[A-Za-z0-9_]+)", sentence)
    if m:
        return _clean_name(m.group(1)), "high"
    # 3. «X отвечает / берёт на себя / подготовит …»
    for verb in OWNER_VERBS:
        m = re.search(r"([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?)\s+" + verb, sentence)
        if m:
            return _clean_name(m.group(1)), "high"
    # 4. «передаём X»
    m = re.search(r"(?:переда[её]м|передали|закрепляем)\s+(?:за\s+)?"
                  r"([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?)", sentence)
    if m:
        return _clean_name(m.group(1)), "high"
    # 5. говорящий берёт на себя: «я возьму на себя», «я подготовлю»
    if speaker and re.search(r"\b(я|мне|мной)\b", sentence, re.I) and \
            re.search(r"(возьму|возьмёт|беру|подготовлю|сделаю|отправлю|напишу|уточню)", sentence, re.I):
        return _clean_name(speaker), "medium"
    # 6. «берёт на себя / взял на себя» от имени говорящего
    if speaker and re.search(r"(беру|берёт|берет|взял|взяла|возьму|возьмёт|возьмет|подготовлю|сделаю|отправлю|напишу|уточню|согласую|оформлю)",
                              sentence, re.I):
        return _clean_name(speaker), "medium"
    return None, "low"


WEEKDAY_NORM = {
    "понедельник": "понедельник", "понедельника": "понедельник", "понедельнику": "понедельник",
    "вторник": "вторник", "вторника": "вторник", "вторнику": "вторник",
    "среда": "среда", "среды": "среда", "среде": "среда",
    "четверг": "четверг", "четверга": "четверг", "четвергу": "четверг",
    "пятница": "пятница", "пятницы": "пятница", "пятницу": "пятница",
    "суббота": "суббота", "субботы": "суббота", "субботу": "суббота",
    "воскресенье": "воскресенье", "воскресенья": "воскресенье",
}


def _find_deadline(sentence: str) -> Optional[str]:
    low = sentence.lower()
    # явный «срок ...» / «дедлайн ...» — приоритетнее
    m = re.search(r"(?:срок|срока|дедлайн)\s*(?:до|к)?\s*"
                  r"(\d{1,2}\s+\w+|\d{1,2}\.\d{1,2}(?:\.\d{4})?|[а-яё]+(?:го|ой|ой|ий))", low)
    if m:
        return m.group(1).strip()
    m = re.search(r"\b(\d{1,2})\s+(" + "|".join(sorted(MONTHS.keys(), key=len, reverse=True)) + r")"
                  r"(\s+\d{4})?", low)
    if m:
        return m.group(0).strip()
    m = re.search(r"\b(\d{1,2})\.(\d{1,2})(\.\d{4})?\b", low)
    if m:
        return m.group(0)
    m = re.search(r"\b(\d{1,2})\s+числа\b", low)
    if m:
        return m.group(0)
    m = re.search(r"\b(\d{1,2})\s+(года|год|месяца|месяц)\b", low)
    if m:
        return m.group(0)
    for w in WEEKDAY_FORMS:
        if re.search(r"\b" + w + r"\b", low):
            return WEEKDAY_NORM.get(w, w)
    for w in ("сегодня", "завтра", "послезавтра"):
        if re.search(r"\b" + w + r"\b", low):
            return w
    for phrase, label in (("этой неделе", "эта неделя"), ("эту неделю", "эта неделя"),
                          ("следующей неделе", "следующая неделя"),
                          ("следующую неделю", "следующая неделя"),
                          ("следующий месяц", "следующий месяц"),
                          ("следующем месяце", "следующий месяц"),
                          ("конец недели", "конец недели"), ("конца недели", "конец недели"),
                          ("конец месяца", "конец месяца"), ("конца месяца", "конец месяца"),
                          ("концу месяца", "конец месяца"),
                          ("конец года", "конец года"), ("конца года", "конец года"),
                          ("на этой неделе", "эта неделя")):
        if phrase in low:
            return label
    m = re.search(r"в течение\s+([\w\- ]+)", low)
    if m:
        return "в течение " + m.group(1).strip()
    m = re.search(r"(\d{1,2})\s*(час|часа|часов)\b", low)
    if m:
        return m.group(0)
    return None


def _confidence(sentence: str, kind: str) -> str:
    low = sentence.lower()
    if kind == "decision" and any(k in low for k in DECISION_MARKERS):
        return "high"
    if kind == "task" and re.search(r"(ответственн\w*|прошу|поручаю|отвечает за)", low):
        return "high"
    if kind == "risk" and re.search(r"(риск|боюсь|опасаемся|проблема|не уверен)", low):
        return "high"
    return "medium"


def _strip_marker(sentence: str, markers: list[str]) -> str:
    out = sentence
    for mk in markers:
        out = re.sub(r"(?i)(?:^|[,\s—\-–:;])\s*" + re.escape(mk) + r"\s*", " ", out, count=1)
    return re.sub(r"\s{2,}", " ", out).strip(" ,;:.—–-")


def extract(text: str, source: str = "text") -> dict:
    """Главный разбор. Возвращает структурированный словарь."""
    text = (text or "").strip()
    utterances = parse_dialogue(text)
    people = find_people(text, speakers=[u["speaker"] for u in utterances if u["speaker"]])

    decisions: list[Item] = []
    tasks: list[Item] = []
    risks: list[Item] = []
    questions: list[Item] = []
    all_sentences: list[str] = []

    for utt in utterances:
        for s in _sentences(utt["text"]):
            all_sentences.append(s)
            low = s.lower()
            speaker = utt["speaker"]
            owner, _ = _find_owner(s, speaker)
            dl = _find_deadline(s)

            if _has_marker(low, DECISION_MARKERS):
                decisions.append(Item(text=_strip_marker(s, DECISION_MARKERS), owner=owner,
                                      deadline=dl, confidence=_confidence(s, "decision"),
                                      speaker=speaker, source=s))
                continue
            risk_first = bool(re.match(r"^(риск|риски|проблема|опасение|тревож)\b", low))
            if _has_marker(low, TASK_MARKERS) and not risk_first:
                tasks.append(Item(text=_strip_marker(s, TASK_LEAD_MARKERS), owner=owner, deadline=dl,
                                  confidence=_confidence(s, "task"), speaker=speaker, source=s,
                                  extra={"status": "новая"}))
            if _has_marker(low, RISK_MARKERS):
                mit = re.search(r"(митигац\w+|способ\w*\s+снизить|подстрах\w+|запасной план|"
                                r"план б)[:—\-]?\s*(.*)", low)
                risks.append(Item(text=s, owner=owner, deadline=dl,
                                  confidence=_confidence(s, "risk"), speaker=speaker, source=s,
                                  extra={"mitigation": mit.group(2).strip() if mit else None}))
            if s.endswith("?") or any(k in low for k in ("нужно уточнить", "неясно", "не понятно")):
                questions.append(Item(text=s, confidence="medium", speaker=speaker, source=s))

    seen = set()
    uniq_tasks = []
    for t in tasks:
        key = t.text.lower()[:80]
        if key in seen:
            continue
        seen.add(key)
        uniq_tasks.append(t)

    return {
        "meta": {
            "source": source,
            "chars": len(text),
            "sentences": len(all_sentences),
            "detected_language": "ru",
            "participants": people,
        },
        "summary": _summary(all_sentences, decisions),
        "decisions": [asdict(d) for d in decisions],
        "tasks": [asdict(t) for t in uniq_tasks],
        "risks": [asdict(r) for r in risks],
        "open_questions": [asdict(q) for q in questions],
        "unknowns": _unknowns(uniq_tasks, decisions),
        "notes": "Пустые поля означают, что в тексте встречи этих данных не было. "
                 "Ничего не додумывается.",
    }


def _unknowns(tasks: list[Item], decisions: list[Item]) -> list[str]:
    out = []
    for t in tasks:
        if not t.owner:
            out.append(f"Не указан ответственный: «{t.text[:80]}»")
        if not t.deadline:
            out.append(f"Не указан срок: «{t.text[:80]}»")
    for d in decisions:
        if not d.owner:
            out.append(f"Не указан ответственный за решение: «{d.text[:80]}»")
    return out


def _summary(sentences: list[str], decisions: list[Item]) -> str:
    if decisions:
        base = decisions[0].text
    elif sentences:
        base = sentences[0]
    else:
        return "Текст пуст, извлекать нечего."
    base = re.sub(r"\s+", " ", base).strip()
    return base[:400]
