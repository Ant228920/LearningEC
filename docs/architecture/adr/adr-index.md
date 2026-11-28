---
owner: Ant228920
status: published
review_date: 2027-05-14
tags: [architecture]
---

# Журнал архітектурних рішень (ADR)

| ADR | Рішення | Статус |
|---|---|---|
| [ADR-0001](0001-nbu-sync-via-cron-into-postgres.md) | Курси НБУ синхронізуються за розкладом у PostgreSQL | Accepted |
| [ADR-0002](0002-retry-with-static-fallback.md) | Retry з backoff і статичний fallback | Accepted |
| [ADR-0003](0003-documentation-as-code.md) | Documentation as Code на MkDocs Material | Accepted |
| [ADR-0004](0004-api-first-openapi-contract.md) | OpenAPI-контракт як єдине джерело істини про API | Accepted |

## Правила

1. Нумерація наскрізна; номер не використовується повторно.
2. Життєвий цикл: `Proposed` → `Accepted` → `Superseded by ADR-NNNN`.
3. Прийнятий запис не переписується. Нове рішення оформлюється новим ADR, а в старому змінюється лише статус.
4. Замінених рішень поки немає.

## Пов'язані нотатки

[[0001-nbu-sync-via-cron-into-postgres|ADR-0001]] · [[0002-retry-with-static-fallback|ADR-0002]] · [[0003-documentation-as-code|ADR-0003]] · [[0004-api-first-openapi-contract|ADR-0004]] · [[sdd|SDD]]
