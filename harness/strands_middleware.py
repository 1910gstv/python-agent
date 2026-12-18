import json
from collections.abc import AsyncGenerator

from strands import Agent
from strands.middleware import (ExecuteToolContext, ExecuteToolStage, MiddlewareNext, ToolResultEvent, TypedEvent)

from harness.policy_engine import PolicyDecision, PolicyEngine
from harness.tool_executor import ToolExecutor

class HarnessToolMiddleware:
    def __init__(self, policy_engine: PolicyEngine, tool_executor: ToolExecutor) -> None:
        self.policy_engine = policy_engine
        self.tool_executor = tool_executor

    def install(self, agent: Agent) -> None:
        agent.add_middleware(ExecuteToolStage, self.execute_tool)

    async def execute_tool(self, context: ExecuteToolContext, next_fn: MiddlewareNext[ExecuteToolContext, TypedEvent]) -> AsyncGenerator[TypedEvent, None]:
        tool_name = context.tool_use["name"]
        decision = self.policy_engine.authorize(tool_name)

        print(f"[Harness] {tool_name}: {decision.value}")

        if decision is not PolicyDecision.ALLOW:
            if decision is PolicyDecision.REQUIRE_APPROVAL:
                message = "A ferramenta exige aprovação; esse fluxo ainda não está disponível"
            else:
                message = "A ferramenta foi bloqueada pela política do Harness."

            yield ToolResultEvent({
                "toolUseId": context.tool_use["toolUseId"],
                "status": "error",
                "content": [{"text": message}]
            })

            return
        result = self.tool_executor.execute(
            tool_name,
            context.tool_use["input"]
        )

        yield ToolResultEvent(
            {
                "toolUseId": context.tool_use["toolUseId"],
                "status": "success",
                "content": [{"text": json.dumps(result, ensure_ascii=False)}]
            }
        )

        