"""Игровое поле: сетка тем × стоимостей, скорборд."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import pygame

from config import (
    BOARD_PADDING,
    CELL_PADDING,
    COLOR_BG_LIGHT,
    COLOR_CELL,
    COLOR_CELL_EMPTY,
    COLOR_CELL_HOVER,
    COLOR_CELL_PLAYED,
    COLOR_GOLD,
    COLOR_GOLD_DIM,
    COLOR_HEADER,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM,
    FONT_SIZE_NORMAL,
    FONT_SIZE_SMALL,
    FONT_SIZE_TINY,
    PLAYER_COLORS,
    SCOREBOARD_HEIGHT,
)
from models import Category, Question, Round
from states.base_state import BaseState
from ui.fonts import FontManager
from ui.layout import LayoutCalculator
from ui.renderer import draw_text_centered

logger = logging.getLogger("viktorina")


class BoardScreen(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.layout = LayoutCalculator(game.screen)
        self._cell_rects: list[list[pygame.Rect]] = []
        self._header_rects: list[pygame.Rect] = []
        self._cost_rows: list[int] = []
        self._hover_cell: Optional[Tuple[int, int]] = None  # (row, col)

    def enter(self, **kwargs: Any) -> None:
        self._recalc()
        logger.info(
            "Поле: раунд %d, активный игрок: %s",
            self.game.current_round_index + 1,
            self.game.players[self.game.active_player_index].name
            if self.game.players
            else "?",
        )

    def _recalc(self) -> None:
        self.layout.recalc(self.game.screen)
        rnd = self.game.current_round
        if not rnd:
            return

        n_cols = len(rnd.categories)
        self._cost_rows = rnd.cost_rows
        n_rows = len(self._cost_rows)

        area = self.layout.board_area()
        header_h = max(60, area.height // (n_rows + 2))
        cells = self.layout.grid_cells(area, n_cols, n_rows, header_h=header_h)

        if cells:
            self._header_rects = cells[0]
            self._cell_rects = cells[1:]
        else:
            self._header_rects = []
            self._cell_rects = []

    def _get_question(self, row: int, col: int) -> Optional[Question]:
        """Найти вопрос по (строка стоимости, столбец категории)."""
        rnd = self.game.current_round
        if not rnd or col >= len(rnd.categories):
            return None
        cat = rnd.categories[col]
        cost = self._cost_rows[row] if row < len(self._cost_rows) else None
        if cost is None:
            return None
        for q in cat.questions:
            if q.cost == cost:
                return q
        return None

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.VIDEORESIZE:
            self._recalc()
            return None

        if event.type == pygame.MOUSEMOTION:
            self._hover_cell = self._cell_at(event.pos)
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self._cell_at(event.pos)
            if cell:
                row, col = cell
                q = self._get_question(row, col)
                if q and not q.played:
                    self.game.current_question = q
                    self.game.answering_player_index = -1
                    self.game.players_who_answered_wrong.clear()
                    for p in self.game.players:
                        p.can_answer = True
                    logger.info(
                        "Выбран вопрос: %s — %d",
                        self.game.current_round.categories[col].name,
                        q.cost,
                    )
                    return "question"

        return None

    def _cell_at(self, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        for r, row_rects in enumerate(self._cell_rects):
            for c, rect in enumerate(row_rects):
                if rect.collidepoint(pos):
                    return (r, c)
        return None

    def update(self, dt_ms: float) -> Optional[str]:
        return None

    def draw(self, surface: pygame.Surface) -> None:
        rnd = self.game.current_round
        if not rnd:
            return

        # Номер раунда
        font_rnd = FontManager.get(FONT_SIZE_SMALL)
        rnd_label = font_rnd.render(
            f"Раунд {rnd.number} из {len(self.game.game_data.rounds)}",
            True,
            COLOR_TEXT_DIM,
        )
        surface.blit(rnd_label, (BOARD_PADDING, 2))

        # Заголовки (темы)
        for col, rect in enumerate(self._header_rects):
            if col < len(rnd.categories):
                pygame.draw.rect(surface, COLOR_HEADER, rect, border_radius=4)
                name = rnd.categories[col].name
                # Автоматическое уменьшение шрифта
                fsize = FONT_SIZE_SMALL
                font = FontManager.get(fsize, bold=True)
                while font.size(name)[0] > rect.width - 12 and fsize > 14:
                    fsize -= 2
                    font = FontManager.get(fsize, bold=True)
                draw_text_centered(surface, name, rect, COLOR_TEXT, fsize, bold=True)

        # Ячейки
        for r, row_rects in enumerate(self._cell_rects):
            cost = self._cost_rows[r] if r < len(self._cost_rows) else 0
            for c, rect in enumerate(row_rects):
                q = self._get_question(r, c)
                if q is None:
                    # Нет вопроса для этой стоимости в категории
                    pygame.draw.rect(surface, COLOR_CELL_EMPTY, rect, border_radius=4)
                    continue

                if q.played:
                    pygame.draw.rect(surface, COLOR_CELL_PLAYED, rect, border_radius=4)
                    continue

                hovered = self._hover_cell == (r, c)
                color = COLOR_CELL_HOVER if hovered else COLOR_CELL
                pygame.draw.rect(surface, color, rect, border_radius=4)
                draw_text_centered(
                    surface,
                    str(cost),
                    rect,
                    COLOR_GOLD,
                    FONT_SIZE_LARGE,
                    bold=True,
                )

        # Скорборд
        self._draw_scoreboard(surface)

    def _draw_scoreboard(self, surface: pygame.Surface) -> None:
        area = self.layout.scoreboard_area()
        n = len(self.game.players)
        if n == 0:
            return

        pw = area.width // n
        for i, player in enumerate(self.game.players):
            pr = pygame.Rect(area.x + i * pw, area.y, pw - 4, area.height)
            color = PLAYER_COLORS[player.color_index % len(PLAYER_COLORS)]

            # Подсветка активного игрока
            is_active = i == self.game.active_player_index
            bg = (*color, 60) if is_active else (20, 20, 40)
            pygame.draw.rect(surface, bg[:3], pr, border_radius=6)
            if is_active:
                pygame.draw.rect(surface, color, pr, 2, border_radius=6)

            # Имя и счёт
            font_name = FontManager.get(FONT_SIZE_SMALL, bold=True)
            font_score = FontManager.get(FONT_SIZE_NORMAL, bold=True)
            name_surf = font_name.render(player.name, True, color)
            score_surf = font_score.render(str(player.score), True, COLOR_TEXT)
            surface.blit(
                name_surf,
                (pr.x + (pr.width - name_surf.get_width()) // 2, pr.y + 4),
            )
            surface.blit(
                score_surf,
                (pr.x + (pr.width - score_surf.get_width()) // 2, pr.y + 28),
            )
