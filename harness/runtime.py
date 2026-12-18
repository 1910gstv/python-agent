from harness.policy_engine import PolicyEngine
from harness.strands_middleware import ToolCallProbe

class HarnessRuntime:

    def __init__(self, agent):
        self.agent = agent
        self.policy_engine = PolicyEngine()
        ToolCallProbe(self.policy_engine).install(agent)

    def run(self, task):

        print("[Runtime] Iniciando execução...")

        result = self.agent(task)

        print("[Runtime] Execução finalizada.")

        return result