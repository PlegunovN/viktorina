"""Показ правильного ответа, затем возврат к полю / следующий раунд."""

from __future__ import annotations

import logging
from typing import Any, Optional

import pygame

from config import (
    BUTTON_HEIGHT,
    COLOR_BUTTON,
    COLOR_BUTTON_HOVER,
    COLOR_GOLD,
    COLOR_GREEN,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    FONT_SIZE_SMALL,
)
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager
from ui.renderer import draw_text_wrapped

logger = logging.getLogger("viktorina")


class AnswerScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self._btn_continue: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        # Помечаем вопрос как сыгранный (если ещё не помечен)
        q = self.game.current_question
        if q and not q.played:
            q.played = True

        self._rebuild()
        logger.info("Показ ответа: %s", q.answer if q else "?")

    def _rebuild(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()
        self._btn_continue = Button(
            pygame.Rect((sw - 240) // 2, sh - 100, 240, BUTTON_HEIGHT),
            "Продолжить",
            font_size=FONT_SIZE_NORMAL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild()
            return None

        if self._btn_continue and self._btn_continue.handle_event(event):
            return self._next()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return self._next()

        return None

    def _next(self) -> str:
        rnd = self.game.current_round
        if rnd and rnd.all_played:
            # Последний раунд?
            if self.game.current_round_index >= len(self.game.game_data.rounds) - 1:
                return "final"
            return "round_end"
        return "board"

    def update(self, dt_ms: float) -> Optional[str]:
        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()
        sh = surface.get_height()
        q = self.game.current_question

        # Заголовок
        font_hdr = FontManager.get(FONT_SIZE_MEDIUM, bold=True)
        hdr = font_hdr.render("Правильный ответ", True, COLOR_GOLD)
        surface.blit(hdr, ((sw - hdr.get_width()) // 2, 40))

        # Текст вопроса (мелко)
        if q:
            q_rect = pygame.Rect(60, 100, sw - 120, sh // 3 - 80)
            draw_text_wrapped(surface, q.text, q_rect, COLOR_TEXT_DIM, FONT_SIZE_SMALL)

            # Ответ
            a_rect = pygame.Rect(60, sh // 3 + 30, sw - 120, sh // 3)
            draw_text_wrapped(
                surface, q.answer, a_rect, COLOR_GREEN, FONT_SIZE_LARGE, bold=True
            )

        # Кнопка
        if self._btn_continue:
            self._btn_continue.draw(surface)
