from datetime import date

from db.models import StockHistory
from db.database import SessionLocal

session = SessionLocal()

record = StockHistory(
    ticker="RELIANCE",
    date=date.today(),
    close_price=2550.75,
    volume=12500000
)

session.add(record)
session.commit()

session.close()