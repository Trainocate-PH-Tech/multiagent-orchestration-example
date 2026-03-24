class OrchestratorAgent:

    def __init__(self, llm, portfolio_agent, market_agent, risk_agent, mode="deterministic"):
        self.llm = llm
        self.portfolio_agent = portfolio_agent
        self.market_agent = market_agent
        self.risk_agent = risk_agent
        self.mode = mode  # "deterministic" | "agentic"

    def run(self, user_id: str, instruction: str = None):

        print(f"\n[Orchestrator] Mode: {self.mode}")

        if not self._is_relevant(instruction):
            return {
                "message": "I'm here to help with portfolio and financial risk analysis. Please provide a relevant request."
            }

        if self.mode == "deterministic":
            return self._run_deterministic(user_id, instruction)

        elif self.mode == "agentic":
            return self._run_agentic(user_id, instruction)

        else:
            raise ValueError(f"Unknown mode: {self.mode}")

    # --------------------------------------------------
    # Deterministic Pipeline (Baseline)
    # --------------------------------------------------

    def _run_deterministic(self, user_id, instruction):

        print("[Orchestrator] Running deterministic workflow")

        portfolio_data = self.portfolio_agent.run(
            user_id=user_id,
            instruction=instruction
        )

        market_data = self.market_agent.run(
            exposure=portfolio_data.get("exposure", {}),
            instruction=instruction
        )

        risk_data = self.risk_agent.run(
            exposure=portfolio_data.get("exposure", {}),
            market=market_data,
            instruction=instruction
        )

        result = {
            "portfolio": portfolio_data,
            "market": market_data,
            "risk": risk_data
        }

        print("\n[Orchestrator] Deterministic result ready")

        return result

    # --------------------------------------------------
    # Agentic Planner (LLM-driven)
    # --------------------------------------------------

    def _run_agentic(self, user_id, instruction):

        print("[Orchestrator] Running agentic workflow")

        # --- Step 1: Plan ---
        plan_prompt = f"""
        You are an Orchestrator Agent for financial risk analysis.

        Decide which agents to call and in what order.

        Available agents:
        - portfolio (gets portfolio + exposure)
        - market (gets market conditions)
        - risk (computes risk + recommendations)

        Rules:
        - market requires exposure
        - risk requires exposure + market

        Context:
        - user_id: {user_id}
        - instruction: {instruction}

        Respond in JSON list format:
        [
            {{"agent": "portfolio"}},
            {{"agent": "market"}},
            {{"agent": "risk"}}
        ]
        """

        # TODO: Implement agentic plan

    def _is_relevant(self, instruction: str) -> bool:

        prompt = f"""
        Determine if the following user input is related to financial portfolio or risk analysis.

        Input:
        "{instruction}"

        Respond ONLY with:
        YES or NO
        """

        response = self.llm.invoke(prompt).strip().upper()

        print(f"[Orchestrator Relevance]: {response}")

        return "YES" in response
