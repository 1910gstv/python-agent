from harness.policy_engine import PolicyEngine
from harness.strands_middleware import HarnessToolMiddleware
from harness.tool_executor import ToolExecutor
from harness.tool_registry import ToolRegistry


class HarnessRuntime:

    def __init__(self, agent, registry: ToolRegistry, policy_engine: PolicyEngine):
        self.agent = agent
        self.policy_engine = policy_engine
        self.tool_executor = ToolExecutor(registry)

        HarnessToolMiddleware(
            self.policy_engine,
            self.tool_executor
        ).install(agent)

    def run(self, task):

        print("[Runtime] Iniciando execução...")

        result = self.agent(task)

        print("[Runtime] Execução finalizada.")

        return result