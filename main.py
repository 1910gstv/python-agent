import json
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
    run_id = runtime.execution_logger.run_id
    current_events = [
        event
        for event in runtime.execution_logger.get_events()
        if event["run_id"] == run_id
    ]

    for event in current_events:
        print("[Execution Log]", json.dumps(event, ensure_ascii=False))

"""registry = ToolRegistry()

registry.register(ler_catalogo)
registry.register(calcular_pedido)

print(registry.list_tools())

tool = registry.get("ler_catalogo")

print(tool())"""