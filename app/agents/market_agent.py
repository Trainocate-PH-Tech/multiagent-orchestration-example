from app.agents.base import BaseAgent


class MarketAgent(BaseAgent):

    def run(self, exposure: dict, instruction: str = None):
        """
        Market analysis agent.

        Responsibilities:
        - Decide whether to fetch market data
        - Optionally apply scenario (e.g., tech crash)
        - Return market context for downstream risk analysis
        """

        print("\n[MarketAgent] Starting analysis")

        sectors = list(exposure.keys())

        # --- Step 1: LLM decides behavior ---
        decision_prompt = f"""
        You are a Market Analysis Agent.

        Your job:
        - Decide whether to fetch market data
        - Optionally simulate a scenario

        Available scenarios:
        - tech_crash
        - energy_boom
        - none

        Context:
        - sectors: {sectors}
        - instruction: {instruction}

        Respond in JSON:
        {{
            "fetch_market": true/false,
            "scenario": "tech_crash" | "energy_boom" | null
        }}
        """

        decision = self.llm.invoke(decision_prompt)

        print(f"[MarketAgent Decision RAW]: {decision}")

        # --- Step 2: Parse decision ---

        # --- Step 3: Tool usage ---

        return market_data
