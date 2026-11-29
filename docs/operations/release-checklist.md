---
owner: Ant228920
status: published
review_date: 2027-02-27
tags: [ops]
---

# Release Checklist (go/no-go)

Реліз виконується лише тоді, коли всі пункти позначені.

- [ ] `pytest` зелений
- [ ] contract-тест і `mkdocs build --strict` зелені
- [ ] міграції перевірені на тестовій копії бази (або зафіксовано, що міграцій немає)
- [ ] оновлено документацію та `CHANGELOG.md` ([Definition of Done](../developer/CONTRIBUTING.md))
- [ ] моніторинг і алерти перевірені; поки моніторингу немає, призначено ручну перевірку за [RB-001](../runbooks/RB-001.md)
- [ ] зроблено дамп бази, план відкату під рукою
- [ ] комунікація підготовлена: що змінюється, коли, кому повідомити
- [ ] бюджет помилок не вичерпано або є виняток від CCB

## Ланцюг простежуваності релізу

| Ланка | Для RFC-001 |
|---|---|
| Вимога | курси в базі відповідають НБУ (ADR-0001) |
| RFC | [RFC-001](rfc-001.md), протокол [CCB-001](ccb-001.md) |
| Коміти | `docs(maintenance): deliver capa actions and swebok plan, PASS` |
| Тести | `tests/test_currency_upsert.py` |
| CHANGELOG | розділ `Fixed` |
| Тег Git | `v1.0.1` (створюється після злиття) |
| Артефакт збірки | Docker-образ `currency_api` / `currency_cron`, зібраний з тегу |

## Пов'язані нотатки

[[rfc-001|RFC-001]] · [[ccb-001|CCB]] · [[CONTRIBUTING|CONTRIBUTING]]
