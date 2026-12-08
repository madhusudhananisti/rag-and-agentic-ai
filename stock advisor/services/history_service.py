from datetime import date

from db.database import SessionLocal
from db.models import StockHistory
from services.market_service import MarketService


class HistoryService:

    def __init__(self):
        self.db = SessionLocal()

    def save_market_data(
        self,
        ticker: str,
        close_price: float,
        volume: int,
        trade_date: date
    ):

        existing = (
            self.db.query(StockHistory)
            .filter(
                StockHistory.ticker == ticker,
                StockHistory.date == trade_date
            )
            .first()
        )

        if existing:
            return False

        record = StockHistory(
            ticker=ticker,
            date=trade_date,
            close_price=close_price,
            volume=volume
        )

        self.db.add(record)
        self.db.commit()

        return True

    def get_history(
        self,
        ticker: str,
        limit: int = 200
    ):

        records = (
            self.db.query(StockHistory)
            .filter(StockHistory.ticker == ticker)
            .order_by(StockHistory.date.desc())
            .limit(limit)
            .all()
        )

        return records

    def close(self):
        self.db.close()

    def sync_from_market_service(
        self,
        ticker: str
    ):

        market_service = MarketService()

        history = market_service.get_history(
            ticker=ticker,
            period="1mo"
        )

        for record in history:
            self.save_market_data(
                ticker=ticker,
                trade_date=record["date"],
                close_price=record["close"],
                volume=record["volume"]
            )
    
    def get_history_as_dict(
        self,
        ticker: str,
        limit: int = 200
    ):

        rows = self.get_history(
            ticker=ticker,
            limit=limit
        )

        return [
            {
                "date": row.date,
                "close": float(row.close_price),
                "volume": row.volume
            }
            for row in rows
        ]