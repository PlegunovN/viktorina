"""Модели данных игры."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Question:
    cost: int
    text: str
    answer: str
    played: bool = False


@dataclass
class Category:
    name: str
    questions: List[Question] = field(default_factory=list)


@dataclass
class Round:
    number: int  # 1-based
    categories: List[Category] = field(default_factory=list)

    @property
    def all_played(self) -> bool:
        return all(q.played for cat in self.categories for q in cat.questions)

    @property
    def cost_rows(self) -> List[int]:
        """Все уникальные стоимости в раунде, отсортированные."""
        costs: set[int] = set()
        for cat in self.categories:
            for q in cat.questions:
                costs.add(q.cost)
        return sorted(costs)


@dataclass
class Player:
    name: str
    score: int = 0
    color_index: int = 0
    can_answer: bool = True


@dataclass
class GameData:
    rounds: List[Round] = field(default_factory=list)
    declared_round_count: Optional[int] = None
