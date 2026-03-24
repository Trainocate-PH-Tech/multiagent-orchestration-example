from app.tools.postgres_tool import GetPortfolioTool
from app.tools.market_tool import MarketDataTool
from app.tools.risk_model_tool import RiskModelTool


class ToolRegistry:

    def get_tools(self):
        return [
            GetPortfolioTool(),
            MarketDataTool(),
            RiskModelTool()
        ]
