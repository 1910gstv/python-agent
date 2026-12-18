from harness.tool_registry import ToolRegistry
from harness.tool_executor import ToolExecutor

from tools.orders import calcular_pedido

def test_executor_should_execute_registered_tool():
    registry = ToolRegistry()
    registry.register(calcular_pedido)

    executor = ToolExecutor(registry)

    result = executor.execute(
        "calcular_pedido",
        {
            "itens": [
                {
                    "produto": "Café Expresso",
                    "preco_brl": 8.00,
                    "quantidade": 2
                }
            ]
        }
    )

    assert result["total_brl"] == 16.00