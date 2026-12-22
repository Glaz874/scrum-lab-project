# Диаграмма последовательностей: подача заявки (S07, S08)

**Дата:** 31.10.2026 (ЛР-5)

```mermaid
sequenceDiagram
    actor U as Студент
    participant W as Веб-слой (Flask)
    participant S as BookingService
    participant R as Repository (SQLite)
    U->>W: POST /equipment/5/book (даты, цель)
    W->>S: create(user, 5, start, end, purpose)
    S->>S: проверить даты и цель
    S->>R: заявки на прибор (ожидает/одобрена)
    R-->>S: список занятых периодов
    alt пересечение найдено
        S-->>W: BookingError("Прибор занят ...")
        W-->>U: форма с сообщением об ошибке
    else период свободен
        S->>R: INSERT заявка (status=pending)
        R-->>S: id заявки
        S-->>W: заявка
        W-->>U: переход на «Мои заявки»
    end
```
