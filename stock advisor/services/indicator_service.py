import pandas as pd


class IndicatorService:

    def __init__(self, history_data: list):

        self.df = pd.DataFrame(history_data)

        if "date" in self.df.columns:
            self.df["date"] = pd.to_datetime(self.df["date"])

        self.df.sort_values(
            by="date",
            inplace=True
        )
    
    def calculate_sma(
        self,
        period: int = 20
    ):

        return (
            self.df["close"]
            .rolling(period)
            .mean()
            .iloc[-1]
        )

    def calculate_ema(
        self,
        period: int = 20
    ):

        return (
            self.df["close"]
            .ewm(span=period, adjust=False)
            .mean()
            .iloc[-1]
        )

    def calculate_rsi(
        self,
        period: int = 14
    ):

        delta = self.df["close"].diff()

        gains = delta.where(
            delta > 0,
            0
        )

        losses = -delta.where(
            delta < 0,
            0
        )

        avg_gain = gains.rolling(period).mean()

        avg_loss = losses.rolling(period).mean()

        rs = avg_gain / avg_loss

        rsi = 100 - (
            100 / (1 + rs)
        )

        return rsi.iloc[-1]

    def calculate_macd(self):

        ema12 = (
            self.df["close"]
            .ewm(span=12)
            .mean()
        )

        ema26 = (
            self.df["close"]
            .ewm(span=26)
            .mean()
        )

        macd = ema12 - ema26

        signal = (
            macd
            .ewm(span=9)
            .mean()
        )

        return {
            "macd": macd.iloc[-1],
            "signal": signal.iloc[-1]
        }
    
    def volume_trend(self):

        avg_volume = (
            self.df["volume"]
            .tail(20)
            .mean()
        )

        current_volume = (
            self.df["volume"]
            .iloc[-1]
        )

        return {
            "average_volume": avg_volume,
            "current_volume": current_volume,
            "volume_ratio":
                current_volume / avg_volume
        }

    def get_trend(self):

        sma20 = self.calculate_sma(20)
        sma50 = self.calculate_sma(50)

        current_price = (
            self.df["close"]
            .iloc[-1]
        )

        if current_price > sma20 > sma50:
            return "bullish"

        if current_price < sma20 < sma50:
            return "bearish"

        return "sideways"

    def generate_summary(self):
        return {

            "current_price":
                float(self.df["close"].iloc[-1]),
            "sma20":
                round(self.calculate_sma(20), 2),
            "sma50":
                round(self.calculate_sma(50), 2),
            "rsi":
                round(self.calculate_rsi(), 2),
            "macd":
                self.calculate_macd(),
            "trend":
                self.get_trend(),
            "volume":
                self.volume_trend()
        }
    
    