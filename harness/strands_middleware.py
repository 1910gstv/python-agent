from collections.abc import AsyncGenerator

from strands import Agent
from strands.middleware import (ExecuteToolContext, ExecuteToolStage, MiddlewareNext, ToolResultEvent, TypedEvent)

from harness.policy_engine import PolicyDecision, PolicyEngine

class ToolCallProbe:
    def __init__(self, policy_engine: PolicyEngine) -> None:
        self.policy_engine = policy_engine

    def install(self, agent: Agent) -> None:
        agent.add_middleware(ExecuteToolStage, self.trace_tool_call)

    async def trace_tool_call(self, context: ExecuteToolContext, next_fn: MiddlewareNext[ExecuteToolContext, TypedEvent]) -> AsyncGenerator[TypedEvent, None]:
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

        async for event in next_fn(context):
            yield event

        