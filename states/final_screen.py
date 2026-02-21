"""Финальный экран с победителем и итогами."""

from __future__ import annotations

import logging
from typing import Any, Optional

import pygame

from config import (
    BUTTON_HEIGHT,
    COLOR_GOLD,
    COLOR_GREEN,
    COLOR_GREEN_HOVER,
    COLOR_TEXT,
    FONT_SIZE_HUGE,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    PLAYER_COLORS,
)
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager

logger = logging.getLogger("viktorina")


class FinalScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self._btn_new_game: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        self._rebuild()
        winner = max(self.game.players, key=lambda p: p.score) if self.game.players else None
        logger.info(
            "Финал! Победитель: %s (%d)",
            winner.name if winner else "?",
            winner.score if winner else 0,
        )

    def _rebuild(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()
        self._btn_new_game = Button(
            pygame.Rect((sw - 240) // 2, sh - 100, 240, BUTTON_HEIGHT),
            "Новая игра",
            color=COLOR_GREEN,
            hover_color=COLOR_GREEN_HOVER,
            font_size=FONT_SIZE_NORMAL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild()
            return None

        if self._btn_new_game and self._btn_new_game.handle_event(event):
            return self._new_game()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return self._new_game()

        return None

    def _new_game(self) -> str:
        # Перезагружаем вопросы для свежего состояния
        self.game._load_questions()
        logger.info("Новая игра")
        return "start"

    def update(self, dt_ms: float) -> Optional[str]:
        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()
        sh = surface.get_height()

        sorted_players = sorted(self.game.players, key=lambda p: p.score, reverse=True)

        # Победитель
        if sorted_players:
            winner = sorted_players[0]
            color = PLAYER_COLORS[winner.color_index % len(PLAYER_COLORS)]

            font_title = FontManager.get(FONT_SIZE_HUGE, bold=True)
            title = font_title.render("Победитель!", True, COLOR_GOLD)
            surface.blit(title, ((sw - title.get_width()) // 2, 40))

            font_winner = FontManager.get(FONT_SIZE_LARGE, bold=True)
            name_surf = font_winner.render(winner.name, True, color)
            surface.blit(name_surf, ((sw - name_surf.get_width()) // 2, 130))

            font_score = FontManager.get(FONT_SIZE_LARGE)
            score_surf = font_score.render(f"{winner.score} очков", True, COLOR_TEXT)
            surface.blit(score_surf, ((sw - score_surf.get_width()) // 2, 190))

        # Таблица остальных
        font_name = FontManager.get(FONT_SIZE_MEDIUM, bold=True)
        font_sc = FontManager.get(FONT_SIZE_MEDIUM)
        y = 280
        for i, player in enumerate(sorted_players):
            color = PLAYER_COLORS[player.color_index % len(PLAYER_COLORS)]
            name_s = font_name.render(f"{i + 1}. {player.name}", True, color)
            sc_s = font_sc.render(str(player.score), True, COLOR_TEXT)
            surface.blit(name_s, (sw // 2 - 200, y))
            surface.blit(sc_s, (sw // 2 + 100, y))
            y += 50

        # Кнопка «Новая игра»
        if self._btn_new_game:
            self._btn_new_game.draw(surface)
