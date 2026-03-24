from app.tools.postgres_tool import GetPortfolioTool

tool = GetPortfolioTool()

result = tool.run(user_id="user_1")

print(result)
