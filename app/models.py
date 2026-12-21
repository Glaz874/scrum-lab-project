"""Предметные сущности АгроЛаб."""
from dataclasses import dataclass

STUDENT = "student"
TEACHER = "teacher"
LAB_ASSISTANT = "lab_assistant"
ROLES = (STUDENT, TEACHER, LAB_ASSISTANT)
ROLE_TITLES = {STUDENT: "студент", TEACHER: "преподаватель", LAB_ASSISTANT: "лаборант"}

AVAILABLE = "available"
REPAIR = "repair"
EQUIPMENT_STATUS_TITLES = {AVAILABLE: "доступно", REPAIR: "на ремонте"}

PENDING = "pending"
APPROVED = "approved"
REJECTED = "rejected"
CANCELLED = "cancelled"
BOOKING_STATUS_TITLES = {
    PENDING: "ожидает согласования",
    APPROVED: "одобрена",
    REJECTED: "отклонена",
    CANCELLED: "отменена",
}
ACTIVE_STATUSES = (PENDING, APPROVED)


@dataclass(frozen=True)
class User:
    id: int
    full_name: str
    role: str

    @property
    def is_lab_assistant(self) -> bool:
        return self.role == LAB_ASSISTANT
