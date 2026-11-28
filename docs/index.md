---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [architecture, ops]
---

# Currency Converter: база знань

REST-сервіс на FastAPI, який конвертує валюти за курсами НБУ та має модуль приватності (GDPR).

## Чотири рівні документації

| Рівень | Питання | Де відповідь |
|---|---|---|
| 1. README | Що це і як запустити? | `README.md` у корені репозиторію |
| 2. Developer Docs | Як приєднатися до розробки? | [CONTRIBUTING](developer/CONTRIBUTING.md), [локальне середовище](developer/local-setup.md), [стандарти коду](developer/code-standards.md) |
| 3. API Docs | Як інтегруватися? | [огляд API](api/api-overview.md), [API Reference](api/reference.md) |
| 4. Architecture Docs | Чому система влаштована саме так? | [SDD](architecture/sdd.md), [ISD](architecture/isd.md), [ADR](architecture/adr/adr-index.md) |

## За аудиторією

- **Новачок:** [локальне середовище](developer/local-setup.md), потім [handover](developer/handover.md).
- **Розробник і QA:** [API Reference](api/reference.md), [SDD](architecture/sdd.md), [перевірка контракту](api/contract-testing.md).
- **DevOps:** [ISD](architecture/isd.md), [регламент підтримки](developer/maintenance.md).

## Пов'язані нотатки

[[CONTRIBUTING|CONTRIBUTING]] · [[api-overview|API Docs]] · [[sdd|SDD]] · [[isd|ISD]] · [[adr-index|Журнал ADR]]

[Missing page](missing-page.md)