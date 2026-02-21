"""Хелперы отрисовки: draw_text_centered, draw_text_wrapped, draw_timer_bar."""

from __future__ import annotations

from typing import Optional, Tuple

import pygame

from config import (
    COLOR_TEXT,
    COLOR_TIMER_BAR,
    COLOR_TIMER_BAR_LOW,
    FONT_SIZE_NORMAL,
    TIMER_BAR_LOW_THRESHOLD,
)
from ui.fonts import FontManager

Color = Tuple[int, int, int]


def draw_text_centered(
    surface: pygame.Surface,
    text: str,
    rect: pygame.Rect,
    color: Color = COLOR_TEXT,
    font_size: int = FONT_SIZE_NORMAL,
    bold: bool = False,
) -> None:
    """Отрисовать текст по центру rect."""
    font = FontManager.get(font_size, bold=bold)
    rendered = font.render(text, True, color)
    x = rect.x + (rect.width - rendered.get_width()) // 2
    y = rect.y + (rect.height - rendered.get_height()) // 2
    surface.blit(rendered, (x, y))


def draw_text_wrapped(
    surface: pygame.Surface,
    text: str,
    rect: pygame.Rect,
    color: Color = COLOR_TEXT,
    font_size: int = FONT_SIZE_NORMAL,
    bold: bool = False,
    line_spacing: int = 6,
) -> None:
    """Отрисовать текст с переносом строк, центрируя блок по вертикали и по горизонтали."""
    font = FontManager.get(font_size, bold=bold)
    words = text.split()
    lines: list[str] = []
    current_line = ""

    for word in words:
        test = f"{current_line} {word}".strip()
        w, _ = font.size(test)
        if w <= rect.width - 20:
            current_line = test
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    if not lines:
        return

    line_h = font.get_linesize()
    total_h = len(lines) * line_h + (len(lines) - 1) * line_spacing
    start_y = rect.y + (rect.height - total_h) // 2

    for i, line in enumerate(lines):
        rendered = font.render(line, True, color)
        x = rect.x + (rect.width - rendered.get_width()) // 2
        y = start_y + i * (line_h + line_spacing)
        surface.blit(rendered, (x, y))


def draw_timer_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fraction: float,
    bg_color: Color = (30, 30, 50),
) -> None:
    """Отрисовать полосу таймера."""
    pygame.draw.rect(surface, bg_color, rect)
    if fraction > 0:
        bar_color = COLOR_TIMER_BAR if fraction > TIMER_BAR_LOW_THRESHOLD else COLOR_TIMER_BAR_LOW
        bar_rect = pygame.Rect(rect.x, rect.y, int(rect.width * fraction), rect.height)
        pygame.draw.rect(surface, bar_color, bar_rect)
    pygame.draw.rect(surface, (80, 80, 120), rect, 1)
