"""Класс Game: state machine, главный цикл, общее состояние."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

import pygame

from config import (
    COLOR_BG,
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    FPS,
    KEY_ESCAPE,
    KEY_FULLSCREEN,
    MIN_HEIGHT,
    MIN_WIDTH,
    QUESTIONS_FILENAME,
    QUESTION_TIME_SEC,
    WINDOW_TITLE,
)
from models import GameData, Player, Question
from parser import ParseError, parse_questions
from timer import CountdownTimer

logger = logging.getLogger("viktorina")


class Game:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.screen = pygame.display.set_mode(
            (DEFAULT_WIDTH, DEFAULT_HEIGHT), pygame.RESIZABLE
        )
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.fullscreen = False

        # --- Общее состояние ---
        self.game_data: Optional[GameData] = None
        self.players: List[Player] = []
        self.current_round_index: int = 0
        self.active_player_index: int = 0  # чей ход выбирать ячейку
        self.current_question: Optional[Question] = None
        self.timer = CountdownTimer(QUESTION_TIME_SEC)
        self.answering_player_index: int = -1
        self.players_who_answered_wrong: set[int] = set()
        self.parse_error: Optional[str] = None

        # --- State machine ---
        self._states: Dict[str, Any] = {}
        self._current_state_name: str = ""
        self._pending_transition: Optional[tuple[str, dict]] = None

        self._register_states()
        self._load_questions()

    def _register_states(self) -> None:
        from states.answer_screen import AnswerScreen
        from states.board_screen import BoardScreen
        from states.final_screen import FinalScreen
        from states.judging_screen import JudgingScreen
        from states.question_screen import QuestionScreen
        from states.round_end_screen import RoundEndScreen
        from states.start_screen import StartScreen

        self._states = {
            "start": StartScreen(self),
            "board": BoardScreen(self),
            "question": QuestionScreen(self),
            "judging": JudgingScreen(self),
            "answer": AnswerScreen(self),
            "round_end": RoundEndScreen(self),
            "final": FinalScreen(self),
        }

    def _load_questions(self) -> None:
        filepath = os.path.join(self.base_dir, QUESTIONS_FILENAME)
        try:
            self.game_data = parse_questions(filepath)
            self.parse_error = None
        except ParseError as e:
            logger.error("Ошибка парсинга: %s", e)
            self.parse_error = str(e)
            self.game_data = None

    @property
    def current_round(self):
        if self.game_data and 0 <= self.current_round_index < len(self.game_data.rounds):
            return self.game_data.rounds[self.current_round_index]
        return None

    def change_state(self, name: str, **kwargs: Any) -> None:
        self._pending_transition = (name, kwargs)

    def _apply_transition(self) -> None:
        if self._pending_transition is None:
            return
        name, kwargs = self._pending_transition
        self._pending_transition = None

        if self._current_state_name and self._current_state_name in self._states:
            self._states[self._current_state_name].exit()

        self._current_state_name = name
        logger.info("Переход → %s %s", name, kwargs if kwargs else "")
        if name in self._states:
            self._states[name].enter(**kwargs)

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(
                (DEFAULT_WIDTH, DEFAULT_HEIGHT), pygame.RESIZABLE
            )
        logger.info("Fullscreen: %s", self.fullscreen)

    def run(self) -> None:
        self.change_state("start")
        self._apply_transition()

        while self.running:
            dt_ms = self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break

                # Глобальные горячие клавиши
                if event.type == pygame.KEYDOWN:
                    if event.key == KEY_FULLSCREEN:
                        self.toggle_fullscreen()
                        continue
                    if event.key == KEY_ESCAPE and self.fullscreen:
                        self.toggle_fullscreen()
                        continue

                # Делегируем текущему состоянию
                if self._current_state_name in self._states:
                    result = self._states[self._current_state_name].handle_event(event)
                    if result:
                        self.change_state(result)

            if not self.running:
                break

            # Обновление
            if self._current_state_name in self._states:
                result = self._states[self._current_state_name].update(dt_ms)
                if result:
                    self.change_state(result)

            # Применяем отложенный переход
            self._apply_transition()

            # Отрисовка
            self.screen.fill(COLOR_BG)
            if self._current_state_name in self._states:
                self._states[self._current_state_name].draw(self.screen)
            pygame.display.flip()
