"""Промежуточный экран между раундами."""

from __future__ import annotations

import logging
from typing import Any, Optional

import pygame

from config import (
    BUTTON_HEIGHT,
    COLOR_GOLD,
    COLOR_TEXT,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    FONT_SIZE_SMALL,
    PLAYER_COLORS,
)
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager

logger = logging.getLogger("viktorina")


class RoundEndScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self._btn_next: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        self._rebuild()
        logger.info("Конец раунда %d", self.game.current_round_index + 1)

    def _rebuild(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()
        self._btn_next = Button(
            pygame.Rect((sw - 280) // 2, sh - 100, 280, BUTTON_HEIGHT),
            "Следующий раунд",
            font_size=FONT_SIZE_NORMAL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild()
            return None

        if self._btn_next and self._btn_next.handle_event(event):
            return self._go_next()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return self._go_next()

        return None

    def _go_next(self) -> str:
        self.game.current_round_index += 1
        logger.info("Переход к раунду %d", self.game.current_round_index + 1)
        return "board"

    def update(self, dt_ms: float) -> Optional[str]:
        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()
        sh = surface.get_height()

        # Заголовок
        font_hdr = FontManager.get(FONT_SIZE_LARGE, bold=True)
        hdr = font_hdr.render(
            f"Раунд {self.game.current_round_index + 1} завершён!",
            True,
            COLOR_GOLD,
        )
        surface.blit(hdr, ((sw - hdr.get_width()) // 2, 60))

        # Таблица очков
        sorted_players = sorted(self.game.players, key=lambda p: p.score, reverse=True)
        font_name = FontManager.get(FONT_SIZE_MEDIUM, bold=True)
        font_score = FontManager.get(FONT_SIZE_MEDIUM)
        y = 160
        for i, player in enumerate(sorted_players):
            color = PLAYER_COLORS[player.color_index % len(PLAYER_COLORS)]
            name_surf = font_name.render(f"{i + 1}. {player.name}", True, color)
            score_surf = font_score.render(str(player.score), True, COLOR_TEXT)
            surface.blit(name_surf, (sw // 2 - 200, y))
            surface.blit(score_surf, (sw // 2 + 100, y))
            y += 50

        # Кнопка
        if self._btn_next:
            self._btn_next.draw(surface)
