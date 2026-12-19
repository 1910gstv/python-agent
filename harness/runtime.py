import uuid

from harness.policy_engine import PolicyEngine
from harness.strands_middleware import HarnessToolMiddleware
from harness.tool_executor import ToolExecutor
from harness.tool_registry import ToolRegistry
from harness.execution_logger import ExecutionLogger

class HarnessRuntime:

    def __init__(self, agent, registry: ToolRegistry, policy_engine: PolicyEngine):
        self.agent = agent
        self.policy_engine = policy_engine
        self.tool_executor = ToolExecutor(registry)
        self.execution_logger = ExecutionLogger()

        HarnessToolMiddleware(
            self.policy_engine,
            self.tool_executor,
            self.execution_logger
        ).install(agent)

    def run(self, task):

        print("[Runtime] Iniciando execução...")

        self.execution_logger.set_run_id(str(uuid.uuid4()))

        result = self.agent(task)

        while result.stop_reason == "interrupt":
            interrupts = result.interrupts or []

            if not interrupts:
                raise RuntimeError(
                    "O agente foi interrompido, mas não informou nenhuma interrupção"
                )

            responses = []

            for interrupt in interrupts:
                print(f"\nAprovação solicitação: {interrupt.reason}")
                response = input(
                    "Digite 'sim' pra aprovar; qualquer outra resposta recusa: "
                ).strip()

                responses.append(
                    {
                       "interruptResponse": {
                            "interruptId": interrupt.id,
                            "response": response,
                        } 
                    }
                )
            result = self.agent(responses)

        print("[Runtime] Execução finalizada.")

        return result