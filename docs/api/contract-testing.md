---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [api, ops]
---

# Перевірка контракту

## Лінтинг (Spectral)

```bash
npx @stoplight/spectral-cli lint docs/api/openapi.yaml --fail-severity=error
```

Правила задані у файлі `.spectral.yaml`: кожна операція має `description`, кожна схема має `example`, помилки описані спільною схемою `Error`.

## Контрактний дрейф (Schemathesis)

При запущеному API:

```bash
schemathesis run docs/api/openapi.yaml --url http://localhost:8000 --checks status_code_conformance,content_type_conformance,response_schema_conformance
```

Тест перевіряє, що фактичні коди, типи вмісту та тіла відповідей відповідають контракту. Він надсилає запити, які змінюють дані, тому запускайте його лише на тестовій базі.

## Відомі дефекти, зафіксовані в контракті

Контракт описує фактичну поведінку, зокрема відповіді 500, які є дефектами коду. Перелік: [SDD, розділ 6](../architecture/sdd.md#6-відомі-розбіжності-й-технічний-борг).

## Пов'язані нотатки

[[api-overview|API Docs]] · [[sdd|SDD]] · [[CONTRIBUTING|CONTRIBUTING]]
