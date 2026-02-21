"""Кнопка с hover и disabled-состоянием."""

from __future__ import annotations

from typing import Optional, Tuple

import pygame

from config import (
    COLOR_BUTTON,
    COLOR_BUTTON_DISABLED,
    COLOR_BUTTON_HOVER,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_NORMAL,
)
from ui.fonts import FontManager

Color = Tuple[int, int, int]


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        color: Color = COLOR_BUTTON,
        hover_color: Color = COLOR_BUTTON_HOVER,
        text_color: Color = COLOR_TEXT,
        font_size: int = FONT_SIZE_NORMAL,
        bold: bool = True,
        enabled: bool = True,
    ):
        self.rect = rect
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font_size = font_size
        self.bold = bold
        self.enabled = enabled
        self._hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Вернуть True, если кнопка нажата."""
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.enabled:
            color = COLOR_BUTTON_DISABLED
            text_color = COLOR_TEXT_DIM
        elif self._hovered:
            color = self.hover_color
            text_color = self.text_color
        else:
            color = self.color
            text_color = self.text_color

        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        font = FontManager.get(self.font_size, bold=self.bold)
        rendered = font.render(self.text, True, text_color)
        x = self.rect.x + (self.rect.width - rendered.get_width()) // 2
        y = self.rect.y + (self.rect.height - rendered.get_height()) // 2
        surface.blit(rendered, (x, y))
