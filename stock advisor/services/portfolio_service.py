class PortfolioService:

    def __init__(self, holdings):
        self.holdings = holdings
    
    def get_portfolio_value(self):
        total = 0
        for holding in self.holdings:
            total += (
                holding["quantity"]
                *
                holding["price"]
            )
        return total
    
    def get_position_value(
        self,
        ticker
    ):
        for holding in self.holdings:
            if holding["ticker"] == ticker:
                return (
                    holding["quantity"]
                    *
                    holding["price"]
                )
        return 0

    def get_allocation(
        self,
        ticker
    ):

        position_value = (
            self.get_position_value(
                ticker
            )
        )

        portfolio_value = (
            self.get_portfolio_value()
        )

        if portfolio_value == 0:
            return 0

        return (
            position_value
            /
            portfolio_value
        ) * 100

    def get_risk_level(
        self,
        ticker
    ):

        allocation = (
            self.get_allocation(
                ticker
            )
        )

        if allocation > 40:
            return "HIGH"

        elif allocation > 20:
            return "MEDIUM"

        return "LOW"
    
    def portfolio_summary(
        self,
        ticker
    ):

        return {

            "position_value":
                self.get_position_value(
                    ticker
                ),

            "portfolio_value":
                self.get_portfolio_value(),

            "allocation_percent":
                round(
                    self.get_allocation(
                        ticker
                    ),
                    2
                ),

            "risk_level":
                self.get_risk_level(
                    ticker
                )
        }