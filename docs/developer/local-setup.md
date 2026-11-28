---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [ops]
---

# Локальне середовище

Потрібні: Git, Docker з Docker Compose, Python 3.12, Node.js 22 (для лінтерів).

## API

```bash
git clone https://github.com/Ant228920/LearningEC.git
cd LearningEC
git switch dev
cd my_fastapi_app
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# у .env замініть your_secret_password_here (в обох місцях)
docker compose up --build
```

API: `http://localhost:8000`. Опис змінних: [ISD](../architecture/isd.md#змінні-середовища).

Ручна синхронізація курсів (зараз падає, див. [відомі дефекти](../architecture/sdd.md#6-відомі-розбіжності-й-технічний-борг)):

```bash
docker compose exec currency_cron python -m scripts.sync_nbu
```

## Тестові користувачі

Для маршрутів `/users/...` потрібен запис у таблиці `users`:

```bash
docker compose exec currency_db psql -U postgres -d currency_converter -c "INSERT INTO users (email, username, hashed_password, is_anonymized) VALUES ('test@example.com', 'test', 'x', false) RETURNING id;"
```

## Тести

```bash
docker compose exec currency_api python -m pytest
```

## База знань

Команди виконуються з кореня репозиторію:

```bash
pip install -r requirements-docs.txt
mkdocs serve                  # http://localhost:8001
mkdocs build --strict
```

## Obsidian

Відкрийте корінь репозиторію як Vault (`Open folder as vault`), увімкніть Graph view і задайте фільтр `path:docs`.

## Пов'язані нотатки

[[CONTRIBUTING|CONTRIBUTING]] · [[isd|ISD]] · [[contract-testing|Перевірка контракту]]
