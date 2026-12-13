class DecisionService:

    def __init__(
        self,
        indicator_summary,
        portfolio_summary,
        current_quantity
    ):

        self.indicator = indicator_summary
        self.portfolio = portfolio_summary
        self.current_quantity = current_quantity
    
    def calculate_technical_score(self):

        score = 0

        if self.indicator["trend"] == "bullish":
            score += 3

        if self.indicator["rsi"] < 70:
            score += 2

        macd = self.indicator["macd"]["macd"]
        signal = self.indicator["macd"]["signal"]

        if macd > signal:
            score += 2

        volume_ratio = (
            self.indicator["volume"]["volume_ratio"]
        )

        if volume_ratio > 1:
            score += 1

        return score
    
    def calculate_portfolio_adjustment(self):

        risk = self.portfolio["risk_level"]

        if risk == "LOW":
            return 2

        elif risk == "MEDIUM":
            return 0

        elif risk == "HIGH":
            return -3

        return 0

    def should_buy(self):
        trend = self.indicator["trend"]
        rsi = self.indicator["rsi"]
        macd = self.indicator["macd"]["macd"]
        signal = self.indicator["macd"]["signal"]
        volume_ratio = (
            self.indicator["volume"]["volume_ratio"]
        )
        return (
            trend == "bullish"
            and rsi < 70
            and macd > signal
            and volume_ratio > 1.0
        )

    def calculate_final_score(self):
        technical_score = (
            self.calculate_technical_score()
        )
        portfolio_score = (
            self.calculate_portfolio_adjustment()
        )
        return (
            technical_score
            +
            portfolio_score
        )

    def should_sell(self):
        trend = self.indicator["trend"]
        rsi = self.indicator["rsi"]
        macd = self.indicator["macd"]["macd"]
        signal = self.indicator["macd"]["signal"]
        return (
            rsi > 75
            or trend == "bearish"
            or macd < signal
        )
    
    def calculate_buy_quantity(self):

        return max(
            1,
            int(self.current_quantity * 0.20)
        )
    
    def calculate_sell_quantity(self):

        return max(
            1,
            int(self.current_quantity * 0.10)
        )

    def determine_quantity(
        self,
        action: str,
        allocation_percent: float
    ):

        if action == "HOLD":
            return 0

        if action == "STRONG_BUY":

            if allocation_percent < 10:
                return int(self.current_quantity * 0.30)

            elif allocation_percent < 20:
                return int(self.current_quantity * 0.20)

            return int(self.current_quantity * 0.10)

        if action == "BUY":

            if allocation_percent < 10:
                return int(self.current_quantity * 0.20)

            elif allocation_percent < 20:
                return int(self.current_quantity * 0.10)

            elif allocation_percent < 40:
                return int(self.current_quantity * 0.05)

            return 0

        if action == "SELL":

            if allocation_percent > 50:
                return int(self.current_quantity * 0.25)

            elif allocation_percent > 30:
                return int(self.current_quantity * 0.15)

            return int(self.current_quantity * 0.10)

        return 0

    def get_recommendation(self):

        score = self.calculate_final_score()

        action = self.determine_action(score)

        quantity = self.determine_quantity(
            action,
            self.portfolio["allocation_percent"]
        )

        return {
            "action": action,
            "quantity": quantity
        }
    
    def determine_action(self, score):
        rsi = self.indicator["rsi"]
        if rsi >= 80:
            return "SELL"
        if score >= 7:
            return "STRONG_BUY"
        if score >= 4:
            return "BUY"
        if score >= 2:
            return "HOLD"
        return "SELL"