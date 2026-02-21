"""Абстрактный базовый класс для всех экранов."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Optional

import pygame

if TYPE_CHECKING:
    from game import Game


class BaseState(ABC):
    def __init__(self, game: Game):
        self.game = game

    def enter(self, **kwargs: Any) -> None:
        """Вызывается при входе в состояние."""

    def exit(self) -> None:
        """Вызывается при выходе из состояния."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Обработать событие. Вернуть имя нового состояния или None."""
        ...

    def update(self, dt_ms: float) -> Optional[str]:
        """Обновить логику. Вернуть имя нового состояния или None."""
        return None

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовать экран."""
        ...
