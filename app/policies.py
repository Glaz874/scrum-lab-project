"""Правила бронирования по ролям — паттерн «Стратегия» (ADR-004)."""
from abc import ABC, abstractmethod

from .models import LAB_ASSISTANT, STUDENT, TEACHER


class BookingPolicy(ABC):
    """Ограничения заявки для одной роли."""

    @property
    @abstractmethod
    def max_days(self) -> int:
        """Наибольшая длительность заявки в днях (включительно)."""

    @property
    def min_lead_days(self) -> int:
        """На сколько дней вперёд от сегодняшнего должно начинаться бронирование."""
        return 0

    @property
    @abstractmethod
    def title(self) -> str:
        """Название роли для сообщений об ошибках."""


class StudentPolicy(BookingPolicy):
    max_days = 3
    min_lead_days = 1
    title = "Студент"


class TeacherPolicy(BookingPolicy):
    max_days = 14
    title = "Преподаватель"


class LabAssistantPolicy(BookingPolicy):
    max_days = 30
    title = "Лаборант"


_POLICIES = {
    STUDENT: StudentPolicy(),
    TEACHER: TeacherPolicy(),
    LAB_ASSISTANT: LabAssistantPolicy(),
}


def policy_for(role: str) -> BookingPolicy:
    return _POLICIES[role]
