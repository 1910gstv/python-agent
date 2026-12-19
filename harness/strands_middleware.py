import json
import time
from collections.abc import AsyncGenerator

from strands import Agent
from strands.middleware import (ExecuteToolContext, ExecuteToolStage, MiddlewareNext, ToolResultEvent, TypedEvent)

from harness.policy_engine import PolicyDecision, PolicyEngine
from harness.tool_executor import ToolExecutor
from harness.execution_logger import ExecutionLogger

class HarnessToolMiddleware:
    def __init__(self, policy_engine: PolicyEngine, tool_executor: ToolExecutor, execution_logger: ExecutionLogger) -> None:
        self.policy_engine = policy_engine
        self.tool_executor = tool_executor
        self.execution_logger = execution_logger

    def install(self, agent: Agent) -> None:
        agent.add_middleware(ExecuteToolStage, self.execute_tool)

    async def execute_tool(self, context: ExecuteToolContext, next_fn: MiddlewareNext[ExecuteToolContext, TypedEvent]) -> AsyncGenerator[TypedEvent, None]:
        tool_name = context.tool_use["name"]
        arguments = context.tool_use["input"]
        decision = self.policy_engine.authorize(tool_name)

        print(f"[Harness] {tool_name}: {decision.value}")

        if decision is PolicyDecision.DENY:
            self.execution_logger.log(
                tool_name=tool_name,
                decision=decision.value,
                arguments=arguments,
                error="A ferramenta foi bloqueada pela política do Harness.",
            )
            yield ToolResultEvent(
                {
                    "toolUseId": context.tool_use["toolUseId"],
                    "status": "error",
                    "content": [{"text": "A ferramenta foi bloqueada pela política do Harness."}]
                }
            )
            return

        if decision is PolicyDecision.REQUIRE_APPROVAL:
            self.execution_logger.log(
                tool_name=tool_name,
                decision=decision.value,
                arguments=arguments,
                approval=None,
            )
            approval = context.interrupt(
                "harness_tool_approval",
                reason=f"Confirmar a execução de '{tool_name}'?"
            )

            approved = (
                isinstance(approval.response, str)
                and approval.response.strip().lower() == "sim"
            )

            if not approved:
                self.execution_logger.log(
                    tool_name=tool_name,
                    decision=decision.value,
                    arguments=arguments,
                    approval=False,
                    error="A execução foi recusada.",
                )
                yield ToolResultEvent(
                    {
                        "toolUseId": context.tool_use["toolUseId"],
                        "status": "error",
                        "content": [{"text": "A execução foi recusada."}]
                    }
                )
                return
        started_at = time.perf_counter()

        try:
            result = self.tool_executor.execute(tool_name, arguments)
            duration_ms = round((time.perf_counter() - started_at) * 1000)
            self.execution_logger.log(
                tool_name=tool_name,
                decision=decision.value,
                arguments=arguments,
                approval=True
                if decision is PolicyDecision.REQUIRE_APPROVAL
                else None,
                duration_ms=duration_ms,
                result=result,
            )
        except Exception as exc:
            duration_ms = round((time.perf_counter() - started_at) * 1000)
            self.execution_logger.log(
                tool_name=tool_name,
                decision=decision.value,
                arguments=arguments,
                approval=True
                if decision is PolicyDecision.REQUIRE_APPROVAL
                else None,
                duration_ms=duration_ms,
                error=str(exc),
            )
            yield ToolResultEvent(
                {
                    "toolUseId": context.tool_use["toolUseId"],
                    "status": "error",
                    "content": [{"text": f"Erro ao executar a ferramenta: {exc}"}],
                }
            )
            return

        yield ToolResultEvent(
            {
                "toolUseId": context.tool_use["toolUseId"],
                "status": "success",
                "content": [{"text": json.dumps(result, ensure_ascii=False)}],
            }
        )
        