"""Парсер questions.txt с валидацией.

Формат файла:
    Раунды: N

    Раунд M

    Тема: Название темы
    100 | Текст вопроса | Ответ
    200 | Текст вопроса | Ответ
    ...
"""

from __future__ import annotations

import logging
import os
import re
from typing import List, Tuple

from models import Category, GameData, Question, Round

logger = logging.getLogger("viktorina")


class ParseError(Exception):
    """Ошибка парсинга файла вопросов."""

    def __init__(self, message: str, line_num: int = 0):
        self.line_num = line_num
        super().__init__(f"Строка {line_num}: {message}" if line_num else message)


def parse_questions(filepath: str) -> GameData:
    """Распарсить файл вопросов и вернуть GameData."""
    if not os.path.isfile(filepath):
        raise ParseError(f"Файл не найден: {filepath}")

    with open(filepath, encoding="utf-8") as f:
        raw_lines = f.readlines()

    lines: List[Tuple[int, str]] = []
    for i, raw in enumerate(raw_lines, start=1):
        stripped = raw.strip()
        if stripped and not stripped.startswith("#"):
            lines.append((i, stripped))

    if not lines:
        raise ParseError("Файл пуст или не содержит данных")

    data = GameData()
    idx = 0

    # --- «Раунды: N» (необязательно) ---
    line_num, line = lines[idx]
    m = re.match(r"^[Рр]аунд(?:ы|ов)?\s*:\s*(\d+)$", line)
    if m:
        data.declared_round_count = int(m.group(1))
        logger.info("Объявлено раундов: %d", data.declared_round_count)
        idx += 1

    current_round: Round | None = None
    current_category: Category | None = None

    while idx < len(lines):
        line_num, line = lines[idx]

        # --- «Раунд M» ---
        m = re.match(r"^[Рр]аунд\s+(\d+)$", line)
        if m:
            rnum = int(m.group(1))
            current_round = Round(number=rnum)
            data.rounds.append(current_round)
            current_category = None
            logger.info("Раунд %d", rnum)
            idx += 1
            continue

        # --- «Тема: ...» ---
        m = re.match(r"^[Тт]ема\s*:\s*(.+)$", line)
        if m:
            if current_round is None:
                current_round = Round(number=1)
                data.rounds.append(current_round)
            cat_name = m.group(1).strip()
            current_category = Category(name=cat_name)
            current_round.categories.append(current_category)
            logger.info("  Тема: %s", cat_name)
            idx += 1
            continue

        # --- «стоимость | вопрос | ответ» ---
        m = re.match(r"^(\d+)\s*\|\s*(.+?)\s*\|\s*(.+)$", line)
        if m:
            if current_category is None:
                raise ParseError("Вопрос без темы", line_num)
            cost = int(m.group(1))
            text = m.group(2).strip()
            answer = m.group(3).strip()
            current_category.questions.append(
                Question(cost=cost, text=text, answer=answer)
            )
            idx += 1
            continue

        raise ParseError(f"Непонятная строка: «{line}»", line_num)

    # --- Валидация ---
    if not data.rounds:
        raise ParseError("Не найдено ни одного раунда")

    for rnd in data.rounds:
        if not rnd.categories:
            raise ParseError(f"Раунд {rnd.number} не содержит тем")
        for cat in rnd.categories:
            if not cat.questions:
                raise ParseError(
                    f"Раунд {rnd.number}, тема «{cat.name}» не содержит вопросов"
                )

    total_q = sum(
        len(cat.questions) for rnd in data.rounds for cat in rnd.categories
    )
    logger.info(
        "Загружено: %d раунд(ов), %d вопрос(ов)",
        len(data.rounds),
        total_q,
    )
    return data
