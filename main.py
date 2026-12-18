from agent.agent import create_agent
from harness.runtime import HarnessRuntime

from harness.tool_registry import ToolRegistry
from tools.catalog import ler_catalogo
from tools.orders import calcular_pedido

agent = create_agent()

runtime = HarnessRuntime(agent)

while True:
    task = input("\nCliente: ")
    if task.lower() == "sair":
        print("Saindo...")
        break
    result = runtime.run(task)

"""registry = ToolRegistry()

registry.register(ler_catalogo)
registry.register(calcular_pedido)

print(registry.list_tools())

tool = registry.get("ler_catalogo")

print(tool())"""