import os
import csv
from dotenv import load_dotenv
from pathlib import Path
from strands import Agent, tool
from strands.models.gemini import GeminiModel
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()

CATALOGO_PATH = Path(__file__).resolve().parent / "data" / "catalogo.csv"

stripe_mcp = MCPClient(
        lambda: streamablehttp_client(
            url="",
            headers={}
    )
)

@tool
def ler_catalogo() -> list[dict]:
    """Lê todos os produtos do catálogo CSV e retorna uma lista de dicionários."""
    if not CATALOGO_PATH.exists():
        return [{"erro": f"Arquivo não encontrado: {CATALOGO_PATH}"}]

    with CATALOGO_PATH.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

@tool
def calcular_pedido(itens: list[dict]) -> dict:
    """Calcula subtotal e total de itens de um pedido.

    Cada item deve conter 'preco_brl' (float) e 'quantidade' (int).
    """
    detalhes = []
    total = 0.0

    for item in itens:
        preco = float(item["preco_brl"])
        qtd = int(item["quantidade"])
        subtotal = round(preco * qtd, 2)
        total = round(total + subtotal, 2)
        detalhes.append({
            "produto": item.get("produto", ""),
            "quantidade": qtd,
            "preco_brl": preco,
            "subtotal_brl": subtotal,
        })

    return {"itens": detalhes, "total_brl": total}

SYSTEM_PROMPT = """Você é atendente da Grão e Prosa, uma cafeteria online.
Tom: Simpático, direto, usa 'você'. Responde em português. Poucas frases.
Você vende cafés especiais e acessórios de preparo.
Nunca prometa prazos de entrega. Diga que o prazo aparece no checkout.
Nunca invente produtos ou preços. Se não souber, diga que vai verificar.
Para consultar produtos, preços ou estoque, chame ler_catalogo uma vez e responda com base no retorno.
Para calcular valores de pedidos, use calcular_pedido."""
model = GeminiModel(
    client_args={"api_key": os.getenv("GEMINI_API_KEY")},
    model_id="gemini-flash-latest",
)
agent = Agent(system_prompt=SYSTEM_PROMPT, model=model, tools=[calcular_pedido, ler_catalogo, stripe_mcp])

while True:
    pergunta = input("\nCliente: ")
    if pergunta.lower() == "sair":
        print("Encerrando o assistente Gemini. Até logo!")
        break
    print("\nAssistente: ", end="")
    agent(pergunta)
    print()
