"""Все константы игры: цвета, размеры, тайминги, клавиши."""

import pygame

# --- Окно ---
WINDOW_TITLE = "Своя Игра"
DEFAULT_WIDTH = 1280
DEFAULT_HEIGHT = 720
FPS = 60
MIN_WIDTH = 800
MIN_HEIGHT = 600

# --- Цвета ---
COLOR_BG = (10, 15, 60)
COLOR_BG_LIGHT = (20, 30, 90)
COLOR_WHITE = (255, 255, 255)
COLOR_GOLD = (255, 215, 0)
COLOR_GOLD_DIM = (180, 150, 0)
COLOR_TEXT = COLOR_WHITE
COLOR_TEXT_DIM = (160, 160, 180)
COLOR_CELL = (30, 50, 140)
COLOR_CELL_HOVER = (50, 70, 170)
COLOR_CELL_PLAYED = (15, 20, 50)
COLOR_CELL_EMPTY = (15, 20, 50)
COLOR_HEADER = (20, 35, 110)
COLOR_GREEN = (30, 160, 50)
COLOR_GREEN_HOVER = (40, 190, 60)
COLOR_RED = (200, 40, 40)
COLOR_RED_HOVER = (230, 50, 50)
COLOR_BUTTON = (50, 70, 160)
COLOR_BUTTON_HOVER = (70, 90, 190)
COLOR_BUTTON_DISABLED = (40, 40, 60)
COLOR_INPUT_BG = (20, 25, 70)
COLOR_INPUT_BORDER = (80, 100, 200)
COLOR_INPUT_ACTIVE = (100, 130, 255)
COLOR_TIMER_BAR = COLOR_GOLD
COLOR_TIMER_BAR_LOW = COLOR_RED
COLOR_OVERLAY = (0, 0, 0, 180)

# Цвета игроков
PLAYER_COLORS = [
    (220, 50, 50),    # красный
    (50, 180, 50),    # зелёный
    (50, 100, 220),   # синий
    (230, 150, 30),   # оранжевый
]

# --- Размеры шрифтов ---
FONT_SIZE_HUGE = 72
FONT_SIZE_LARGE = 48
FONT_SIZE_MEDIUM = 36
FONT_SIZE_NORMAL = 28
FONT_SIZE_SMALL = 22
FONT_SIZE_TINY = 18

# --- Тайминги ---
QUESTION_TIME_SEC = 30
TIMER_BAR_LOW_THRESHOLD = 0.25  # доля, при которой бар становится красным

# --- Размеры элементов ---
BOARD_PADDING = 20
CELL_PADDING = 4
BUTTON_HEIGHT = 50
BUTTON_PADDING = 10
INPUT_HEIGHT = 44
SCOREBOARD_HEIGHT = 60

# --- Игроки ---
MIN_PLAYERS = 2
MAX_PLAYERS = 4

# --- Клавиши ---
KEY_FULLSCREEN = pygame.K_F11
KEY_PAUSE = [pygame.K_p, pygame.K_SPACE]
KEY_ESCAPE = pygame.K_ESCAPE
KEY_ENTER = pygame.K_RETURN

# Клавиши для игроков (1–4)
PLAYER_KEYS = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]

# --- Файл вопросов ---
QUESTIONS_FILENAME = "questions.txt"
