# Антикризисный помощник для должников (Telegram-бот)

Production-ready MVP Telegram-бота, помогающего людям с долговой нагрузкой понять, **что делать прямо сейчас**, и последовательно стабилизировать финансовое положение.

## Документация

- [Master ТЗ](docs/MASTER_TZ.md) — главный источник требований (не изменять).
- [Архитектура](docs/ARCHITECTURE.md) — цели, границы MVP, слои, сервисы, БД, AI, безопасность, деплой.
- [User Flows](docs/USER_FLOWS.md) — основные пользовательские сценарии.
- [Decisions](docs/DECISIONS.md) — архитектурные решения по неоднозначным местам ТЗ.

## Статус

**Phase 1 — project setup.** Создан запускаемый фундамент: конфигурация, логирование, FastAPI, aiogram, PostgreSQL, Redis, Alembic, DI, health check, `/start`, error handling, Docker, pytest.

Бизнес-логика (долги, платежи, расчёты, AI, подписки, Action Plan) ещё не реализована — она появится в Phase 2+ согласно ТЗ §50.

## Стек

Python 3.12+, FastAPI, aiogram 3.x, SQLAlchemy 2.x (async) + asyncpg, Alembic, Pydantic v2, PostgreSQL, Redis, APScheduler, Docker, pytest.

## Структура

```
app/
├── api/            # FastAPI: роутеры, зависимости, обработка ошибок
├── bot/            # aiogram: фабрика, handlers, keyboards, middlewares, тексты
├── core/           # DI-контейнер, иерархия исключений
├── infrastructure/ # подключения к PostgreSQL и Redis
├── config/         # настройки и логирование
├── models/         # SQLAlchemy модели (Base + миксины)
├── schemas/        # Pydantic-схемы
├── domain/         # доменные сущности и правила (Phase 2+)
├── services/       # application services (Phase 2+)
├── repositories/   # доступ к данным (Phase 2+)
├── calculations/   # calculation engine (Phase 4)
├── ai/             # AI provider abstraction (Phase 8)
├── payments/       # payment provider abstraction (Phase 7)
├── notifications/  # уведомления (Phase 10)
└── tasks/          # фоновые задачи (APScheduler)
migrations/         # Alembic
tests/              # pytest
docs/               # документация
```

## Запуск через Docker

```bash
cp .env.example .env      # заполнить TELEGRAM_BOT_TOKEN
docker compose up --build
```

Поднимаются `postgres`, `redis`, миграции, `app` (FastAPI :8000), `bot` (polling), `worker` (APScheduler).

Проверка: `curl http://localhost:8000/api/health/ready`

## Локальная разработка

```bash
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e ".[dev]"

docker compose up -d postgres redis
export POSTGRES_HOST=localhost REDIS_HOST=localhost
alembic upgrade head

uvicorn app.main:app --reload    # API
python -m app.bot_main           # Telegram bot (polling)
python -m app.worker             # background jobs
```

## Проверки

```bash
ruff check . && ruff format --check .
mypy app
pytest
```

## Конфигурация

Все параметры — из окружения, см. `.env.example`. Секреты в репозиторий не коммитятся. Продуктовые значения (`PRO_TRIAL_DAYS`, `FREE_MAX_DEBTS`, `FREE_AI_ANALYSES_PER_MONTH`, `DEFAULT_CALC_HORIZON_DAYS`) вынесены в конфигурацию согласно ТЗ.

## Health check

| Endpoint | Назначение |
|---|---|
| `GET /api/health/live` | процесс жив |
| `GET /api/health/ready` | доступность PostgreSQL и Redis (503 при недоступности) |
