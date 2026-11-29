---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [architecture, ops]
---

# ISD — Infrastructure Specification Document

**Система:** Currency Converter API · **Версія:** 1.1 · **Дата:** 2026-11-15 · **Власник:** автор репозиторію
**Пов'язані документи:** [SDD](sdd.md) · [ADR-0001](adr/0001-nbu-sync-via-cron-into-postgres.md) · [ADR-0002](adr/0002-retry-with-static-fallback.md)

Позначки статусу: **[є]** — реалізовано в репозиторії; **[ціль]** — цільова вимога, ще не реалізована.

## 1. Топологія розгортання

Контейнерна, локальна: усі сервіси піднімає один `docker compose` (`my_fastapi_app/docker-compose.yml`). Хмарного або production-розгортання немає; розділ 3 описує його як цільовий стан.

```mermaid
flowchart LR
    client([Клієнт]) -->|":8000"| api["currency_api<br/>python:3.10-slim + uvicorn"]
    api -->|"currency_db:5432"| db[("currency_db<br/>postgres:15-alpine<br/>volume currency_postgres_data")]
    cron["currency_cron<br/>python:3.10-slim + cron"] -->|"currency_db:5432"| db
    cron -->|HTTPS| nbu["API НБУ"]
    api -->|HTTP| up["Upstream provider"]
    host(["Хост: 5424"]) -.->|"5424→5432"| db
```

Порядок підняття: `currency_db` (healthcheck `pg_isready`, інтервал 5 с, 5 спроб) → `currency_api` (`depends_on: service_healthy`) → `currency_cron` (чекає `currency_db` у стані healthy та `currency_api` у стані started). Контейнер `currency_api` не має власного healthcheck, тому `service_started` означає лише «процес запущено».

### Залежності запуску

Таблиця звіряється з `docker-compose.yml` скриптом `tools/doc_drift_check.py`; при зміні `depends_on` її треба оновити.

| Сервіс | depends_on |
|---|---|
| currency_db | — |
| currency_api | currency_db (service_healthy) |
| currency_cron | currency_db (service_healthy), currency_api (service_started) |

## currency_api

Опис у SDD: [currency_api](sdd.md#31-currency_api--контейнер-застосунку), компоненти C1–C8.

| Параметр | Значення [є] |
|---|---|
| Образ | `python:3.10-slim`, збірка з `my_fastapi_app/Dockerfile` |
| Команда | `uvicorn main:app --host 0.0.0.0 --port 8000 --reload` |
| Порт | `8000:8000` |
| Конфігурація | `env_file: .env` |
| Том | `.:/app` (вихідний код змонтовано в контейнер) |
| Залежності | `currency_db` у стані healthy |

Прапорець `--reload` і монтування коду підходять лише для dev. Для production вони мають бути прибрані (розділ 3).

## currency_db

Опис у SDD: [C10. PostgreSQL](sdd.md#33-currency_db--сховище).

| Параметр | Значення [є] |
|---|---|
| Образ | `postgres:15-alpine` |
| Порт | `5424:5432` (5424 на хості, 5432 усередині мережі compose) |
| Дані | іменований том `currency_postgres_data` → `/var/lib/postgresql/data` |
| Конфігурація | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` з `.env` |
| Healthcheck | `pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}` |

Застосунок підключається за адресою `DB_HOST=currency_db`, `DB_PORT=5432` (внутрішня мережа compose), а не за `5424`.

## currency_cron

Опис у SDD: [C9. NBU Sync Job](sdd.md#32-currency_cron--завдання-синхронізації).

| Параметр | Значення [є] |
|---|---|
| Образ | той самий `python:3.10-slim` (збірка з `my_fastapi_app`) |
| Команда | `apt-get install cron`, `crontab /etc/cron.d/currency-cron`, `cron -f` |
| Залежності | `currency_db` (healthy), `currency_api` (started) |
| Розклад | `0 3 * * *` — щодня о 03:00 за часом контейнера (UTC) |
| Виконання | `cd /app && python -m scripts.sync_nbu >> /var/log/cron.log 2>&1` |
| Файл розкладу | `my_fastapi_app/crontab`, змонтований у `/etc/cron.d/currency-cron`; порожній рядок наприкінці файлу обов'язковий |

Інсталяція `cron` під час кожного старту контейнера потребує доступу до інтернету й сповільнює запуск; рішення — вбудувати `cron` в образ (розділ 3).

## Змінні середовища

Секрети в документі не зберігаються. Шаблон: `my_fastapi_app/.env.example`; робочий файл `.env` створюється копіюванням і не потрапляє в Git (`.gitignore`).

| Змінна | Хто читає | Обов'язкова | Приклад значення |
|---|---|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | контейнер `currency_db` | так | `postgres`, `<секрет>`, `currency_converter` |
| `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_HOST`, `DB_PORT` | `core/config.py` (api, cron) | так | `postgres`, `<секрет>`, `currency_converter`, `currency_db`, `5432` |
| `UPSTREAM_PROVIDER_URL` | `endpoints/currency.py` | ні, за замовчуванням `http://localhost:9999/api/rate` | `https://provider.example/api/rate` |
| `CORS_ALLOW_ORIGINS` | `main.py` | ні, за замовчуванням `http://localhost:8001,http://127.0.0.1:8001` | origin сайту документації для «Try it out» |
| `SONAR_TOKEN` | сервіс `sonar-scanner` | лише для сканування | не зберігається в репозиторії |

Примітка: `UPSTREAM_PROVIDER_URL` відсутня в `.env.example` і не передається в `docker-compose.yml`. Це розбіжність, зафіксована в аудиті ЛР№10 (вердикт «оновити»).

## 2. Середовища

| Параметр | dev [є] | test [є, локально] | production [ціль] |
|---|---|---|---|
| Запуск | `docker compose up` | `pytest` у `my_fastapi_app/` | `docker compose` або оркестратор без `--reload` |
| База даних | `currency_db` у compose | потрібна доступна БД за `DB_*` (імпорт `main` викликає `create_all`) | окремий інстанс PostgreSQL |
| Код у контейнері | змонтований том | — | зібраний в образ, без тому |
| Секрети | `.env` на машині розробника | `.env` | менеджер секретів / змінні CI, не файл |
| Відкриті порти | 8000, 5424 | — | лише 8000 (або через reverse proxy); 5424 закрито |
| Логування | консоль + `PIISanitizingFilter` | — | централізоване, з фільтром PII |

У CI (`docs.yml`) запускаються лише тести синхронізації та пов'язаної з нею логіки; повний набір виконується локально.

## 3. Цільова конфігурація production [ціль]

1. Прибрати `--reload` і монтування `.:/app`, збирати код в образ.
2. Вбудувати `cron` в образ `currency_cron`, щоб не встановлювати його при старті.
3. Додати `/health` та healthcheck для `currency_api`.
4. Передавати `UPSTREAM_PROVIDER_URL` у compose і додати її в `.env.example`.
5. Не публікувати порт бази на хост.
6. Секрети зберігати поза репозиторієм і поза образом.

## 4. CI/CD-конвейєр

Опис у SDD: [C11. Quality tooling](sdd.md#34-інструменти-якості).

Файл: `.github/workflows/complexity-audit.yml`, робоча назва «Complexity & Hotspots Audit». Статус [є].

| Тригери | `push`, `pull_request`, `workflow_dispatch` |
|---|---|
| Раннер | `ubuntu-latest`, контейнер `python:3.12`, права `contents: read` |

| # | Стадія | Дія |
|---|---|---|
| 1 | Checkout | `actions/checkout@v4`, `fetch-depth: 0` (повна історія для churn) |
| 2 | Safe directory | `git config --global --add safe.directory` |
| 3 | Install scanners | `pip install radon lizard` |
| 4 | Scan | `radon cc -s -j .` → `reports/radon-cc.json`, `lizard . --csv` → `reports/lizard.csv` |
| 5 | Git churn | зміни за 90 днів → `reports/churn-90d.txt` |
| 6 | Hotspots | `python tools/hotspots.py` → матриця |
| 7 | Summary | матриця додається в `$GITHUB_STEP_SUMMARY` |
| 8 | Artifact | `actions/upload-artifact@v4`, `if-no-files-found: error` |

**Quality Gates**

| Gate | Де працює | Умова |
|---|---|---|
| Цикломатична складність | pre-commit (`check_cc.py`, radon) | CC ≤ 10, інакше коміт заблоковано |
| Секрети в коді | pre-commit (`gitleaks` v8.18.2) | знайдений секрет блокує коміт |
| Артефакт звіту | CI, стадія 8 | відсутність звітів завалює збірку |
| Синхронність документації з кодом | CI, `docs-drift.yml` | маршрути збігаються з контрактом, сервіси й залежності запуску з ISD |
| Якість документації | CI, `docs.yml` | markdownlint, Spectral, strict-збірка, contract-тест |

### Конвеєр документації

Файл: `.github/workflows/docs.yml`. Тригери: `push` і `pull_request` у `dev` та `main`, щотижневий розклад і ручний запуск.

| Job | Стадії |
|---|---|
| `build` | checkout (повна історія) → Python → залежності з `requirements-docs.txt` → markdownlint → аудит `review_date` → Spectral → `mkdocs build --strict` → артефакт сайту |
| `contract` | PostgreSQL → запуск API → contract-тест Schemathesis проти `openapi.yaml` → тести синхронізації (`pytest`) |
| `deploy` | публікація на GitHub Pages; лише `push` у `dev` або `main` після успіху `build` і `contract` |

### Другий конвеєр: Docs Drift Check

Файл: `.github/workflows/docs-drift.yml`, тригери `push`, `pull_request`, `workflow_dispatch`. Запускає `python tools/doc_drift_check.py` на `ubuntu-latest` (Python 3.12). Це Quality Gate супроводу документації: збірка падає (код 1), якщо маршрут із коду відсутній у контракті `docs/api/openapi.yaml`, сервіс із compose не має розділу в цьому файлі або залежності запуску розійшлися з таблицею вище.

Обмеження, зафіксовані чесно: конвеєр складності лише вимірює метрики й **не запускає тести** (частину тестів запускає `docs.yml`) і **не розгортає** систему (CD відсутній). Gates складності й gitleaks працюють локально на pre-commit, у CI вони не продубльовані.

## sonarqube

Допоміжна інфраструктура якості, `docker-compose.sonar.yml` у корені репозиторію [є].

| Параметр | Значення |
|---|---|
| Сервіси | `sonarqube` (`sonarqube:community`, порт 9000, три іменовані томи), `sonar-scanner` (профіль `scan`) |
| Конфігурація сканування | `sonar-project.properties`: `sources=my_fastapi_app`, виключено `tests`, `scripts`, Python 3.12 |
| Токен | `SONAR_TOKEN` з середовища, не зберігається в репозиторії |

## 5. Моніторинг

| Що | Стан | Як |
|---|---|---|
| Журнал застосунку | [є] | стандартний `logging`, фільтр `PIISanitizingFilter` маскує email, телефони, токени |
| Журнал синхронізації | [є] | `/var/log/cron.log` у контейнері `currency_cron` |
| Стан деградації для клієнта | [є] | поле `system_status` у відповіді конвертації |
| Навантажувальна перевірка | [є] | `load_test.js` (k6), пороги `p95 < 200 мс`, `помилки < 1 %` |
| Health endpoint | [ціль] | `GET /health` з перевіркою з'єднання з БД |
| Сповіщення | [ціль] | алерт, якщо `sync_nbu` повертає код 1 або `system_status = degraded_fallback` понад заданий час |

## 6. Експлуатаційна документація

Операції з курсами: [RB-001](../runbooks/RB-001.md). Усі команди виконуються в `my_fastapi_app/`.

### Розгортання версії

```bash
git fetch --tags
git switch --detach <тег>
docker compose up -d --build
docker compose ps
curl "http://localhost:8000/api/v1/tasks/api/convert?amount=100&from_currency=USD&to_currency=UAH"
```

Health-перевірка: `currency_db` у стані `healthy`, запит повертає 200, `system_status = healthy`, сума правдоподібна. Окремого `/health` ще немає.

### Оновлення з міграціями

1. Прочитати `CHANGELOG.md` для цільової версії.
2. Зробити дамп бази.
3. Інструмента міграцій немає: `create_all` створює лише відсутні таблиці й **не змінює наявні**. Зміну колонок виконувати окремим SQL-скриптом, перевіреним на копії бази.
4. Розгорнути версію та виконати health-перевірку.
5. Відкат: попередній тег; якщо змінювалася схема, відновити дамп.

### Відновлення після відмови

Порядок: спочатку база, потім застосунок, потім синхронізація.

```bash
docker compose up -d currency_db
docker compose ps currency_db          # дочекатися healthy
docker compose cp ./backup.dump currency_db:/tmp/backup.dump
docker compose exec currency_db pg_restore -U postgres -d currency_converter --clean --if-exists /tmp/backup.dump
docker compose up -d currency_api
docker compose up -d currency_cron
```

Крок `pg_restore` потрібен лише при втраті або пошкодженні даних. Після нього виконати [RB-001](../runbooks/RB-001.md#верифікація).

### Цільові RTO та RPO

| Показник | Ціль | Розрахунок |
|---|---|---|
| RTO | 60 хвилин | виявлення до 30 хв + підняття бази та відновлення 15 хв + перевірка 15 хв |
| RPO | 24 години | повна копія раз на добу, тому втрачається щонайбільше доба змін |

Це **цілі**: моніторингу й автоматичних копій ще немає, тож фактичний RPO зараз не обмежений.

## Політика резервного копіювання

Статус: **цільова**; вручну перевірено лише дамп і відновлення.

| Параметр | Значення |
|---|---|
| Обсяг | база `currency_converter`: `users`, `user_activities`, `user_consents`, `currencies` |
| Тип і розклад | повна щодоби о 03:30 UTC; інкрементні не застосовуються через малий обсяг |
| Retention | 7 щоденних і 4 щотижневі копії |
| Шифрування | AES-256 (`gpg --symmetric`), ключ окремо від копій |
| Правило 3-2-1 | 3 копії: робоча база, дамп на локальному диску, дамп у хмарі; 2 типи носіїв; 1 копія поза майданчиком |
| Персональні дані | анонімізовані користувачі лишаються в старих копіях до ротації (до 4 тижнів) |

Створення копії:

```bash
docker compose exec currency_db pg_dump -U postgres -Fc -f /tmp/backup.dump currency_converter
docker compose cp currency_db:/tmp/backup.dump ./backup.dump
```

### Restore drill

Раз на місяць і після кожної зміни схеми. Відновлення виконується в окрему базу, робоча не змінюється.

```bash
docker compose exec currency_db createdb -U postgres restore_drill
docker compose exec currency_db pg_restore -U postgres -d restore_drill --exit-on-error /tmp/backup.dump
docker compose exec currency_db psql -U postgres -d restore_drill -c "SELECT (SELECT count(*) FROM users) AS users, (SELECT count(*) FROM user_consents) AS consents, (SELECT count(*) FROM currencies) AS currencies;"
docker compose exec currency_db dropdb -U postgres restore_drill
```

Критерій успіху: `pg_restore` без помилок, кількість рядків збігається з джерелом.

Протокол пробного відновлення на тестовому стенді (тестові дані, без шифрування):

```text
DATE 2026-11-29, PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)
17:52:22Z контрольні суми джерела
users|2|0b34aa8348282e7dab7d65fd079de730
user_consents|1|97d222df2464945810f8a99a5d4c10eb
currencies|3|7e5be37e71ee1ae27e37f7b54292662c
17:52:23Z pg_dump -Fc
exit=0 size=11610 bytes
17:52:23Z відновлення у чисту базу restore_drill
exit=0
17:52:23Z контрольні суми копії
users|2|0b34aa8348282e7dab7d65fd079de730
user_consents|1|97d222df2464945810f8a99a5d4c10eb
currencies|3|7e5be37e71ee1ae27e37f7b54292662c
тривалість dump+restore: .195414201 с
результат: PASS
```

Час на малій тестовій базі не є оцінкою RTO для реальних обсягів.

## 7. Відповідність компонентів SDD та ISD

| Компонент SDD | Розділ ISD |
|---|---|
| C1–C8 (currency_api) | [currency_api](#currency_api) |
| C9 (NBU Sync Job) | [currency_cron](#currency_cron) |
| C10 (PostgreSQL) | [currency_db](#currency_db) |
| C11 (Quality tooling) | [CI/CD-конвейєр](#4-cicd-конвейєр), [sonarqube](#sonarqube) |

## Пов'язані нотатки

[[sdd|SDD]] · [[0001-nbu-sync-via-cron-into-postgres|ADR-0001]] · [[0003-documentation-as-code|ADR-0003]] · [[local-setup|Локальне середовище]] · [[maintenance|Регламент підтримки]] · [[RB-001|RB-001]] · [[slo|SLO]]
