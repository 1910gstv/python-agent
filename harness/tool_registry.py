class ToolRegistry:

    def __init__(self):
        self._tools = {}

    def register(self, tool):
        name = tool.__name__

        if name in self._tools:
            raise ValueError(f"Ferramenta já registrada: {name}")

        self._tools[name] = tool

    def get(self, name):
        if name not in self._tools:
            raise ValueError(f"Ferramenta não encontrada: {name}")
        return self._tools[name]

    def list_tools(self):
        return list(self._tools.keys())