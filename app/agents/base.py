class BaseAgent:
    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}

    def call_tool(self, tool_name, **kwargs):
        print(f"[TOOL CALL] {tool_name} with {kwargs}")
        return self.tools[tool_name].run(**kwargs)
