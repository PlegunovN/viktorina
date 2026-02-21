"""Стартовый экран: ввод имён, выбор количества игроков, начало игры."""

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
    COLOR_GREEN,
    COLOR_GREEN_HOVER,
    COLOR_RED,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_HUGE,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    FONT_SIZE_SMALL,
    INPUT_HEIGHT,
    MAX_PLAYERS,
    MIN_PLAYERS,
    PLAYER_COLORS,
)
from models import Player
from states.base_state import BaseState
from ui.button import Button
from ui.fonts import FontManager
from ui.text_input import TextInput

logger = logging.getLogger("viktorina")


class StartScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.num_players = 2
        self.inputs: list[TextInput] = []
        self.btn_start: Optional[Button] = None
        self.btn_minus: Optional[Button] = None
        self.btn_plus: Optional[Button] = None
        self.btn_reload: Optional[Button] = None

    def enter(self, **kwargs: Any) -> None:
        self.num_players = 2
        self._rebuild_inputs()

    def _rebuild_inputs(self) -> None:
        sw = self.game.screen.get_width()
        sh = self.game.screen.get_height()

        input_w = min(360, sw - 100)
        cx = sw // 2

        # Стартовая Y с учётом заголовка и отступов
        start_y = 200

        self.inputs = []
        for i in range(self.num_players):
            y = start_y + i * (INPUT_HEIGHT + 16)
            rect = pygame.Rect(cx - input_w // 2, y, input_w, INPUT_HEIGHT)
            inp = TextInput(rect, placeholder=f"Игрок {i + 1}", max_length=16)
            self.inputs.append(inp)

        # Кнопки ± для числа игроков
        btn_w = 44
        controls_y = start_y - 56
        self.btn_minus = Button(
            pygame.Rect(cx - input_w // 2, controls_y, btn_w, 40),
            "−",
            font_size=FONT_SIZE_MEDIUM,
            enabled=self.num_players > MIN_PLAYERS,
        )
        self.btn_plus = Button(
            pygame.Rect(cx + input_w // 2 - btn_w, controls_y, btn_w, 40),
            "+",
            font_size=FONT_SIZE_MEDIUM,
            enabled=self.num_players < MAX_PLAYERS,
        )

        # Кнопка «Начать»
        last_input_bottom = start_y + self.num_players * (INPUT_HEIGHT + 16)
        btn_start_y = last_input_bottom + 24
        self.btn_start = Button(
            pygame.Rect(cx - 120, btn_start_y, 240, BUTTON_HEIGHT),
            "Начать игру",
            color=COLOR_GREEN,
            hover_color=COLOR_GREEN_HOVER,
            font_size=FONT_SIZE_NORMAL,
        )

        # Кнопка перезагрузки вопросов (если есть ошибка)
        self.btn_reload = Button(
            pygame.Rect(cx - 120, btn_start_y + BUTTON_HEIGHT + 12, 240, 40),
            "Перезагрузить вопросы",
            font_size=FONT_SIZE_SMALL,
        )

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._rebuild_inputs()
            return None

        # Кнопки ± игроков
        if self.btn_minus and self.btn_minus.handle_event(event):
            if self.num_players > MIN_PLAYERS:
                self.num_players -= 1
                self._rebuild_inputs()
                return None

        if self.btn_plus and self.btn_plus.handle_event(event):
            if self.num_players < MAX_PLAYERS:
                self.num_players += 1
                self._rebuild_inputs()
                return None

        # Перезагрузка вопросов
        if self.btn_reload and self.btn_reload.handle_event(event):
            self.game._load_questions()
            return None

        # Поля ввода
        for inp in self.inputs:
            inp.handle_event(event)

        # Кнопка «Начать»
        if self.btn_start and self.btn_start.handle_event(event):
            return self._try_start()

        # Enter на последнем поле
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return self._try_start()

        return None

    def _try_start(self) -> Optional[str]:
        if self.game.parse_error or self.game.game_data is None:
            return None

        names = []
        for i, inp in enumerate(self.inputs):
            name = inp.text.strip() or f"Игрок {i + 1}"
            names.append(name)

        self.game.players = [
            Player(name=n, score=0, color_index=i)
            for i, n in enumerate(names)
        ]
        self.game.current_round_index = 0
        self.game.active_player_index = 0
        logger.info("Начало игры: %s", [p.name for p in self.game.players])
        return "board"

    def update(self, dt_ms: float) -> Optional[str]:
        for inp in self.inputs:
            inp.update(dt_ms)
        # Доступность кнопки «Начать»
        if self.btn_start:
            self.btn_start.enabled = (
                self.game.game_data is not None and self.game.parse_error is None
            )
        return None

    def draw(self, surface: pygame.Surface) -> None:
        sw = surface.get_width()

        # Заголовок
        font_title = FontManager.get(FONT_SIZE_HUGE, bold=True)
        title = font_title.render("Своя Игра", True, COLOR_GOLD)
        surface.blit(title, ((sw - title.get_width()) // 2, 40))

        # Ошибка парсинга
        if self.game.parse_error:
            font_err = FontManager.get(FONT_SIZE_SMALL)
            err = font_err.render(
                f"Ошибка: {self.game.parse_error}", True, COLOR_RED
            )
            surface.blit(err, ((sw - err.get_width()) // 2, 120))
            if self.btn_reload:
                self.btn_reload.draw(surface)
            return

        # Подпись «Игроки: N»
        font_sub = FontManager.get(FONT_SIZE_NORMAL)
        sub = font_sub.render(f"Игроки: {self.num_players}", True, COLOR_TEXT)
        cx = sw // 2
        surface.blit(sub, ((sw - sub.get_width()) // 2, 152))

        # Кнопки ±
        if self.btn_minus:
            self.btn_minus.draw(surface)
        if self.btn_plus:
            self.btn_plus.draw(surface)

        # Поля ввода с цветовыми метками
        for i, inp in enumerate(self.inputs):
            # Цветная полоска слева
            color = PLAYER_COLORS[i % len(PLAYER_COLORS)]
            bar = pygame.Rect(inp.rect.x - 12, inp.rect.y, 6, inp.rect.height)
            pygame.draw.rect(surface, color, bar, border_radius=3)
            inp.draw(surface)

        # Кнопка «Начать»
        if self.btn_start:
            self.btn_start.draw(surface)
