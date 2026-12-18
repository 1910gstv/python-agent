class HarnessRuntime:

    def __init__(self, agent):
        self.agent = agent

    def run(self, task):

        print("[Runtime] Iniciando execução...")

        result = self.agent(task)

        print("[Runtime] Execução finalizada.")

        return result