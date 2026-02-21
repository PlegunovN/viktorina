"""FontManager: поиск шрифта с кириллицей, кэш по (size, bold, italic)."""

from __future__ import annotations

import logging
from typing import Dict, Optional, Tuple

import pygame

logger = logging.getLogger("viktorina")

# Шрифты, которые обычно поддерживают кириллицу
_PREFERRED_FONTS = [
    "PT Sans",
    "PTSans",
    "Arial",
    "DejaVu Sans",
    "DejaVuSans",
    "FreeSans",
    "Liberation Sans",
    "Noto Sans",
    "Ubuntu",
    "Segoe UI",
]

_TEST_STRING = "АБВГабвг"


class FontManager:
    _instance: Optional[FontManager] = None
    _font_name: Optional[str] = None
    _cache: Dict[Tuple[int, bool, bool], pygame.font.Font] = {}

    @classmethod
    def get(cls, size: int, bold: bool = False, italic: bool = False) -> pygame.font.Font:
        key = (size, bold, italic)
        if key in cls._cache:
            return cls._cache[key]

        if cls._font_name is None:
            cls._find_cyrillic_font()

        font = pygame.font.SysFont(cls._font_name, size, bold=bold, italic=italic)
        cls._cache[key] = font
        return font

    @classmethod
    def _find_cyrillic_font(cls) -> None:
        """Найти первый системный шрифт, способный рендерить кириллицу."""
        pygame.font.init()

        for name in _PREFERRED_FONTS:
            try:
                font = pygame.font.SysFont(name, 24)
                surf = font.render(_TEST_STRING, True, (255, 255, 255))
                # Если шрифт вернул непустую поверхность, считаем его рабочим
                if surf.get_width() > 10:
                    cls._font_name = name
                    logger.info("Выбран шрифт: %s", name)
                    return
            except Exception:
                continue

        # Fallback — дефолтный шрифт pygame
        cls._font_name = ""
        logger.warning("Не найден шрифт с кириллицей, используется дефолтный")

    @classmethod
    def reset_cache(cls) -> None:
        cls._cache.clear()
