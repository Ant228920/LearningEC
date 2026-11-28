# Currency Converter API

REST-сервіс на FastAPI, який конвертує суму між валютами за крос-курсом (курси НБУ в PostgreSQL, запасний варіант `degraded_fallback`) і має модуль приватності (GDPR).

## Швидкий старт

Потрібні Git і Docker з Docker Compose.

```bash
git clone https://github.com/Ant228920/LearningEC.git
cd LearningEC
git switch dev
cd my_fastapi_app
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# у .env замініть your_secret_password_here (в обох місцях)
docker compose up --build
```

Перевірка:

```bash
curl "http://localhost:8000/api/v1/tasks/api/convert?amount=100&from_currency=USD&to_currency=EUR"
```

## База знань

Сайт: <https://ant228920.github.io/LearningEC/>

| Питання | Розділ |
|---|---|
| Як приєднатися до розробки? | [CONTRIBUTING](docs/developer/CONTRIBUTING.md), [локальне середовище](docs/developer/local-setup.md) |
| Як інтегруватися? | [API Docs](docs/api/api-overview.md), [контракт](docs/api/openapi.yaml) |
| Чому система влаштована саме так? | [SDD](docs/architecture/sdd.md), [ISD](docs/architecture/isd.md), [ADR](docs/architecture/adr/adr-index.md) |

## Definition of Done: документаційні перевірки

| Що перевіряється | Інструмент | Поведінка при порушенні |
|---|---|---|
| Контракти | Spectral | CI падає |
| Розмітка | markdownlint | CI падає |
| Посилання та навігація | `mkdocs build --strict` | CI падає |
| Відповідність API контракту | Schemathesis, `doc_drift_check.py` | CI падає |
| Актуальність | `review_date` у front matter | список прострочених у звіті CI |

Чек-лист pull request: [docs-or-don’t-merge](docs/developer/CONTRIBUTING.md#definition-of-done-docs-or-dont-merge).
