"""LayoutCalculator: адаптивная разметка под размер окна."""

from __future__ import annotations

import pygame

from config import BOARD_PADDING, CELL_PADDING, SCOREBOARD_HEIGHT


class LayoutCalculator:
    """Вычисляет размеры и позиции элементов для текущего размера окна."""

    def __init__(self, surface: pygame.Surface):
        self.recalc(surface)

    def recalc(self, surface: pygame.Surface) -> None:
        self.sw = surface.get_width()
        self.sh = surface.get_height()

    def board_area(self) -> pygame.Rect:
        """Область для игрового поля (без скорборда)."""
        return pygame.Rect(
            BOARD_PADDING,
            BOARD_PADDING,
            self.sw - BOARD_PADDING * 2,
            self.sh - BOARD_PADDING * 2 - SCOREBOARD_HEIGHT,
        )

    def scoreboard_area(self) -> pygame.Rect:
        """Область для отображения счёта игроков внизу."""
        return pygame.Rect(
            BOARD_PADDING,
            self.sh - SCOREBOARD_HEIGHT,
            self.sw - BOARD_PADDING * 2,
            SCOREBOARD_HEIGHT,
        )

    def grid_cells(
        self, area: pygame.Rect, n_cols: int, n_rows: int, header_h: int = 0
    ) -> list[list[pygame.Rect]]:
        """Вернуть 2D-список Rect для сетки (строки × столбцы).

        Первая строка (header) имеет высоту header_h.
        """
        if n_cols <= 0 or n_rows <= 0:
            return []

        total_rows = n_rows + (1 if header_h > 0 else 0)
        body_h = area.height - header_h if header_h > 0 else area.height
        cell_w = (area.width - CELL_PADDING * (n_cols - 1)) / n_cols
        cell_h = (body_h - CELL_PADDING * (n_rows - 1)) / n_rows if n_rows > 0 else 0

        result: list[list[pygame.Rect]] = []

        # Строка заголовков (если есть)
        if header_h > 0:
            header_row: list[pygame.Rect] = []
            for col in range(n_cols):
                x = area.x + col * (cell_w + CELL_PADDING)
                header_row.append(pygame.Rect(x, area.y, int(cell_w), header_h))
            result.append(header_row)

        # Строки данных
        start_y = area.y + (header_h + CELL_PADDING if header_h > 0 else 0)
        for row in range(n_rows):
            row_rects: list[pygame.Rect] = []
            for col in range(n_cols):
                x = area.x + col * (cell_w + CELL_PADDING)
                y = start_y + row * (cell_h + CELL_PADDING)
                row_rects.append(pygame.Rect(x, int(y), int(cell_w), int(cell_h)))
            result.append(row_rects)

        return result

    def center_rect(self, width: int, height: int) -> pygame.Rect:
        """Прямоугольник по центру экрана."""
        return pygame.Rect(
            (self.sw - width) // 2,
            (self.sh - height) // 2,
            width,
            height,
        )
