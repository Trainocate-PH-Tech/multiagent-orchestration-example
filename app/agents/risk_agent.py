from app.agents.base import BaseAgent


class RiskAgent(BaseAgent):

    def run(self, exposure: dict, market: dict, instruction: str = None):
        """
        Risk analysis agent.

        Responsibilities:
        - Decide whether to compute risk
        - Call risk model tool
        - Generate explanation + recommendations
        """

        print("\n[RiskAgent] Starting analysis")

        # --- Step 1: LLM decides behavior ---
        decision_prompt = f"""
        You are a Financial Risk Analysis Agent.

        Your job:
        - Decide whether to compute risk
        - Decide if recommendations are needed

        Context:
        - exposure: {exposure}
        - market: {market}
        - instruction: {instruction}

        Respond in JSON:
        {{
            "compute_risk": true/false,
            "generate_recommendation": true/false
        }}
        """

        # --- Step 3: Tool usage ---

        # --- Step 4: Generate explanation ---

        # --- Step 5: Generate recommendations ---

        result = {
            "risk": risk_result,
            "explanation": explanation,
            "recommendations": recommendations
        }

        print(f"[RiskAgent Result]: {result}")

        return result
