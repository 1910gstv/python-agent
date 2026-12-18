class ToolExecutor:

    def __init__(self, registry):
        self.registry = registry

    def execute(self, tool_name: str, arguments: dict):
        tool = self.registry.get(tool_name)
        result = tool(**arguments)
        return result
    