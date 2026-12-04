import yfinance as yf

class MarketService:

    def get_history(self, ticker: str, period: str = "1d"):
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        history = []
        for index, row in df.iterrows():
            history.append({
                "date": index.strftime("%Y-%m-%d"),
                "close": float(row["Close"]),
                "volume": int(row["Volume"])
            })
        return history