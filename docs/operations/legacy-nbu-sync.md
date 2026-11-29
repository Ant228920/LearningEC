---
owner: Ant228920
status: published
review_date: 2027-02-27
tags: [architecture, ops]
---

# Legacy-компонент: синхронізація курсів НБУ (C9)

Вибраний, бо в [handover](../developer/handover.md) має високий ризик втрати знань і невирішений дефект. Стан описано **до** виправлення (коміт `bd860ec`).

## Граф залежностей

```mermaid
flowchart LR
    cron["cron 03:00 UTC<br/>crontab"] --> job["scripts/sync_nbu.py<br/>sync_currencies()"]
    op(["Оператор: RB-001"]) --> job
    job --> parse["parse_currency_item()"]
    job -->|HTTPS| nbu["API НБУ"]
    job --> repo["CurrencyRepository<br/>upsert_currencies()"]
    job --> sess["db/session.py"]
    sess --> cfg["core/config.py (.env)"]
    repo --> table[("currencies")]
    convert["GET /api/convert"] --> table
    list["GET /api/currencies"] --> table
```

## Схема даних

| Колонка | Тип | Обмеження | Звідки |
|---|---|---|---|
| `id` | integer | PK | база |
| `code` | string | unique, not null | поле `cc` |
| `name` | string | not null | поле `txt` |
| `symbol` | string | nullable | словник `CURRENCY_SYMBOLS` |
| `rate` | float | not null | поле `rate`, гривень за одиницю |

Часу оновлення в таблиці немає, тому актуальність даних із бази визначити неможливо.

## Ключові функції

| Функція | Призначення |
|---|---|
| `parse_currency_item` | перевіряє запис НБУ, відкидає `RUB`, `BYN` і некоректні коди |
| `sync_currencies` | завантажує, розбирає, додає `UAH = 1`, записує; повертає `True` або `False` |
| `upsert_currencies` | вставляє або оновлює записи за `code` |

## Твердження та рівень довіри

| # | Твердження | Довіра | Як перевірено або як перевірити |
|---|---|---|---|
| 1 | `RUB`, `BYN` і коди не з трьох великих літер відкидаються | verified | `tests/test_sync.py` |
| 2 | Запис у базу завжди завершується `ValueError`, код виходу 1 | verified | запуск 2026-11-29 на PostgreSQL 16, а також у Docker (PostgreSQL 15) |
| 3 | Після невдачі таблиця на чистій базі порожня | verified | INC-001, крок T1 |
| 4 | Нечисловий `rate` дає неперехоплений `ValueError` | verified | прямий виклик `parse_currency_item` |
| 5 | Помилка виникає до звернення до бази, тому недоступність БД її не змінює | verified | запуск з хибним `DB_PORT` |
| 6 | Планове завдання з `/etc/cron.d` виконується щодня | assumed | дочекатися 03:00 UTC і переглянути `cron.log` |
| 7 | Команда `crontab` додатково створює зламане завдання, бо поле `root` читається як команда | assumed | `docker compose exec currency_cron crontab -l`, журнал cron |
| 8 | Кінці рядків CRLF у Windows ламають файл `crontab` | assumed | запустити `file crontab` у контейнері |
| 9 | Зникла з відповіді НБУ валюта лишається в таблиці зі старим курсом | assumed | тест із двома послідовними синхронізаціями |

## Реєстр технічного боргу та ризиків

| ID | Тип | Опис | Наслідок | Пріоритет |
|---|---|---|---|---|
| TD-1 | code | `on_conflict_do_update` без `set_` | курси не записуються | критичний |
| TD-2 | test | запис у базу не тестується, CI не запускає `pytest` | дефекти проходять непомітно | високий |
| TD-3 | architecture | результат синхронізації видно лише у файлі всередині контейнера | збій ніхто не помічає | високий |
| TD-4 | architecture | запасні курси мають базу USD, а таблиця має базу UAH | хибні суми (100 USD → 2.41 UAH) | високий |
| TD-5 | architecture | немає часу оновлення в `currencies` | застарілі дані виглядають як `healthy` | середній |
| TD-6 | code | URL НБУ жорстко записаний у коді | важко тестувати й симулювати | низький |
| TD-7 | documentation | поведінка cron не перевірена (твердження 6–8) | невідомо, чи працює розклад | середній |
| TD-8 | test | 5 тестів залежать від наявних користувачів у базі | повний `pytest` не можна запустити на чистій базі | середній |

## Пов'язані нотатки

[[sdd|SDD]] · [[0001-nbu-sync-via-cron-into-postgres|ADR-0001]] · [[RB-001|RB-001]] · [[incident-001|INC-001]]
