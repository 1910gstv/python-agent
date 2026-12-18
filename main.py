from agent.agent import create_agent
from harness.runtime import HarnessRuntime

from harness.tool_registry import ToolRegistry
from harness.policy_engine import PolicyEngine

from tools.catalog import ler_catalogo
from tools.orders import calcular_pedido

agent = create_agent()

registry = ToolRegistry()
registry.register(ler_catalogo)
registry.register(calcular_pedido)

runtime = HarnessRuntime(agent, registry, PolicyEngine())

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