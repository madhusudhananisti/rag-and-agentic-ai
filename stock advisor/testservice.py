from services.market_service import MarketService
from services.history_service import HistoryService
from services.indicator_service import IndicatorService


service = MarketService()
historyService = HistoryService()


try:
    ticker = "ABCAPITAL.NS"
    period = "1d"
    df = service.get_history(ticker, period)
    print(df)
    historyService.sync_from_market_service(ticker)
    sample_history = historyService.get_history_as_dict(ticker, 100)
    indicatorService = IndicatorService(sample_history)  
    print("\n=== Individual Indicators ===")

    print(f"SMA(20): {indicatorService.calculate_sma(20):.2f}")

    print(f"EMA(20): {indicatorService.calculate_ema(20):.2f}")

    print(f"RSI(14): {indicatorService.calculate_rsi():.2f}")

    macd = indicatorService.calculate_macd()
    print(f"MACD: {macd}")

    volume = indicatorService.volume_trend()
    print(f"Volume Trend: {volume}")

    trend = indicatorService.get_trend()
    print(f"Trend: {trend}")

    print("\n=== Consolidated Summary ===")

    summary = indicatorService.generate_summary()

    for key, value in summary.items():
        print(f"{key}: {value}")
except Exception as ex:
     print(f"Error fetching data: {ex}")

