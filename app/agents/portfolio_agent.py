from app.agents.base import BaseAgent


class PortfolioAgent(BaseAgent):

    def run(self, user_id: str, instruction: str = None):
        """
        Portfolio analysis agent.

        Responsibilities:
        - Decide whether to fetch portfolio data
        - Compute exposure
        - Optionally adjust analysis depth based on instruction
        """

        print("\n[PortfolioAgent] Starting analysis")

        # --- Step 1: Ask LLM what to do (non-deterministic decision) ---
        decision_prompt = f"""
        You are a Portfolio Analysis Agent.

        Your job:
        - Decide what steps to take
        - You may:
            1. Fetch portfolio data
            2. Compute sector exposure
            3. Provide deeper breakdown

        Context:
        - user_id: {user_id}
        - instruction: {instruction}

        Respond in JSON:
        {{
            "fetch_portfolio": true/false,
            "compute_exposure": true/false,
            "detailed_breakdown": true/false
        }}
        """

        decision = self.llm.invoke(decision_prompt)

        print(f"[PortfolioAgent Decision RAW]: {decision}")

        # --- Step 2: Parse decision (simple fallback if parsing fails) ---

        # --- Step 3: Tool usage (non-deterministic path) ---

        # --- Step 4: Compute exposure ---

        # --- Step 5: Optional deeper breakdown ---

        result = {
            "portfolio": portfolio,
            "exposure": exposure,
            "breakdown": breakdown
        }

        print(f"[PortfolioAgent Result]: {result}")

        return result

    # ----------------------------------------
    # Internal logic (not tools)
    # ----------------------------------------

    def compute_exposure(self, portfolio):
        """
        Compute sector exposure as percentage weights
        """

        total_value = sum(p["value"] for p in portfolio)

        exposure = {}

        for p in portfolio:
            sector = p["sector"]
            weight = p["value"] / total_value

            exposure[sector] = exposure.get(sector, 0) + weight

        return exposure

    def compute_detailed_breakdown(self, portfolio):
        """
        More granular breakdown (for demo richness)
        """

        breakdown = {}

        for p in portfolio:
            sector = p["sector"]

            if sector not in breakdown:
                breakdown[sector] = {
                    "assets": [],
                    "total_value": 0
                }

            breakdown[sector]["assets"].append({
                "asset": p["asset"],
                "value": p["value"]
            })

            breakdown[sector]["total_value"] += p["value"]

        return breakdown
