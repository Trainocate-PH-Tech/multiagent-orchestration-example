from app.tools.market_tool import MarketDataTool

tool = MarketDataTool()

print(tool.run(["tech", "energy"]))
