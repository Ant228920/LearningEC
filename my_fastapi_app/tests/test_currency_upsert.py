"""Інтеграційний тест upsert на справжньому PostgreSQL (INC-001, CA-2).

Усе виконується в транзакції, яка відкочується: дані бази не змінюються.
"""
import pytest
from sqlalchemy.orm import Session

from db.session import Base, engine
from repository.currency_repository import CurrencyRepository


@pytest.fixture
def repo():
    with engine.connect() as connection:
        transaction = connection.begin()
        Base.metadata.create_all(bind=connection)
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            yield CurrencyRepository(session)
        transaction.rollback()


def test_upsert_inserts_then_updates(repo):
    first = {"code": "ZZT", "name": "Test", "symbol": "", "rate": 10.0}
    second = {"code": "ZZT", "name": "Test updated", "symbol": "z", "rate": 12.5}

    repo.upsert_currencies([first])
    repo.upsert_currencies([second])

    saved = repo.get_by_code("ZZT")
    assert (saved.name, saved.symbol, saved.rate) == ("Test updated", "z", 12.5)
