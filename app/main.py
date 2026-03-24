from app.agents.orchestrator import OrchestratorAgent
from app.agents.portfolio_agent import PortfolioAgent
from app.agents.market_agent import MarketAgent
from app.agents.risk_agent import RiskAgent
from app.tools.registry import ToolRegistry
from app.llm.client import LLMClient


def main():
    llm = LLMClient()

    tools = ToolRegistry().get_tools()

    portfolio_agent = PortfolioAgent(llm, tools)
    market_agent = MarketAgent(llm, tools)
    risk_agent = RiskAgent(llm, tools)

    orchestrator = OrchestratorAgent(
        llm,
        portfolio_agent,
        market_agent,
        risk_agent,
        mode="agentic"
    )

    print("Multi-Agent Financial Risk System")
    print("Type 'exit' to quit\n")

    history = []

    while True:
        user_input = input("🧑 User: ")

        if user_input.lower() in ["exit", "quit"]:
            break

        history.append({ "role": "user", "content": user_input })

        result = orchestrator.run(
            user_id="user_1",
            instruction=history
        )

        print("\n🤖 System Response:")
        print(result)
        print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    main()
