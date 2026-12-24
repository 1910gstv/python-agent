import uuid

from harness.policy_engine import PolicyEngine
from harness.strands_middleware import HarnessToolMiddleware
from harness.tool_executor import ToolExecutor
from harness.tool_registry import ToolRegistry
from harness.execution_logger import ExecutionLogger

class HarnessRuntime:

    def __init__(self, agent, registry: ToolRegistry, policy_engine: PolicyEngine):
        agent_tools = set(agent.tool_names)
        registry_tools = set(registry.list_tools())
        policy_tools = set(policy_engine.list_policies())

        missing_registry = sorted(agent_tools - registry_tools)
        missing_policy = sorted(registry_tools - policy_tools)

        problems = []
        if missing_registry:
            problems.append(
                "ferramentas expostas ao agente sem registro no ToolRegistry: "
                + ", ".join(missing_registry)
            )
        if missing_policy:
            problems.append(
                "ferramentas registradas sem política explícita: "
                + ", ".join(missing_policy)
            )

        if problems:
            raise ValueError(
                "Configuração inconsistente do Harness: " + "; ".join(problems)
            )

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