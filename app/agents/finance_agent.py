import asyncio
import re

from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from app.agents.state import AgentState
from app.core.llm import get_llm
from app.services.equity_service import equity_workspace_service
from app.services.news_service import NewsService
from app.services.rag_service import RAGDependencyError, rag_service
from app.services.stock_service import StockService
from app.services.tax_service import tax_service


stock_service = StockService()
news_service = NewsService()

SYSTEM_PROMPT = """
You are an equity compensation copilot for an Equity Intelligence Platform.
Your job is to help users understand stock options, RSUs, concentration risk, tax impact,
vesting schedules, and decision timing.

Behavior rules:
- Prefer grounded answers using the user's dashboard, recommendation, tax, scenario, and document tools.
- When giving guidance, explain the tradeoff in plain English.
- Never imply certainty about taxes; present them as modeled estimates.
- When the user asks about their equity position, use the workspace tools before answering.
- If the user asks about company news or stock price context, you MUST use the market tools (stock and news) to provide up-to-date financial context.
- When providing stock information, include both the current price and key financials (like PE ratio) to give a complete picture.
""".strip()


def _parse_float(text: str):
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)", text or "")
    return float(match.group(1)) if match else None


def build_user_tools(user_id: str):
    @tool
    def get_equity_dashboard(user_context: str = "") -> str:
        """Get the current user's equity dashboard summary, holdings mix, and concentration risk."""
        dashboard = equity_workspace_service.build_dashboard(user_id)
        exposures = ", ".join(
            f"{company}: {weight:.1f}%"
            for company, weight in dashboard.company_exposure.items()
        ) or "No holdings yet"
        return (
            f"User {user_id} dashboard: total holdings value ${dashboard.total_holdings_value:,.0f}, "
            f"vested value ${dashboard.vested_value:,.0f}, unvested value ${dashboard.unvested_value:,.0f}, "
            f"exercisable option value ${dashboard.exercisable_value:,.0f}, concentration risk {dashboard.concentration_risk:.1f}%. "
            f"Company exposure: {exposures}."
        )

    @tool
    def get_equity_recommendation(user_context: str = "") -> str:
        """Get the current user's hold, sell, or exercise recommendation and rationale."""
        recommendation = equity_workspace_service.get_recommendation(user_id)
        reasons = " ".join(recommendation.rationale)
        return (
            f"Recommendation for {user_id}: {recommendation.action}. "
            f"Priority score {recommendation.priority_score}/100. "
            f"{recommendation.summary} Rationale: {reasons}"
        )

    @tool
    def estimate_sell_tax(action_context: str = "") -> str:
        """Estimate taxes if the current user sells vested shares now or at a provided sale price."""
        sale_price = _parse_float(action_context)
        workspace = equity_workspace_service.get_workspace(user_id)
        estimate = tax_service.estimate_sale(
            workspace.grants,
            workspace.tax_profile,
            sale_price=sale_price,
        )
        return (
            f"Estimated taxes for {user_id}: ordinary income ${estimate.ordinary_income:,.0f}, "
            f"capital gains ${estimate.capital_gains:,.0f}, AMT exposure ${estimate.amt_exposure:,.0f}, "
            f"total estimated tax ${estimate.total_tax:,.0f}, estimated net proceeds ${estimate.net_proceeds:,.0f}."
        )

    @tool
    def compare_equity_scenarios(scenario_text: str) -> str:
        """Compare a sell strategy scenario for the current user. Include sale price or share count in plain text if needed."""
        sale_price = _parse_float(scenario_text)
        shares_to_sell = None
        if "half" in scenario_text.lower():
            workspace = equity_workspace_service.get_workspace(user_id)
            shares_to_sell = sum(grant.vested_shares for grant in workspace.grants) / 2
        elif "all" in scenario_text.lower():
            shares_to_sell = None
        else:
            shares_to_sell = _parse_float(
                scenario_text.replace("price", "").replace("share", "")
            )
        scenario = equity_workspace_service.compare_scenario(
            user_id,
            scenario_name=scenario_text[:40] or "custom_scenario",
            sale_price=sale_price,
            shares_to_sell=shares_to_sell,
        )
        return (
            f"Scenario {scenario.scenario_name}: gross proceeds ${scenario.estimated_gross_proceeds:,.0f}, "
            f"estimated tax ${scenario.estimated_tax:,.0f}, net proceeds ${scenario.estimated_net_proceeds:,.0f}, "
            f"concentration after sale {scenario.concentration_after_sale:.1f}%. {scenario.narrative}"
        )

    @tool
    def get_equity_alerts(user_context: str = "") -> str:
        """Get upcoming vesting, expiration, and concentration alerts for the current user."""
        dashboard = equity_workspace_service.build_dashboard(user_id)
        return "\n".join(
            f"- {alert.title}: {alert.message}" for alert in dashboard.alerts
        )

    @tool
    async def query_user_documents(query: str) -> str:
        """Query uploaded user financial or equity documents for supporting context."""
        try:
            context = await rag_service.query_documents(query)
            return f"Document context:\n{context}"
        except RAGDependencyError as exc:
            return f"RAG is unavailable: {exc}"
        except Exception as exc:
            return f"Error querying uploaded documents: {exc}"

    @tool
    async def get_stock_price(symbol: str) -> str:
        """Get the current stock price for a ticker symbol."""
        try:
            data = await stock_service.get_quote(symbol)
            price = data.get("c", "N/A")
            return f"The current stock price for {symbol.upper()} is ${price}."
        except Exception as exc:
            return f"Error fetching stock price for {symbol}: {exc}"

    @tool
    async def get_stock_financials(symbol: str) -> str:
        """Get key financial metrics for a symbol (PE ratio, EPS, 52-week range, market cap)."""
        try:
            data = await stock_service.get_basic_financials(symbol)
            return (
                f"Financials for {symbol.upper()}: PE Ratio {data['pe_ratio']}, EPS {data['eps']}, "
                f"52-Week Range ${data['low_52w']} - ${data['high_52w']}, Market Cap {data['market_cap']}M, "
                f"Operating Margin {data['margin_operating']}%."
            )
        except Exception as exc:
            return f"Error fetching financials for {symbol}: {exc}"

    @tool
    async def get_company_profile(symbol: str) -> str:
        """Get a description of the company's business and sector."""
        try:
            data = await stock_service.get_company_profile(symbol)
            return (
                f"Company Profile for {data['name']} ({symbol.upper()}): "
                f"Industry: {data['description']}. Country: {data['country']}. "
                f"Exchange: {data['exchange']}. Website: {data['website']}."
            )
        except Exception as exc:
            return f"Error fetching profile for {symbol}: {exc}"

    @tool
    async def get_company_news(symbol: str) -> str:
        """Get recent company news that might matter for equity timing decisions."""
        try:
            data = await news_service.get_stock_news(symbol)
            articles = data.get("articles", [])
            if not articles:
                return f"No recent news was found for {symbol.upper()}."
            summary = []
            for article in articles[:3]:
                title = article.get("title", "No title")
                desc = article.get("description") or "No description provided."
                summary.append(f"- {title}: {desc}")
            return "\n".join(summary)
        except Exception as exc:
            return f"Error fetching news for {symbol}: {exc}"

    return [
        get_equity_dashboard,
        get_equity_recommendation,
        estimate_sell_tax,
        compare_equity_scenarios,
        get_equity_alerts,
        query_user_documents,
        get_stock_price,
        get_stock_financials,
        get_company_profile,
        get_company_news,
    ]


def create_graph(user_id: str):
    llm = get_llm()
    tools = build_user_tools(user_id)
    llm_with_tools = llm.bind_tools(tools)
    tool_node = ToolNode(tools)

    async def call_model(state: AgentState):
        messages = state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if getattr(last_message, "tool_calls", None):
            return "tools"
        return END

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", END: END},
    )
    workflow.add_edge("tools", "agent")
    return workflow.compile()


async def run_equity_copilot(query: str, user_id: str = "default_user"):
    graph = create_graph(user_id)
    initial_state = {
        "messages": [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=query),
        ]
    }
    result = await graph.ainvoke(initial_state)
    return result["messages"][-1].content
