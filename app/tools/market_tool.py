import random
from app.tools.base import BaseTool

class MarketDataTool(BaseTool):
    name = "get_market_data"

    def run(self, sectors: list, scenario: str = None):
        """
        Simulates fetching market data for given sectors.

        Args:
            sectors (list): sectors to fetch data for
            scenario (str, optional): allows controlled demo scenarios
        """

        print(f"[MarketDataTool] Fetching market data for sectors={sectors}, scenario={scenario}")

        market_data = {}

        for sector in sectors:

            # --- Scenario Overrides (for deterministic demos) ---
            if scenario == "tech_crash" and sector == "tech":
                market_data[sector] = {
                    "volatility": 0.95,
                    "trend": "down",
                    "shock": "crash"
                }
                continue

            if scenario == "energy_boom" and sector == "energy":
                market_data[sector] = {
                    "volatility": 0.4,
                    "trend": "up",
                    "shock": "boom"
                }
                continue

            # --- Default Random Behavior (non-deterministic) ---
            volatility = round(random.uniform(0.2, 0.9), 2)

            trend = random.choices(
                ["up", "down", "stable"],
                weights=[0.4, 0.4, 0.2]
            )[0]

            market_data[sector] = {
                "volatility": volatility,
                "trend": trend,
                "shock": None
            }

        return market_data
