from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Numeric,
    BigInteger,
    create_engine
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class StockHistory(Base):
    __tablename__ = "stock_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(20), nullable=False, index=True)
    date = Column(String(20), nullable=False, index=True)
    close_price = Column(Numeric(10, 2), nullable=False)
    volume = Column(BigInteger)

    def __repr__(self):
        return (
            f"<StockHistory("
            f"ticker='{self.ticker}', "
            f"date='{self.date}', "
            f"close_price={self.close_price}, "
            f"volume={self.volume})>"
        )