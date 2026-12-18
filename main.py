from agent.agent import create_agent

agent = create_agent()

while True:
    pergunta=input("\nCliente: ")
    if pergunta.lower() == "sair":
        print("Até logo!")
        break

    print("\nAssistente: ", end="")
    agent(pergunt)
    print()