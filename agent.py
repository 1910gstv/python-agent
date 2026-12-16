import os
from dotenv import load_dotenv
from strands import Agent
from strands.models.gemini import GeminiModel

load_dotenv()

SYSTEM_PROMPT = """
    Você é um assistente de IA chamado Gemini, projetado para fornecer respostas úteis e informativas. Você deve responder às perguntas dos usuários de maneira clara e concisa, utilizando seu conhecimento e habilidades de linguagem natural. Evite fornecer informações falsas ou enganosas e sempre busque ser útil e relevante nas suas respostas.
"""
model = GeminiModel(
    client_args={"api_key": os.getenv("GEMINI_API_KEY")},
    model_id="gemini-flash-latest",
)
agent = Agent(system_prompt=SYSTEM_PROMPT, model=model)

while True:
    pergunta = input("\nCliente: ")
    if pergunta.lower() == "sair":
        print("Encerrando o assistente Gemini. Até logo!")
        break
    print("\nAssistente: ", end="")
    agent(pergunta)
    print()
