"""Паузабельный таймер обратного отсчёта на dt_ms (без потоков)."""

from __future__ import annotations


class CountdownTimer:
    def __init__(self, duration_sec: float = 30.0):
        self._duration_ms: float = duration_sec * 1000.0
        self._elapsed_ms: float = 0.0
        self._running: bool = False

    # --- Управление ---

    def start(self, duration_sec: float | None = None) -> None:
        if duration_sec is not None:
            self._duration_ms = duration_sec * 1000.0
        self._elapsed_ms = 0.0
        self._running = True

    def pause(self) -> None:
        self._running = False

    def resume(self) -> None:
        if not self.expired:
            self._running = True

    def reset(self, duration_sec: float | None = None) -> None:
        if duration_sec is not None:
            self._duration_ms = duration_sec * 1000.0
        self._elapsed_ms = 0.0
        self._running = False

    def update(self, dt_ms: float) -> None:
        if self._running and not self.expired:
            self._elapsed_ms += dt_ms
            if self._elapsed_ms > self._duration_ms:
                self._elapsed_ms = self._duration_ms

    # --- Свойства ---

    @property
    def expired(self) -> bool:
        return self._elapsed_ms >= self._duration_ms

    @property
    def running(self) -> bool:
        return self._running and not self.expired

    @property
    def seconds_left(self) -> float:
        left = (self._duration_ms - self._elapsed_ms) / 1000.0
        return max(0.0, left)

    @property
    def fraction_left(self) -> float:
        if self._duration_ms <= 0:
            return 0.0
        return max(0.0, 1.0 - self._elapsed_ms / self._duration_ms)
