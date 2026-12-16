from typing import TypedDict
from services.market_service import MarketService
from services.history_service import HistoryService
from services.indicator_service import IndicatorService
from services.portfolio_service import PortfolioService
from services.decision_service import DecisionService
from langgraph.graph import StateGraph

class StockAdvisorState(TypedDict):
    ticker: str
    quantity: int
    current_price: float
    history_data: list
    indicator_summary: dict
    portfolio_summary: dict
    recommendation: dict

def market_node(state):
    print("Fetching market data...")
    service = MarketService()
    history = service.get_history(
        state["ticker"],
        period="1y"
    )
    state["history_data"] = history
    return state

def history_node(state):
    print("Syncing historical data...")
    agent = HistoryService()
    agent.sync_from_market_service(
        state["ticker"]
    )
    state["history_data"] = (
        agent.get_history_as_dict(
            state["ticker"],
            limit=250
        )
    )
    return state

def indicator_node(state):
    print("Calculating indicators...")
    service = IndicatorService(
        state["history_data"]
    )
    summary = (
        service.generate_summary()
    )
    state["indicator_summary"] = (
        summary
    )
    return state

def portfolio_node(state):
    print("Analyzing portfolio...")
    holdings = [
        {
            "ticker":
                state["ticker"],

            "quantity":
                state["quantity"],

            "price":
                state["current_price"]
        }
    ]

    service = PortfolioService(
        holdings
    )
    state["portfolio_summary"] = (
        service.portfolio_summary(
            state["ticker"]
        )
    )
    return state

def decision_node(state):
    print("Generating recommendation...")

    service = DecisionService(
        indicator_summary=
        state["indicator_summary"],

        portfolio_summary=
        state["portfolio_summary"],

        current_quantity=
        state["quantity"]
    )

    state["recommendation"] = (
        service.get_recommendation()
    )
    return state

def output_node(state):
    recommendation = (
        state["recommendation"]
    )
    print()
    print("-" * 40)
    print(
        f"{state['ticker']} | "
        f"{recommendation['action']} | "
        f"{recommendation['quantity']}"
    )
    print("-" * 40)
    return state
    

graph = StateGraph(
        StockAdvisorState
)

graph.add_node(
    "market",
    market_node
)

graph.add_node(
    "history",
    history_node
)

graph.add_node(
    "indicator",
    indicator_node
)

graph.add_node(
    "portfolio",
    portfolio_node
)

graph.add_node(
    "decision",
    decision_node
)

graph.add_node(
    "output",
    output_node
)

graph.set_entry_point(
    "market"
)

graph.add_edge(
    "market",
    "history"
)

graph.add_edge(
    "history",
    "indicator"
)

graph.add_edge(
    "indicator",
    "portfolio"
)

graph.add_edge(
    "portfolio",
    "decision"
)

graph.add_edge(
    "decision",
    "output"
)

workflow = graph.compile()

initial_state = {

    "ticker": "ABCAPITAL.NS",

    "quantity": 27,

    "current_price": 421.75
}

workflow.invoke(
    initial_state
)
    

    



    


