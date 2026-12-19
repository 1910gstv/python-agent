from types import SimpleNamespace

import pytest

from harness.policy_engine import PolicyEngine
from harness.runtime import HarnessRuntime
from harness.tool_registry import ToolRegistry


class FakeAgent:
    def __init__(self, results):
        self.results = iter(results)
        self.prompts = []
        self.middlewares = []

    def add_middleware(self, stage, handler):
        self.middlewares.append((stage, handler))

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return next(self.results)


def test_runtime_resumes_agent_with_interrupt_response(monkeypatch):
    interrupted = SimpleNamespace(
        stop_reason="interrupt",
        interrupts=[
            SimpleNamespace(
                id="interrupt-123",
                reason="Confirmar a execução da ferramenta.",
            )
        ],
    )
    completed = SimpleNamespace(
        stop_reason="end_turn",
        interrupts=None,
    )
    agent = FakeAgent([interrupted, completed])
    runtime = HarnessRuntime(agent, ToolRegistry(), PolicyEngine())

    monkeypatch.setattr("builtins.input", lambda _prompt: "sim")

    result = runtime.run("Faça a ação")

    assert result is completed
    assert agent.prompts == [
        "Faça a ação",
        [
            {
                "interruptResponse": {
                    "interruptId": "interrupt-123",
                    "response": "sim",
                }
            }
        ],
    ]


def test_runtime_rejects_interrupt_without_details():
    interrupted = SimpleNamespace(stop_reason="interrupt", interrupts=[])
    agent = FakeAgent([interrupted])
    runtime = HarnessRuntime(agent, ToolRegistry(), PolicyEngine())

    with pytest.raises(RuntimeError, match="não informou nenhuma interrupção"):
        runtime.run("Faça a ação")
        
def test_runtime_creates_a_run_id(monkeypatch):
    agent = FakeAgent(
        [
            SimpleNamespace(
                stop_reason="end_turn",
                interrupts=None,
            )
        ]
    )
    runtime = HarnessRuntime(agent, ToolRegistry(), PolicyEngine())

    runtime.run("Consulte o catálogo")

    assert runtime.execution_logger.run_id is not None


def test_runtime_passes_the_same_logger_to_middleware():
    agent = FakeAgent(
        [
            SimpleNamespace(
                stop_reason="end_turn",
                interrupts=None,
            )
        ]
    )
    runtime = HarnessRuntime(agent, ToolRegistry(), PolicyEngine())

    middleware = agent.middlewares[0][1].__self__

    assert middleware.execution_logger is runtime.execution_logger