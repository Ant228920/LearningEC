---
owner: Ant228920
status: published
review_date: 2027-02-13
tags: [ops]
---

# CONTRIBUTING

## Як внести зміну

1. Створіть гілку від `dev`: `git switch -c feat/назва`.
2. Налаштуйте [локальне середовище](local-setup.md) і виконайте `pre-commit install`.
3. Дотримуйтесь [стандартів коду](code-standards.md).
4. Відкрийте pull request у `dev` і пройдіть чек-лист нижче.

## Definition of Done: docs-or-don’t-merge

Pull request, що змінює публічну поведінку (новий ендпоінт, конфігурація, формат відповіді), **не зливається** без виконання всіх пунктів:

- [ ] Оновлено зачеплені сторінки в `docs/`
- [ ] Оновлено контракт `docs/api/openapi.yaml` і за потреби `info.version` (SemVer)
- [ ] Додано запис у `CHANGELOG.md`
- [ ] `spectral lint docs/api/openapi.yaml`: 0 errors
- [ ] `npx markdownlint-cli2`: 0 помилок
- [ ] `mkdocs build --strict` завершується з кодом 0
- [ ] `python tools/doc_drift_check.py` повертає PASS
- [ ] Оновлено `review_date` у front matter змінених документів
- [ ] Для нового архітектурного рішення створено ADR
- [ ] Є схвалення власника документації за `CODEOWNERS`

## Версії документації

Мажорний знімок документації фіксується тегом, що відповідає релізу системи:

```bash
git tag -a docs-v1.0 -m "Documentation snapshot v1.0"
git push origin docs-v1.0
git switch --detach docs-v1.0   # відновити знімок
```

## Пов'язані нотатки

[[local-setup|Локальне середовище]] · [[code-standards|Стандарти коду]] · [[maintenance|Регламент]] · [[api-overview|API Docs]]
