# Модель предметной области

**Дата:** 31.10.2026 (ЛР-5)

```mermaid
classDiagram
    class User {
        +int id
        +str full_name
        +str role
    }
    class Lab {
        +int id
        +str name
        +str room
    }
    class Equipment {
        +int id
        +str name
        +str inventory_number
        +str status
        +str description
    }
    class Booking {
        +int id
        +date start_date
        +date end_date
        +str purpose
        +str status
        +str reject_reason
    }
    Lab "1" --> "0..*" Equipment : содержит
    User "1" --> "0..*" Booking : подаёт
    Equipment "1" --> "0..*" Booking : бронируется
```

## Структура приложения (классы кода)

```mermaid
classDiagram
    class BookingService {
        +create(user, equipment_id, start, end, purpose)
        +approve(booking_id)
        +reject(booking_id, reason)
        +cancel(booking_id, user)
    }
    class Repository {
        +bookings_for_equipment(equipment_id)
        +insert_booking(...)
        +update_booking_status(id, status)
    }
    class BookingPolicy {
        <<interface>>
        +max_days int
        +min_lead_days int
    }
    class StudentPolicy
    class TeacherPolicy
    class LabAssistantPolicy
    BookingService --> Repository
    BookingService --> BookingPolicy
    BookingPolicy <|-- StudentPolicy
    BookingPolicy <|-- TeacherPolicy
    BookingPolicy <|-- LabAssistantPolicy
```

## ER-схема БД

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : "подаёт"
    LABS ||--o{ EQUIPMENT : "содержит"
    EQUIPMENT ||--o{ BOOKINGS : "бронируется"
```

## Диаграмма состояний заявки

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> approved : одобрить
    pending --> rejected : отклонить
    pending --> cancelled : отменить
    approved --> cancelled : отменить
```
