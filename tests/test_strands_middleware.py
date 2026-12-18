import asyncio
from types import SimpleNamespace

from strands.middleware import ToolResultEvent

from harness.policy_engine import PolicyEngine
from harness.strands_middleware import ToolCallProbe


def run_middleware(middleware, context, next_fn):
    async def consume():
        return [
            event
            async for event in middleware.trace_tool_call(context, next_fn)
        ]

    return asyncio.run(consume())


def test_denied_tool_does_not_continue_to_strands():
    middleware = ToolCallProbe(PolicyEngine())
    context = SimpleNamespace(
        tool_use={"name": "excluir_pedido", "toolUseId": "test-call"}
    )
    next_called = False

    async def next_fn(_context):
        nonlocal next_called
        next_called = True
        yield ToolResultEvent(
            {
                "toolUseId": "test-call",
                "status": "success",
                "content": [{"text": "executado"}],
            }
        )

    events = run_middleware(middleware, context, next_fn)

    assert next_called is False
    assert len(events) == 1
    assert events[0].tool_result["status"] == "error"


def test_allowed_tool_continues_to_strands():
    middleware = ToolCallProbe(PolicyEngine())
    context = SimpleNamespace(
        tool_use={"name": "ler_catalogo", "toolUseId": "test-call"}
    )
    expected_event = ToolResultEvent(
        {
            "toolUseId": "test-call",
            "status": "success",
            "content": [{"text": "catálogo"}],
        }
    )
    next_called = False

    async def next_fn(received_context):
        nonlocal next_called
        next_called = True
        assert received_context is context
        yield expected_event

    events = run_middleware(middleware, context, next_fn)

    assert next_called is True
    assert events[0] is expected_event