# Book Library API

Итоговый проект по предмету **«Спецглавы баз данных»**: сервис офлайн-библиотеки книг.

## Стек

- Python 3.11+, FastAPI, Pydantic v2
- PostgreSQL 16, SQLAlchemy 2.0, Alembic
- JWT-аутентификация, роли `user` / `admin`
- pytest + pytest-cov
- pandas, matplotlib, seaborn — аналитика и графики

## Быстрый старт

```bash
# 1. Поднять PostgreSQL
docker compose up -d

# 2. Виртуальное окружение и зависимости
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate
pip install -r requirements.txt

# 3. Конфиг
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS

# 4. Миграции
alembic upgrade head

# 5. Запуск API
uvicorn app.main:app --reload
```

Документация OpenAPI: http://localhost:8000/docs

Админ по умолчанию (создаётся при старте): `admin@example.com` / `admin123`

## Основные эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация (роль user) |
| POST | `/auth/login` | Логин (OAuth2 form → JWT) |
| GET/POST/PATCH/DELETE | `/users` | CRUD пользователей (list/delete — admin) |
| GET/POST/PATCH/DELETE | `/books` | CRUD книг; фильтры `author`, `year`, `genre`, `status`; поиск `q` |
| POST | `/rentals` | Аренда книги |
| POST | `/rentals/{id}/return` | Возврат |
| GET | `/analytics/popular-books` | Популярность |
| GET | `/analytics/by-genre` | Группировка по жанрам |
| GET | `/analytics/by-status` | Статусы книг (admin) |

## Тесты

```bash
pytest
```

Покрывают auth, CRUD, аренду, права доступа и устойчивость поиска к SQL-инъекции.

## Аналитика / визуализация

После появления данных в БД:

```bash
python analytics/visualize.py
```

PNG сохраняются в `analytics/output/`.

## Модель данных

См. [docs/erd.md](docs/erd.md).

## Критерии оценки (чеклист)

| Критерий | Баллы | Статус |
|----------|-------|--------|
| Функциональность и CRUD API | 15 | CRUD users/books, фильтры, поиск, аренда |
| Модель данных, ERD, миграции | 10 | SQLAlchemy + Alembic + docs/erd.md |
| Автотесты | 15 | pytest + покрытие БД и бизнес-логики |
| Аутентификация и защита от SQL-инъекций | 10 | JWT, роли; ORM-параметры |
| Анализ и визуализация | 5 | API analytics + seaborn-графики |
| Качество кода, README, презентация | 5 | структура + инструкция запуска |

**Итого: 60**

## Мини-презентация (заготовка)

1. Цель проекта и стек
2. ERD и обоснование связей
3. Демо CRUD / аренды / аналитики через Swagger
4. Безопасность: JWT + роли + ORM
5. Тесты и покрытие

## Структура

```
app/           — API, модели, сервисы
alembic/       — миграции
tests/         — автотесты
analytics/     — визуализация
docs/          — ERD
```
