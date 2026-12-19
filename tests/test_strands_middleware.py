import asyncio
import json
from types import SimpleNamespace

from strands.middleware import ExecuteToolStage, ToolResultEvent

from harness.policy_engine import PolicyEngine
from harness.strands_middleware import HarnessToolMiddleware
from harness.tool_executor import ToolExecutor
from harness.tool_registry import ToolRegistry
from harness.execution_logger import ExecutionLogger

def run_middleware(middleware, context, next_fn):
    async def consume():
        return [
            event
            async for event in middleware.execute_tool(context, next_fn)
        ]

    return asyncio.run(consume())


def test_install_registers_execute_tool_handler():
    class AgentStub:
        def add_middleware(self, stage, handler):
            self.stage = stage
            self.handler = handler

    agent = AgentStub()
    middleware = HarnessToolMiddleware(PolicyEngine(), ToolExecutor(ToolRegistry()), ExecutionLogger())

    middleware.install(agent)

    assert agent.stage is ExecuteToolStage
    assert agent.handler == middleware.execute_tool


def test_allowed_tool_executes_through_harness_executor():
    calls = []
    expected_result = [{"produto": "Café de teste"}]
    logger = ExecutionLogger()

    def ler_catalogo():
        calls.append("executou")
        return expected_result

    registry = ToolRegistry()
    registry.register(ler_catalogo)
    middleware = HarnessToolMiddleware(
        PolicyEngine(),
        ToolExecutor(registry),
        logger,
    )
    context = SimpleNamespace(
        tool_use={
            "name": "ler_catalogo",
            "toolUseId": "test-call",
            "input": {},
        }
    )
    next_called = False

    async def next_fn(_context):
        nonlocal next_called
        next_called = True
        yield ToolResultEvent(
            {
                "toolUseId": "test-call",
                "status": "success",
                "content": [{"text": "execução direta do Strands"}],
            }
        )

    events = run_middleware(middleware, context, next_fn)

    assert calls == ["executou"]
    assert next_called is False
    assert len(events) == 1
    assert events[0].tool_result["status"] == "success"
    assert json.loads(events[0].tool_result["content"][0]["text"]) == expected_result
    logged_events = logger.get_events()
    assert len(logged_events) == 1
    assert logged_events[0]["tool_name"] == "ler_catalogo"
    assert logged_events[0]["decision"] == "allow"
    assert logged_events[0]["duration_ms"] is not None
    assert logged_events[0]["result"] == expected_result
    assert logged_events[0]["error"] is None


def test_denied_tool_is_not_executed():
    logger = ExecutionLogger()
    middleware = HarnessToolMiddleware(
        PolicyEngine(),
        ToolExecutor(ToolRegistry()),
        logger,
    )
    context = SimpleNamespace(
        tool_use={
            "name": "excluir_pedido",
            "toolUseId": "test-call",
            "input": {},
        }
    )
    next_called = False

    async def next_fn(_context):
        nonlocal next_called
        next_called = True
        yield ToolResultEvent(
            {
                "toolUseId": "test-call",
                "status": "success",
                "content": [{"text": "não deveria executar"}],
            }
        )

    events = run_middleware(middleware, context, next_fn)

    assert next_called is False
    assert len(events) == 1
    assert events[0].tool_result["status"] == "error"
    assert "bloqueada" in events[0].tool_result["content"][0]["text"]
    logged_events = logger.get_events()
    assert len(logged_events) == 1
    assert logged_events[0]["tool_name"] == "excluir_pedido"
    assert logged_events[0]["decision"] == "deny"
    assert logged_events[0]["error"] is not None


def test_approval_response_sim_executes_tool():
    calls = []
    logger = ExecutionLogger()

    def realizar_pagamento():
        calls.append("executou")
        return {"resultado": "ok"}

    registry = ToolRegistry()
    registry.register(realizar_pagamento)
    middleware = HarnessToolMiddleware(
        PolicyEngine(),
        ToolExecutor(registry),
        logger,
    )

    context = SimpleNamespace(
        tool_use={
            "name": "realizar_pagamento",
            "toolUseId": "approval-test",
            "input": {},
        },
        interrupt=lambda name, reason=None: SimpleNamespace(response="sim"),
    )

    async def next_fn(_context):
        raise AssertionError("A ferramenta não deve ser executada pelo Strands.")
        yield

    events = run_middleware(middleware, context, next_fn)

    assert calls == ["executou"]
    assert events[0].tool_result["status"] == "success"
    assert json.loads(events[0].tool_result["content"][0]["text"]) == {
        "resultado": "ok"
    }
    logged_events = logger.get_events()
    assert len(logged_events) == 2
    assert logged_events[0]["approval"] is None
    assert logged_events[1]["approval"] is True
    assert logged_events[1]["result"] == {"resultado": "ok"}


def test_approval_response_other_than_sim_does_not_execute_tool():
    calls = []
    logger = ExecutionLogger()

    def realizar_pagamento():
        calls.append("executou")
        return {"resultado": "ok"}

    registry = ToolRegistry()
    registry.register(realizar_pagamento)
    middleware = HarnessToolMiddleware(
        PolicyEngine(),
        ToolExecutor(registry),
        logger,
    )

    context = SimpleNamespace(
        tool_use={
            "name": "realizar_pagamento",
            "toolUseId": "approval-test",
            "input": {},
        },
        interrupt=lambda name, reason=None: SimpleNamespace(response="não"),
    )

    async def next_fn(_context):
        raise AssertionError("A ferramenta não deve ser executada pelo Strands.")
        yield

    events = run_middleware(middleware, context, next_fn)

    assert calls == []
    assert events[0].tool_result["status"] == "error"
    assert "recusada" in events[0].tool_result["content"][0]["text"]
    logged_events = logger.get_events()
    assert len(logged_events) == 2
    assert logged_events[0]["approval"] is None
    assert logged_events[1]["approval"] is False
    assert "recusada" in logged_events[1]["error"]


def test_tool_execution_error_is_logged():
    def ler_catalogo():
        raise RuntimeError("falha simulada")

    registry = ToolRegistry()
    registry.register(ler_catalogo)
    logger = ExecutionLogger()
    middleware = HarnessToolMiddleware(
        PolicyEngine(),
        ToolExecutor(registry),
        logger,
    )
    context = SimpleNamespace(
        tool_use={
            "name": "ler_catalogo",
            "toolUseId": "error-test",
            "input": {},
        }
    )

    async def next_fn(_context):
        raise AssertionError("A ferramenta não deve ser executada pelo Strands.")
        yield

    events = run_middleware(middleware, context, next_fn)

    assert events[0].tool_result["status"] == "error"
    logged_events = logger.get_events()
    assert len(logged_events) == 1
    assert logged_events[0]["duration_ms"] is not None
    assert logged_events[0]["error"] == "falha simulada"