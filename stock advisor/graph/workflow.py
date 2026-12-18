from typing import TypedDict
from services.market_service import MarketService
from services.history_service import HistoryService
from services.indicator_service import IndicatorService
from services.portfolio_service import PortfolioService
from services.decision_service import DecisionService
from langgraph.graph import StateGraph
from agents.llm_agent import LLMReasoningAgent
from langgraph.graph import END

class StockAdvisorState(TypedDict):
    ticker: str
    quantity: int
    current_price: float
    history_data: list
    indicator_summary: dict
    portfolio_summary: dict
    recommendation: dict
    llm_reasoning: str

def llm_reasoning_node(state):

    print("Generating LLM reasoning...")

    agent = LLMReasoningAgent()

    reasoning = agent.generate_reasoning(
        ticker=state["ticker"],
        indicator_summary=state["indicator_summary"],
        portfolio_summary=state["portfolio_summary"],
        recommendation=state["recommendation"]
    )

    return {
        "llm_reasoning": reasoning
    }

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
    recommendation = state["recommendation"]

    ticker = state["ticker"]
    action = recommendation["action"]
    quantity = recommendation["quantity"]

    # Prevent a zero-quantity BUY/SELL signal
    if quantity == 0:
        action = "HOLD"

    print("\n=== Stock Recommendation ===")

    print(f"{ticker} | {action} | {quantity}")

    print("\n=== LLM Analysis ===")

    print(state.get(
        "llm_reasoning",
        "Analysis unavailable"
    ))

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

graph.add_node(
    "llm_reasoning",
    llm_reasoning_node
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
    "llm_reasoning"
)

graph.add_edge(
    "llm_reasoning",
    "output"
)

graph.add_edge("output", END)

workflow = graph.compile()

initial_state = {

    "ticker": "ABCAPITAL.NS",

    "quantity": 27,

    "current_price": 421.75
}

workflow.invoke(
    initial_state
)
    

    



    


