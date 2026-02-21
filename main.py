"""Точка входа «Своя Игра»."""

import os
import sys

# BASE_DIR — каталог, в котором лежит main.py (или бинарник PyInstaller).
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

from logger_setup import setup_logger

logger = setup_logger(BASE_DIR)


def main() -> None:
    logger.info("Запуск игры, BASE_DIR=%s", BASE_DIR)

    # Импорт pygame только после настройки логгера
    import pygame
    from game import Game

    pygame.init()
    try:
        game = Game(BASE_DIR)
        game.run()
    except Exception:
        logger.exception("Критическая ошибка")
        raise
    finally:
        pygame.quit()
        logger.info("Игра завершена")


if __name__ == "__main__":
    main()
