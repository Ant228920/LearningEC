# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/), версії за SemVer.

## [Unreleased]

### Fixed

- Синхронізація курсів НБУ знову записує дані: повернуто `set_` в upsert (RFC-001, INC-001).

### Added

- База знань MkDocs Material, ADR-0003 та ADR-0004.
- Контракт `docs/api/openapi.yaml`, правила Spectral, contract-тест.
- Конвеєр `docs.yml` і аудит `review_date`.
- CORS для сайту документації (`CORS_ALLOW_ORIGINS`).
- Експлуатаційні документи: RB-001, SLO, RFC, CCB, інцидент, CAPA, план супроводу.
- Тест upsert на PostgreSQL і запуск тестів синхронізації в CI.

### Changed

- Назва та опис застосунку: Currency Converter API.
- Необроблені помилки (500) повертаються як JSON `{"detail": "Internal Server Error"}`.
- SDD та ISD перенесено в `docs/architecture/`.
