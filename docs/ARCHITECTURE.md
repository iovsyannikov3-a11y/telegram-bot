# ARCHITECTURE — Telegram-бот «Антикризисный помощник для должников»

> Документ подготовлен на основе Master ТЗ (см. `docs/MASTER_TZ.md`).
> Все самостоятельно принятые решения по неоднозначным местам ТЗ зафиксированы в `docs/DECISIONS.md`.
> На данном этапе production-код не создаётся.

---

## 1. Цели продукта

1. Помочь человеку в долговой ситуации понять, **что делать прямо сейчас**, и последовательно двигаться к стабилизации финансового положения.
2. Превратить хаос из долгов, платежей и дефицита в **конкретный, короткий план действий**.
3. FREE-ценность: «Я понимаю, насколько у меня всё плохо и где находится главная проблема».
4. PRO-ценность (299 ₽/мес): «Бот постоянно анализирует мою ситуацию и говорит, что мне делать дальше».

Продукт **не является** финансовым трекером, умным бюджетом или приложением для накоплений. Ключевая метрика успеха: % пользователей, которые после регистрации создали первый план и выполнили хотя бы одно действие.

## 2. Главная пользовательская проблема

Пользователь (18+, один или несколько долгов: кредиты, кредитные карты, микрозаймы, просрочки) находится в состоянии стресса и информационного хаоса:

- несколько платежей в разные даты, непонятно, какой долг платить первым;
- доход есть, но денег постоянно не хватает; дефицит до зарплаты;
- риск «закрыть старый займ новым» и углубить кризис.

Проблема не в отсутствии данных, а в отсутствии **приоритизации и следующего шага**. Бот отвечает на один вопрос: **«Что мне делать прямо сейчас?»**

## 3. Основной user flow

```
/start → Onboarding (страна → доход → обязательные расходы)
      → Добавление долгов (до 3 в FREE)
      → Financial Snapshot (общая задолженность, ближайшие обязательства,
        свободные деньги, дефицит)
      → Главный экран «Что делать сейчас» (критичный долг + следующий шаг)
      → Базовый Action Plan → выполнение действий
      → (при ценностном моменте) Paywall → PRO
      → PRO: динамический план, «Что делать сегодня», Crisis Mode,
        AI-стратег/чат, What If, Creditor Assistant, ежедневное сопровождение
```

Детальные сценарии — в `docs/USER_FLOWS.md`.

## 4. FREE-функциональность

- до 3 долгов;
- базовая информация о задолженности, общая сумма долгов;
- ближайшие платежи;
- базовый расчёт свободных денег и дефицита;
- определение наиболее срочного долга;
- базовый план (статический Action Plan, без автоматического пересчёта);
- напоминания (PAYMENT_REMINDER, ACTION_REMINDER);
- 3 AI-анализа в месяц;
- базовый профиль пользователя.

FREE обязан быть реально полезным — искусственное урезание запрещено ТЗ.

## 5. PRO-функциональность (299 ₽/мес)

- неограниченное количество долгов;
- полный AI-анализ, персональный AI-стратег, AI-чат;
- динамический план + автоматический пересчёт при изменении данных;
- антикризисный режим (Crisis Mode);
- «Что делать сегодня» (максимум 3 действия в день);
- сценарии «А что если?» (What If);
- помощник по общению с кредиторами (Creditor Assistant);
- ежедневное сопровождение (утреннее/вечернее сообщение);
- история изменений, расширенная аналитика, приоритетизация всех долгов.

Trial: `PRO_TRIAL_DAYS=7` (конфигурация, не hardcode).

## 6. Границы MVP

**Входит в MVP:**
- Telegram-бот (aiogram 3.x) как единственный интерфейс;
- onboarding, доходы/расходы/долги/платежи;
- calculation engine, приоритизация, crisis detection;
- Action Plan + пересчёт;
- FREE/PRO гейты, лимиты, подписка, paywall;
- AI через abstraction layer (стратег, чат, creditor assistant, what-if объяснения);
- уведомления, фоновые задачи;
- минимальная admin functionality и product analytics;
- unit + integration тесты, Docker, миграции, README, `.env.example`.

**Не входит в MVP (или заглушено):**
- Telegram Mini App (архитектурно предусмотрен, но MVP от него не зависит);
- реальный платёжный провайдер как обязательная зависимость (абстракция + mock/Telegram Payments адаптер — см. DECISIONS D-07);
- заполнение базы юридических Sources (система существует, контент — отдельная задача);
- expense tracker по каждой покупке, графики, инвестиции, кредитный маркетплейс (запрещено ТЗ, раздел 48).

## 7. Архитектурный подход

- **Layered architecture** (ТЗ §39): `Telegram handlers / API → Application services → Domain logic → Repositories → Database`.
- **Бизнес-логика не живёт в Telegram handlers** — handlers только парсят ввод, вызывают сервисы и рендерят ответ.
- **Детерминированные расчёты отделены от AI**: Calculation Engine → точный результат → AI объясняет. AI никогда не считает и не пишет в БД напрямую.
- **Event-driven ядро**: любое изменение финансовой ситуации порождает `FinancialEvent`, на который реагирует пересчёт (snapshot → priorities → crisis → plan → notification).
- **Абстракции по швам замены**: AI provider, payment provider, планировщик фоновых задач — за интерфейсами.
- Каждый модуль самостоятелен, без дублирования бизнес-логики и «временных» решений.

## 8. Backend architecture

Стек: Python 3.12+, FastAPI, SQLAlchemy 2.x (async), Alembic, Pydantic v2, PostgreSQL, Redis, aiogram 3.x.

Структура (расширение примера из ТЗ §39):

```
app/
├── bot/                # aiogram: routers, handlers, keyboards, FSM states, middlewares
│   ├── handlers/       # onboarding, debts, plan, crisis, ai, subscription, settings
│   ├── keyboards/
│   ├── middlewares/    # auth (telegram_id → user), rate limiting, subscription context
│   └── states/         # FSM-состояния диалогов
├── api/                # FastAPI: webhooks (telegram, payments), admin endpoints, health
│   └── routers/
├── domain/             # чистые доменные сущности, enums, доменные правила (без I/O)
├── services/           # application services (см. §40 ТЗ)
├── repositories/       # доступ к данным поверх SQLAlchemy
├── models/             # SQLAlchemy ORM модели
├── schemas/            # Pydantic-схемы (DTO, AI response schema)
├── calculations/       # Calculation Engine (чистые функции, Decimal)
├── ai/                 # provider abstraction, context builder, validation, prompts
├── payments/           # payment provider abstraction + адаптеры
├── notifications/      # NotificationService, шаблоны сообщений
├── tasks/              # фоновые задачи (напоминания, daily plan, пересчёты)
├── config/             # settings (pydantic-settings), логирование
└── tests/              # unit + integration
```

Правила зависимостей:
- `bot/` и `api/` зависят только от `services/` и `schemas/`;
- `services/` зависят от `domain/`, `repositories/`, `calculations/`, `ai/`, `payments/`;
- `calculations/` и `domain/` не зависят ни от чего инфраструктурного (ни Telegram, ни AI, ни БД);
- `repositories/` — единственная точка доступа к БД.

## 9. Telegram architecture

- **aiogram 3.x**, Router-based структура: по одному router на функциональную область (onboarding, debts, plan, crisis, ai, subscription, settings).
- **FSM** (aiogram FSM + RedisStorage) для многошаговых диалогов: onboarding, добавление долга/дохода/расходов, what-if, creditor assistant.
- **Middlewares**:
  - `UserMiddleware` — резолвит `telegram_id` → `User`, создаёт при первом контакте;
  - `RateLimitMiddleware` — троттлинг сообщений (Redis);
  - `SubscriptionMiddleware` — подмешивает текущий тариф/статус подписки в контекст handler'а.
- **Режим доставки**: polling для разработки, webhook (`/api/telegram/webhook` c secret token) для production — переключается конфигурацией.
- Handlers **тонкие**: parse → service call → render. Тексты и клавиатуры — в `bot/keyboards` и шаблонах, не в бизнес-логике.
- Mini App: зарезервирован endpoint/auth-механизм (validate initData), но ни один MVP-сценарий от него не зависит.

## 10. Database architecture

PostgreSQL, SQLAlchemy 2.x, Alembic. Денежные суммы — `NUMERIC` (Decimal), даты — `timestamptz`, у пользователя хранится `timezone`.

Таблицы (ТЗ §32) и ключевые связи:

| Таблица | Назначение | Связи |
|---|---|---|
| `users` | профиль, `telegram_id` (unique), country, currency, timezone, onboarding_status | 1:N ко всем пользовательским данным |
| `subscriptions` | plan, status (TRIAL/ACTIVE/PAST_DUE/CANCELLED/EXPIRED/FREE), auto_renew, payment_provider, external_subscription_id | N:1 user |
| `debts` | name, type, current_balance, minimum_payment, payment_due_date, interest_rate, has_overdue, overdue_amount, overdue_days, status, deleted_at (soft delete) | N:1 user; 1:N payments |
| `payments` | amount, due_date, paid_amount, status, paid_at | N:1 debt |
| `incomes` | amount, currency, periodicity, next_date | N:1 user |
| `expenses` | category (housing/food/transport/utilities/communication/other), amount, periodicity | N:1 user |
| `financial_snapshots` | расчётный слепок: available_money, mandatory_expenses, upcoming_required_payments, projected_balance, deficit, computed_at | N:1 user |
| `financial_events` | тип (INCOME_CHANGED, …, PLAN_RECALCULATED), payload JSONB | N:1 user |
| `action_plans` | status, generated_by (RULES/AI_SUGGESTED), snapshot_id | N:1 user; 1:N actions |
| `actions` | title, description, priority, due_at, status (TODO/IN_PROGRESS/DONE/SKIPPED/CANCELLED), source | N:1 plan |
| `ai_conversations` | тип диалога (STRATEGIST/CHAT/CREDITOR) | N:1 user; 1:N ai_messages |
| `ai_messages` | role, content, tokens | N:1 conversation |
| `ai_summaries` | ConversationSummary — краткое summary контекста | N:1 user/conversation |
| `notifications` | type, payload, scheduled_at, sent_at, status | N:1 user |
| `scenarios` | what-if: input_changes JSONB, baseline_snapshot, result_snapshot, saved | N:1 user |
| `sources` | title, url, country, publication_date, updated_at, source_type, verified | справочник |
| `feature_usage` | учёт лимитов: user_id, feature, period (YYYY-MM), count | N:1 user |
| `analytics_events` | product analytics events (ТЗ §46) | N:1 user (см. D-12) |

Принципы:
- реальные данные пользователя никогда не мутируются сценариями what-if (отдельная таблица `scenarios`);
- `financial_snapshots` — append-only история расчётов (аудит и «история изменений» PRO);
- `financial_events` — append-only журнал, источник для пересчётов и AI-контекста (RecentEvents);
- индексы: `users.telegram_id`, `debts(user_id, status)`, `payments(debt_id, due_date)`, `actions(plan_id, status, due_at)`, `notifications(scheduled_at, status)`, `feature_usage(user_id, feature, period)`.

## 11. Calculation Engine (`app/calculations/`)

Отдельный модуль чистых детерминированных функций. Независим от Telegram, AI и БД (принимает DTO, возвращает DTO). Все деньги — `Decimal`.

Основные расчёты:

```
available_money
  - mandatory_expenses (нормализованные к горизонту расчёта)
  - upcoming_required_payments (в пределах горизонта, по умолчанию до следующего дохода)
  = projected_balance

projected_balance < 0 → deficit = |projected_balance|
```

Компоненты:
- `BalanceCalculator` — свободные средства, нормализация периодичности доходов/расходов;
- `DeficitCalculator` — projected_balance и дефицит на горизонте;
- `UpcomingPaymentsCalculator` — ближайшие обязательные платежи (минимальные платежи долгов + payments с due_date в горизонте);
- `SnapshotBuilder` — собирает `FinancialSnapshot` из результатов калькуляторов;
- `ScenarioCalculator` — применяет дельты what-if к копии входных данных и прогоняет те же калькуляторы.

Правила: никакого I/O, 100% покрытие unit-тестами, никаких обращений к AI. AI получает только готовые числа.

## 12. DebtPriorityService

Детерминированный сервис приоритизации долгов. AI не участвует в расчёте score.

Вход: долги пользователя + актуальный FinancialSnapshot.
Выход для каждого долга:
- `priority_score` (0–100);
- `priority_level` (CRITICAL / HIGH / MEDIUM / LOW);
- `reasons[]` — машиночитаемые коды (`payment_due_soon`, `insufficient_funds`, `overdue`, `high_interest`, `large_payment_vs_budget`, …).

Модель: взвешенная сумма нормализованных факторов (веса — в конфигурации, см. DECISIONS D-04):

| Фактор | Смысл |
|---|---|
| days_to_due | близость платежа (ближе → выше) |
| payment_size_ratio | размер платежа относительно доступного бюджета |
| overdue | наличие просрочки (сильный буст) |
| overdue_days | глубина просрочки |
| interest_rate | ставка (второстепенный фактор) |
| affordability | способен ли пользователь выполнить обязательство из доступных средств |
| deficit_contribution | вклад платежа в потенциальный дефицит |

Каждый фактор, превысивший порог, добавляет соответствующий код в `reasons[]`. Пороговые значения уровней (например, CRITICAL ≥ 80) — в конфигурации.

## 13. CrisisService

Определяет кризисное состояние (детерминированно) и управляет режимом.

Активация (ТЗ §15), если выполняется хотя бы одно:
1. недостаточно денег на обязательные платежи горизонта (`projected_balance < 0` с учётом только обязательных платежей);
2. существует просрочка по любому долгу;
3. критический дефицит (`deficit ≥ CRISIS_DEFICIT_THRESHOLD_RATIO × available_money`, порог в конфигурации);
4. пользователь включил режим вручную.

Обязанности:
- `detect(snapshot, debts) → CrisisState (is_crisis, triggers[])`;
- вход/выход из режима создаёт события `CRISIS_ENTERED` / `CRISIS_EXITED` и уведомление `CRISIS_DETECTED`;
- в режиме кризиса ActionPlanService строит стабилизационный план на ближайшие дни (не «все долги сразу»).

Crisis **detection** работает и во FREE (определение наиболее срочной проблемы); полноценный Crisis **Mode** (экран + стабилизационный план + сопровождение) — PRO (см. D-05).

## 14. ActionPlanService

Генерирует и поддерживает Action Plan.

- Генерация — **rule-based** из детерминированных данных (snapshot, priorities, crisis state): проверить критичный платёж, связаться с кредитором, обновить доступные средства, пересчитать ситуацию через N дней. AI может **предлагать** дополнительные действия (`source=AI_SUGGESTED`), backend валидирует перед сохранением.
- Действие: `id, title, description, priority, due_at, status (TODO/IN_PROGRESS/DONE/SKIPPED/CANCELLED), source, created_at`.
- Пересчёт: подписан на FinancialEvents; при изменении данных строит новый план, сохраняя статусы выполненных/актуальных действий (diff-merge, см. D-06), создаёт `PLAN_RECALCULATED` и уведомление `PLAN_CHANGED`.
- FREE: базовый статический план (пересоздание вручную). PRO: динамический план + «Что делать сегодня» (выборка максимум 3 главных действий на день).

## 15. SubscriptionService

- Статусы: `TRIAL, ACTIVE, PAST_DUE, CANCELLED, EXPIRED, FREE`.
- Поля (ТЗ §29): user_id, plan, status, started_at, expires_at, auto_renew, payment_provider, external_subscription_id.
- Платёжный провайдер — за абстракцией `PaymentProvider` (`create_subscription`, `cancel`, `handle_webhook`); MVP-адаптеры: mock (dev/тесты) и Telegram Payments (см. D-07). Замена провайдера не трогает бизнес-логику.
- Trial: `PRO_TRIAL_DAYS=7` из конфигурации; один trial на пользователя.
- Переходы статусов обрабатываются идемпотентно из платёжных webhooks + фоновой задачей (экспирация, `SUBSCRIPTION_EXPIRING`).
- `is_pro(user)` — единственный источник истины о доступе, используется PaywallService.

## 16. PaywallService

Единая точка контроля доступа к функциям.

- Реестр фич: `Feature` enum (`UNLIMITED_DEBTS, DYNAMIC_PLAN, CRISIS_MODE, DAILY_PLAN, AI_STRATEGIST, AI_CHAT, WHAT_IF, CREDITOR_ASSISTANT, AI_ANALYSIS, …`) с метаданными: требуемый тариф, лимит FREE (если есть), ценностное описание для paywall-экрана.
- `check_access(user, feature) → AccessResult(allowed, reason, paywall_message)`.
- Лимиты FREE (3 долга, 3 AI-анализа/мес) учитываются через `feature_usage` (месячный период, TZ пользователя — D-08).
- Правило paywall: PRO не показывается сразу после регистрации; триггеры — ценностные моменты (после Financial Snapshot с дефицитом, при исчерпании лимитов, при обращении к PRO-фиче). Paywall-тексты продают результат, не функции.
- Каждый показ paywall → analytics event `PAYWALL_SHOWN`.

## 17. NotificationService

- Типы (ТЗ §26): `PAYMENT_REMINDER, ACTION_REMINDER, DAILY_PLAN, PLAN_CHANGED, CRISIS_DETECTED, PAYMENT_DUE, PAYMENT_MISSED, SUBSCRIPTION_EXPIRING`.
- Архитектура: сервис пишет уведомление в таблицу `notifications` (scheduled_at), фоновый worker доставляет через Telegram Bot API с учётом timezone пользователя, ретраями и идемпотентностью (уникальность по user+type+entity+date).
- Ежедневный режим (PRO): утреннее сообщение (DAILY_PLAN, максимум 3 действия) и вечерний чек-ин («Как прошёл день?») — генерируются задачами планировщика.
- Канал доставки абстрагирован (в MVP только Telegram).

## 18. AI architecture (`app/ai/`)

Роль AI строго ограничена: **объяснять, формулировать, предлагать** — не считать и не писать в БД.

```
Handler → AIService
            ├── PaywallService (лимиты/доступ)
            ├── AIContextBuilder (структурированный контекст из БД)
            ├── AIProvider (абстракция → конкретная модель)
            ├── AIResponseValidator (JSON schema + бизнес-валидация)
            └── результат → рендер пользователю / предложенные действия → ActionPlanService
```

Сценарии: AI-стратег (анализ ситуации), AI-чат (вопросы), Creditor Assistant (нейтральные тексты кредиторам), объяснение what-if. Все AI requests/failures логируются; вызовы — с timeout и graceful degradation (бот работает без AI: детерминированные план и snapshot не зависят от AI).

### 18.1 AI Provider abstraction

- Интерфейс `AIProvider` (protocol): `generate(context: AIContext, task: AITask) → AIRawResponse`.
- Реализации-адаптеры: `OpenAIProvider`, `AnthropicProvider`, `MockAIProvider` (тесты/dev). Выбор — конфигурацией (`AI_PROVIDER=…`).
- Бизнес-логика не знает о конкретной модели; prompts хранятся в `ai/prompts/` и версионируются.
- Rate limiting и ограничение длины входного сообщения — до вызова провайдера.

### 18.2 AI Context Builder

Собирает компактный структурированный контекст (ТЗ §20, §22) — не «сырую историю»:

- `UserProfile` (country, currency, timezone);
- `Income`, `Expenses` (агрегаты);
- `Debts` + `DebtPriorities` (score, level, reasons — уже рассчитанные);
- `Payments` (ближайшие);
- `FinancialSnapshot` (готовые числа: свободные деньги, дефицит);
- `CurrentPlan` + `CurrentActions`;
- `RecentEvents` (последние N financial_events);
- `ConversationSummary` (периодически обновляемое краткое summary) + последние M сообщений диалога.

Память AI живёт в БД (`ai_summaries`, `ai_messages`), а не в гигантском prompt. Summary пересобирается фоновой задачей / по порогу длины диалога.

### 18.3 AI Response validation

- AI обязан вернуть строгий JSON: `{summary, severity, main_problem, reasoning[], actions[], warnings[], needs_more_data[]}` — Pydantic-схема.
- Валидация: парсинг JSON → schema validation → бизнес-проверки (предлагаемые actions не содержат сумм, противоречащих snapshot; никаких «возьми новый займ» — запрещённые рекомендации фильтруются; юридические утверждения без verified Source помечаются/отклоняются).
- Невалидный ответ → 1 retry с указанием ошибки → fallback-сообщение без AI.
- AI никогда не пишет в БД: предложенные действия применяет backend после валидации.

## 19. Source / Legal Information architecture

- Таблица `sources`: title, url, country, publication_date, updated_at, source_type, verified.
- `SourceService`: подбор verified-источников по стране и теме (права должника, взыскание, коллекторы, реструктуризация, банкротство и т. д.).
- Интеграция с AI: при юридическом вопросе Context Builder добавляет релевантные verified sources; system prompt запрещает утверждения вида «банк обязан…» без подтверждённого источника; при отсутствии подтверждения бот отвечает: «Я не могу подтвердить это без проверки актуальных официальных источников».
- Классификация «юридический вопрос» — детерминированный keyword/intent-фильтр до вызова AI (см. D-10).
- Наполнение и верификация контента — операционный процесс вне MVP-кода (admin добавляет sources).

## 20. Analytics architecture

- События (ТЗ §46): `USER_REGISTERED, ONBOARDING_STARTED/COMPLETED, FIRST_DEBT_CREATED, FIRST_PLAN_CREATED, CRISIS_DETECTED, ACTION_CREATED/COMPLETED, AI_USED, PAYWALL_SHOWN, PRO_STARTED/CANCELLED/EXPIRED, PLAN_RECALCULATED, PAYMENT_COMPLETED`.
- `AnalyticsService.track(user_id, event, properties)` — вызывается из application services (не из handlers); запись в таблицу `analytics_events` (MVP), интерфейс позволяет добавить внешний трекер позже.
- KPI считаются SQL-запросами поверх `analytics_events` и отдаются в admin endpoints: главная метрика (план создан + ≥1 действие выполнено), onboarding completion, activation, D1/D7 retention, PRO conversion, trial→paid, churn, AI usage, actions completed.
- Admin panel (MVP): защищённые FastAPI endpoints с агрегатами (пользователи, FREE/PRO, подписки, регистрации, retention, долги, планы, AI usage, ошибки). Без доступа к содержимому переписки.

## 21. Security architecture

- Никаких данных банковских карт и платёжных реквизитов в БД (оплата на стороне провайдера).
- Telegram webhook: secret token (`X-Telegram-Bot-Api-Secret-Token`); payment webhooks: подпись провайдера.
- `telegram_id` — основной идентификатор пользователя; admin endpoints — по отдельному токену/списку admin telegram_id.
- Rate limiting: middleware на сообщения бота + жёсткий лимит на AI endpoint (Redis).
- Ограничение длины пользовательских сообщений (конфигурация, например `MAX_USER_MESSAGE_LENGTH`).
- Секреты только из окружения (`.env`, `.env.example` без значений); никаких hardcoded secrets.
- Минимизация данных в логах (см. §23), soft delete долгов, PII не покидает БД кроме необходимого AI-контекста.

## 22. Background jobs

Планировщик: **APScheduler** для MVP (см. D-09), задачи изолированы в `app/tasks/` и переносимы на Celery без изменения бизнес-логики.

| Задача | Расписание |
|---|---|
| Доставка запланированных уведомлений | каждые 1–5 мин |
| PAYMENT_REMINDER / PAYMENT_DUE | ежедневно по TZ пользователя |
| Детекция PAYMENT_MISSED (+ event) | ежедневно |
| DAILY_PLAN (утро, PRO) и вечерний чек-ин | по TZ пользователя |
| Экспирация подписок, SUBSCRIPTION_EXPIRING | ежедневно |
| Сброс/переход месячных лимитов AI | по началу периода |
| Обновление ConversationSummary | по порогу/периодически |
| Пересчёт после FinancialEvent | событийно (обработчик очереди событий) |

## 23. Error handling

- Иерархия доменных исключений: `DomainError` → `ValidationError`, `AccessDeniedError` (paywall), `LimitExceededError`, `NotFoundError`, `AIProviderError`, `PaymentProviderError`.
- Bot layer: глобальный error handler aiogram — пользователю дружелюбное сообщение, в лог — структурированная ошибка; FSM-диалоги умеют переспросить при невалидном вводе.
- API layer: exception handlers FastAPI → корректные HTTP-коды; webhooks отвечают 200 с внутренним ретраем, чтобы не терять доставку.
- Внешние вызовы (AI, платежи, Telegram API): timeouts, ограниченные retries с backoff, идемпотентность обработчиков webhook.
- Graceful degradation: недоступный AI не ломает детерминированные функции; недоступный Redis не ломает критический путь записи данных.

## 24. Logging

- Structured logging (JSON) через `structlog`; контекст: request_id/update_id, user_id (внутренний), feature.
- Логируются: ошибки, AI requests/failures (метаданные: модель, latency, токены — не полный финансовый контекст), payment events, subscription events, plan recalculation, crisis detection.
- Не логируются: полные финансовые данные без необходимости, чувствительные данные, платёжные реквизиты, содержимое AI-переписки в plain-логах.
- Уровни и формат — конфигурация; в production — JSON для агрегации.

## 25. Testing strategy

- **Unit** (pytest, без I/O): calculation engine (свободные средства, дефицит, ближайшие платежи), DebtPriorityService, CrisisService, ScenarioCalculator, лимиты FREE, проверка PRO, SubscriptionService (переходы статусов), реакция на изменение финансовых данных, пересчёт плана, AIResponseValidator.
- **Integration** (pytest + тестовая PostgreSQL в Docker, MockAIProvider, mock payment provider): регистрация, добавление долга, создание платежа, переход в PRO, генерация плана, обновление финансовой ситуации end-to-end (event → snapshot → priorities → plan → notification).
- Фабрики тестовых данных + seed/demo data, переиспользуемые в dev-окружении.
- Тесты запускаются одной командой; CI-ready (линт: ruff, типы: mypy).

## 26. Docker / deployment architecture

`docker-compose` (запуск одной командой):

| Сервис | Роль |
|---|---|
| `app` | FastAPI (webhooks, admin) |
| `bot` | aiogram (polling в dev; в prod webhook — обслуживается `app`) |
| `worker` | APScheduler/фоновые задачи |
| `postgres` | база данных |
| `redis` | кэш, FSM storage, rate limiting |

- Единый образ приложения, разные entrypoints (app/bot/worker).
- Миграции Alembic — автоматически на старте (или отдельная init-команда).
- Конфигурация только через env (`.env.example` в репозитории).
- Healthcheck endpoints; логи в stdout (12-factor).

## 27. Масштабирование проекта

- **Горизонтальное**: stateless app/bot (webhook-режим) масштабируются репликами; состояние — в PostgreSQL/Redis. Переход APScheduler → Celery + Redis broker при росте фоновой нагрузки (задачи уже изолированы).
- **По функциональности**: слоистая архитектура позволяет добавить Mini App (готовый API-слой), новые payment/AI провайдеры — адаптерами, новые страны — через `country/currency` в профиле + локализованные Sources.
- **По данным**: append-only события/снапшоты партиционируются по дате; аналитика выносится во внешний трекер без смены интерфейса AnalyticsService.
- **Модульный рост**: сервисы с чёткими границами (§40 ТЗ) при необходимости выделяются в отдельные процессы; событийное ядро (FinancialEvent) — естественная точка для очереди сообщений.
