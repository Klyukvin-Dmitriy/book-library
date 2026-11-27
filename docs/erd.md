# ER-диаграмма: Book Library

## Сущности и связи

```mermaid
erDiagram
    users ||--o{ rentals : rents
    books ||--o{ rentals : rented_as
    users {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string role
        bool is_active
        datetime created_at
    }
    books {
        int id PK
        string title
        string author
        int year
        string genre
        string status
        datetime created_at
    }
    rentals {
        int id PK
        int user_id FK
        int book_id FK
        datetime rented_at
        datetime due_date
        datetime returned_at
        string status
    }
```

## Описание связей

| Связь | Тип | Описание |
|-------|-----|----------|
| users → rentals | 1:N | Пользователь может иметь много аренд |
| books → rentals | 1:N | Книга может быть арендована много раз (история) |
| Активная аренда | бизнес-правило | У книги максимум одна аренда со статусом `active` |

## Статусы

- **books.status**: `available`, `rented`
- **rentals.status**: `active`, `returned`, `overdue`
- **users.role**: `user`, `admin`

## Рекомендация для презентации

Дублируйте эту схему в [draw.io](https://app.diagrams.net/) или SmartDraw и вставьте скриншот в мини-презентацию.
