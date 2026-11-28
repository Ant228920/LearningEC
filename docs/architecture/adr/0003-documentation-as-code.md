---
owner: Ant228920
status: published
review_date: 2027-05-14
tags: [architecture, ops]
---

# ADR-0003: Documentation as Code на MkDocs Material

| Поле | Значення |
|---|---|
| **Номер** | 0003 |
| **Статус** | Accepted |
| **Дата рішення** | 2026-11-28 |
| **Автор** | Ant228920 |
| **Пов'язано** | [ISD](../isd.md), [регламент](../../developer/maintenance.md) |

## Контекст

Паспорт проєкту лежав набором Markdown-файлів без навігації, пошуку та перевірки посилань.

## Розглянуті альтернативи

| Варіант | Переваги | Недоліки |
|---|---|---|
| Wiki або Notion | Зручно редагувати | Версії не прив'язані до коду, немає CI |
| Docusaurus | Багаті можливості | Окремий Node-стек для Python-проєкту |
| MkDocs Material | Markdown, strict-збірка, Python | Потребує плагінів і фіксації версій |

## Рішення

Документація живе в репозиторії, збирається MkDocs Material (`--strict`) і публікується на GitHub Pages через GitHub Actions.

## Наслідки

- Дефект посилань або навігації зупиняє публікацію.
- Версії залежностей закріплені в `requirements-docs.txt`.
- Material for MkDocs оголосив кінець підтримки 5 травня 2027 року; перехід на наступника (Zensical) потребуватиме окремого ADR.

## Пов'язані нотатки

[[adr-index|Журнал ADR]] · [[isd|ISD]] · [[maintenance|Регламент]] · [[0004-api-first-openapi-contract|ADR-0004]]
