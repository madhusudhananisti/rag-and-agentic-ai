from services.market_service import MarketService
from services.history_service import HistoryService

service = MarketService()
historyService = HistoryService()

try:
    #df = service.get_history("RELIANCE.NS", "1d")
    #print(df)
    #historyService.sync_from_market_service("RELIANCE.NS")
    print(historyService.get_history_as_dict("RELIANCE.NS", 100))
except Exception as ex:
     print(f"Error fetching data: {ex}")

