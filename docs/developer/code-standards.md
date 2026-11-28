---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [ops]
---

# Стандарти коду

| Правило | Чим перевіряється |
|---|---|
| Цикломатична складність функції не більше 10 | pre-commit: `check_cc.py` (radon) |
| Секрети не потрапляють у репозиторій | pre-commit: `gitleaks`; конфігурація лише через `.env` |
| Шари: endpoint → repository → db | code review, [SDD](../architecture/sdd.md#3-компоненти) |
| Вхідні дані та відповіді описуються Pydantic-схемами | code review |
| Спільні константи незмінні (`MappingProxyType`, `frozen dataclass`) | тести `test_immutable_value_objects.py` |
| Персональні дані в логах маскуються | `core/secure_logger.py`, тести |
| Повідомлення комітів: `type(scope): опис` | code review |

## Пов'язані нотатки

[[CONTRIBUTING|CONTRIBUTING]] · [[sdd|SDD]] · [[python-reference|Довідник коду]]
