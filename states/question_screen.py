"""Экран вопроса: текст, таймер, кнопки игроков, кнопка «Показать ответ»."""

from __future__ import annotations

import logging
from typing import Any, Optional

import pygame

from config import (
    BUTTON_HEIGHT,
    COLOR_BG_LIGHT,
    COLOR_BUTTON,
    COLOR_BUTTON_HOVER,
    COLOR_GOLD,
    COLOR_RED,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    FONT_SIZE_SMALL,
    KEY_PAUSE,
    PLAYER_COLORS,
    PLAYER_KEYS,
    QUESTION_TIME_SEC,
)
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager
from ui.renderer import draw_text_wrapped, draw_timer_bar

logger = logging.getLogger("viktorina")


class QuestionScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self._player_buttons: list[Button] = []
        self._btn_show_answer: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        self.game.timer.start(QUESTION_TIME_SEC)
        self.game.answering_player_index = -1
        self._rebuild_buttons()
        q = self.game.current_question
        logger.info("Вопрос: %s (ответ: %s)", q.text if q else "?", q.answer if q else "?")

    def _rebuild_buttons(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()
        n = len(self.game.players)

        # Кнопки игроков внизу
        btn_w = min(200, (sw - 40) // max(n, 1) - 10)
        total_w = n * btn_w + (n - 1) * 10
        start_x = (sw - total_w) // 2
        y = sh - 130

        self._player_buttons = []
        for i, player in enumerate(self.game.players):
            color = PLAYER_COLORS[player.color_index % len(PLAYER_COLORS)]
            hover = tuple(min(c + 30, 255) for c in color)
            rect = pygame.Rect(start_x + i * (btn_w + 10), y, btn_w, BUTTON_HEIGHT)
            key_hint = str(i + 1)
            btn = Button(
                rect,
                f"{player.name} [{key_hint}]",
                color=color,
                hover_color=hover,
                font_size=FONT_SIZE_SMALL,
                enabled=player.can_answer,
            )
            self._player_buttons.append(btn)

        # Кнопка «Показать ответ»
        self._btn_show_answer = Button(
            pygame.Rect((sw - 240) // 2, sh - 65, 240, 44),
            "Показать ответ",
            font_size=FONT_SIZE_SMALL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild_buttons()
            return None

        if event.type == pygame.KEYDOWN:
            # Пауза/возобновление таймера
            if event.key in KEY_PAUSE:
                if self.game.timer.running:
                    self.game.timer.pause()
                    logger.info("Таймер на паузе")
                else:
                    self.game.timer.resume()
                    logger.info("Таймер возобновлён")
                return None

            # Клавиши игроков (1–4)
            for i, key in enumerate(PLAYER_KEYS):
                if event.key == key and i < len(self.game.players):
                    return self._select_player(i)

        # Кнопки игроков
        for i, btn in enumerate(self._player_buttons):
            if btn.handle_event(event):
                return self._select_player(i)

        # «Показать ответ»
        if self._btn_show_answer and self._btn_show_answer.handle_event(event):
            return "answer"

        return None

    def _select_player(self, idx: int) -> Optional[str]:
        player = self.game.players[idx]
        if not player.can_answer:
            return None
        self.game.answering_player_index = idx
        self.game.timer.pause()
        logger.info("Отвечает: %s", player.name)
        return "judging"

    def update(self, dt_ms: float) -> Optional[str]:
        self.game.timer.update(dt_ms)

        # Обновляем enabled у кнопок
        for i, btn in enumerate(self._player_buttons):
            btn.enabled = self.game.players[i].can_answer

        if self.game.timer.expired:
            logger.info("Время вышло")
            return "answer"

        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()
        sh = surface.get_height()
        q = self.game.current_question
        if not q:
            return

        # Стоимость вопроса
        font_cost = FontManager.get(FONT_SIZE_MEDIUM, bold=True)
        cost_surf = font_cost.render(str(q.cost), True, COLOR_GOLD)
        surface.blit(cost_surf, ((sw - cost_surf.get_width()) // 2, 20))

        # Текст вопроса
        text_rect = pygame.Rect(40, 70, sw - 80, sh - 260)
        draw_text_wrapped(
            surface, q.text, text_rect, COLOR_TEXT, FONT_SIZE_LARGE, bold=False
        )

        # Полоса таймера
        bar_rect = pygame.Rect(40, sh - 180, sw - 80, 20)
        draw_timer_bar(surface, bar_rect, self.game.timer.fraction_left)

        # Время
        font_time = FontManager.get(FONT_SIZE_SMALL)
        secs = int(self.game.timer.seconds_left)
        time_label = font_time.render(f"{secs} сек", True, COLOR_TEXT_DIM)
        surface.blit(time_label, (bar_rect.right - time_label.get_width(), bar_rect.y - 22))

        # Пауза
        if not self.game.timer.running and not self.game.timer.expired:
            pause_label = font_time.render("ПАУЗА (P/Space)", True, COLOR_GOLD)
            surface.blit(pause_label, (bar_rect.x, bar_rect.y - 22))

        # Кнопки игроков
        for btn in self._player_buttons:
            btn.draw(surface)

        # Кнопка «Показать ответ»
        if self._btn_show_answer:
            self._btn_show_answer.draw(surface)
