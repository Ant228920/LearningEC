---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [api]
---

# API Docs: як інтегруватися

Контракт [openapi.yaml](openapi.yaml) є єдиним джерелом істини. Версія API, маршрути, схеми та коди відповідей показані в [API Reference](reference.md), яка рендериться безпосередньо з цього файлу.

## Спробувати наживо

1. Запустіть API на порту 8000 ([локальне середовище](../developer/local-setup.md)).
2. Запустіть `mkdocs serve` (порт 8001).
3. Відкрийте [API Reference](reference.md), натисніть **Try it out**, потім **Execute**.

На опублікованому сайті виклики працюють лише тоді, коли API запущено локально, а origin сайту додано в `CORS_ALLOW_ORIGINS`.

## Клієнтський SDK

```bash
npx @openapitools/openapi-generator-cli generate -i docs/api/openapi.yaml -g python -o sdkclient
```

Каталог `sdkclient/` генерований, тому в Git не зберігається. Потрібна Java 11 або новіша.

## Пов'язані нотатки

[[reference|API Reference]] · [[contract-testing|Перевірка контракту]] · [[0004-api-first-openapi-contract|ADR-0004]] · [[sdd|SDD]]
