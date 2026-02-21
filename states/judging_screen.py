"""Оценка ответа ведущим: «Верно» / «Неверно»."""

from __future__ import annotations

import logging
from typing import Any, Optional

import pygame

from config import (
    BUTTON_HEIGHT,
    COLOR_GOLD,
    COLOR_GREEN,
    COLOR_GREEN_HOVER,
    COLOR_RED,
    COLOR_RED_HOVER,
    COLOR_TEXT,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    PLAYER_COLORS,
)
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager
from ui.renderer import draw_text_wrapped

logger = logging.getLogger("viktorina")


class JudgingScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self._btn_correct: Optional[Button] = None
        self._btn_wrong: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        self._rebuild_buttons()

    def _rebuild_buttons(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()
        btn_w = 200
        gap = 40
        y = sh // 2 + 60

        self._btn_correct = Button(
            pygame.Rect(sw // 2 - btn_w - gap // 2, y, btn_w, BUTTON_HEIGHT + 10),
            "Верно  \u2713",
            color=COLOR_GREEN,
            hover_color=COLOR_GREEN_HOVER,
            font_size=FONT_SIZE_NORMAL,
        )
        self._btn_wrong = Button(
            pygame.Rect(sw // 2 + gap // 2, y, btn_w, BUTTON_HEIGHT + 10),
            "Неверно  \u2717",
            color=COLOR_RED,
            hover_color=COLOR_RED_HOVER,
            font_size=FONT_SIZE_NORMAL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild_buttons()
            return None

        if self._btn_correct and self._btn_correct.handle_event(event):
            return self._correct()

        if self._btn_wrong and self._btn_wrong.handle_event(event):
            return self._wrong()

        return None

    def _correct(self) -> str:
        idx = self.game.answering_player_index
        q = self.game.current_question
        if idx >= 0 and q:
            self.game.players[idx].score += q.cost
            q.played = True
            # Активный ход переходит к ответившему правильно
            self.game.active_player_index = idx
            logger.info(
                "%s: ВЕРНО (+%d), счёт=%d",
                self.game.players[idx].name,
                q.cost,
                self.game.players[idx].score,
            )
        return "answer"

    def _wrong(self) -> str:
        idx = self.game.answering_player_index
        q = self.game.current_question
        if idx >= 0 and q:
            self.game.players[idx].score -= q.cost
            self.game.players[idx].can_answer = False
            self.game.players_who_answered_wrong.add(idx)
            logger.info(
                "%s: НЕВЕРНО (−%d), счёт=%d",
                self.game.players[idx].name,
                q.cost,
                self.game.players[idx].score,
            )

        # Если все ответили неправильно → показать ответ
        all_answered = all(
            not p.can_answer for p in self.game.players
        )
        if all_answered:
            if q:
                q.played = True
            return "answer"

        # Иначе возвращаемся к вопросу (таймер возобновляется)
        self.game.answering_player_index = -1
        self.game.timer.resume()
        return "question"

    def update(self, dt_ms: float) -> Optional[str]:
        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()
        sh = surface.get_height()
        q = self.game.current_question
        idx = self.game.answering_player_index

        # Вопрос
        if q:
            text_rect = pygame.Rect(40, 30, sw - 80, sh // 2 - 60)
            draw_text_wrapped(surface, q.text, text_rect, COLOR_TEXT, FONT_SIZE_MEDIUM)

        # Кто отвечает
        if 0 <= idx < len(self.game.players):
            player = self.game.players[idx]
            color = PLAYER_COLORS[player.color_index % len(PLAYER_COLORS)]
            font_who = FontManager.get(FONT_SIZE_LARGE, bold=True)
            who = font_who.render(f"Отвечает: {player.name}", True, color)
            surface.blit(who, ((sw - who.get_width()) // 2, sh // 2 - 10))

        # Кнопки
        if self._btn_correct:
            self._btn_correct.draw(surface)
        if self._btn_wrong:
            self._btn_wrong.draw(surface)
