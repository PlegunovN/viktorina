"""Поле ввода текста для Pygame."""

from __future__ import annotations

import pygame

from config import (
    COLOR_INPUT_ACTIVE,
    COLOR_INPUT_BG,
    COLOR_INPUT_BORDER,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_NORMAL,
    INPUT_HEIGHT,
)
from ui.fonts import FontManager


class TextInput:
    def __init__(
        self,
        rect: pygame.Rect,
        placeholder: str = "",
        max_length: int = 20,
        font_size: int = FONT_SIZE_NORMAL,
    ):
        self.rect = rect
        self.placeholder = placeholder
        self.max_length = max_length
        self.font_size = font_size
        self.text = ""
        self.active = False
        self._cursor_timer = 0
        self._cursor_visible = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Обработать событие. Вернуть True при нажатии Enter."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)
            return False

        if not self.active:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_TAB:
                return False
            elif event.unicode and len(self.text) < self.max_length:
                # Фильтруем управляющие символы
                if event.unicode.isprintable():
                    self.text += event.unicode
        return False

    def update(self, dt_ms: float) -> None:
        self._cursor_timer += dt_ms
        if self._cursor_timer >= 500:
            self._cursor_timer -= 500
            self._cursor_visible = not self._cursor_visible

    def draw(self, surface: pygame.Surface) -> None:
        border_color = COLOR_INPUT_ACTIVE if self.active else COLOR_INPUT_BORDER
        pygame.draw.rect(surface, COLOR_INPUT_BG, self.rect, border_radius=4)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=4)

        font = FontManager.get(self.font_size)
        pad = 10

        if self.text:
            rendered = font.render(self.text, True, COLOR_TEXT)
        else:
            rendered = font.render(self.placeholder, True, COLOR_TEXT_DIM)

        # Обрезаем, если текст длиннее поля
        clip = pygame.Rect(
            self.rect.x + pad,
            self.rect.y,
            self.rect.width - pad * 2,
            self.rect.height,
        )
        y = self.rect.y + (self.rect.height - rendered.get_height()) // 2
        surface.blit(rendered, (self.rect.x + pad, y), area=None)

        # Курсор
        if self.active and self._cursor_visible:
            text_w = font.size(self.text)[0]
            cx = self.rect.x + pad + text_w + 2
            cy_top = self.rect.y + 6
            cy_bot = self.rect.y + self.rect.height - 6
            pygame.draw.line(surface, COLOR_TEXT, (cx, cy_top), (cx, cy_bot), 2)
