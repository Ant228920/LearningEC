from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from models.currency import Currency

class CurrencyRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_by_code(self, code: str) -> Currency | None:
        return self._db.query(Currency).filter(Currency.code == code).first()

    def list_all(self) -> list[Currency]:
        return self._db.query(Currency).order_by(Currency.code).all()

    def upsert_currencies(self, currencies_data: list[dict]) -> None:
        if not currencies_data:
            return

        stmt = insert(Currency).values(currencies_data)

        on_conflict_stmt = stmt.on_conflict_do_update(
            index_elements=['code'],
            set_={
                "name": stmt.excluded.name,
                "symbol": stmt.excluded.symbol,
                "rate": stmt.excluded.rate,
            },
        )

        self._db.execute(on_conflict_stmt)
        self._db.commit()