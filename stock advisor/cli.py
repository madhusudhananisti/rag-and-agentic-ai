from graph.workflow import workflow


def main():
    print("\n=== Stock Advisor ===")
    ticker = input("Enter ticker symbol: ").upper()
    quantity = int(input("Enter current holdings: "))
    current_price = float(input("Enter current stock price: "))
    initial_state = {
        "ticker": ticker,
        "quantity": quantity,
        "current_price": current_price
    }
    result = workflow.invoke(initial_state)
    recommendation = result["recommendation"]
    print("\n=== Recommendation ===")
    print(f"Ticker   : {ticker}")
    print(f"Action   : {recommendation['action']}")
    print(f"Quantity : {recommendation['quantity']}")


if __name__ == "__main__":
    main()