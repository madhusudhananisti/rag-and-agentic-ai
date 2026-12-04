from services.market_service import MarketService

service = MarketService()

try:
    df = service.get_history("RELIANCE.NS", "1d")
    print(df)
except Exception as ex:
     print(f"Error fetching data: {ex}")

