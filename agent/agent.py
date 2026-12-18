import os

from pathlib import Path
from dotenv import load_dotenv

from strands import Agent
from strands.models.gemini import GeminiModel

from tools.orders import calcular_pedido
from tools.catalog import ler_catalogo

load_dotenv()

INSTRUCTIONS_PATH = (Path(__file__).resolve().parent / "instructions.md")

def create_agent():
    instructions =  INSTRUCTIONS_PATH.read_text(encoding="utf-8")
    model = GeminiModel(client_args={
        "api_key": os.getenv("GEMINI_API_KEY"),
        }, 
        model_id="gemini_flash_latest"
    )

    agent = Agent(
        system_prompt=instructions,
        model=model,
        tools=[calcular_pedido, ler_catalogo, stripe_mcp]
    )

    return agent