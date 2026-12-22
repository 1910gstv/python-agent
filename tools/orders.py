import math
from strands import tool
from typing import NotRequired, TypedDict


class ItemPedido(TypedDict):
    preco_brl: float
    quantidade: int
    produto: NotRequired[str]

class ItemCalculado(TypedDict):
    produto: str
    quantidade: int
    preco_brl: float
    subtotal_brl: float

class ResultadoPedido(TypedDict):
    itens: list[ItemCalculado]
    total_brl: float

@tool
def calcular_pedido(itens: list[ItemPedido]) -> ResultadoPedido:
    """Calcula os subtotais e o total de itens de um pedido.

    Cada item exige 'preco_brl' não negativo e 'quantidade' inteira maior que zero. 'produto' é opcional.
    O pedido deve conter pelo menos um item na lista.
    Retorna os itens com seus subtotais e o total do pedido em reais.
    """

    if not isinstance(itens, list) or not itens:
        raise ValueError("O pedido deve conter pelo menos um item.")

    detalhes: list[ItemCalculado] = []
    total = 0.0

    for indice, item in enumerate(itens):
        if not isinstance(item, dict):
            raise ValueError(f"O item {indice + 1} deve ser um objeto.")

        if "preco_brl" not in item or "quantidade" not in item:
            raise ValueError(
                f"O item {indice + 1} precisa de 'preco_brl' e 'quantidade'."
            )

        preco = item["preco_brl"]
        if isinstance(preco, bool) or not isinstance(preco, (int, float)):
            raise ValueError(f"O preço do item {indice + 1} deve ser numérico.")

        preco = float(preco)
        if not math.isfinite(preco) or preco < 0:
            raise ValueError(f"O preço do item {indice + 1} deve ser finito e não negativo.")

        quantidade = item["quantidade"]
        if(
            isinstance(quantidade, bool)
            or not isinstance(quantidade, int)
            or quantidade <= 0
        ):
            raise ValueError(f"A quantidade do item {indice + 1} deve ser inteiro maior que zero.")

        produto = item.get("produto", "")
        if not isinstance(produto, str):
            raise ValueError(f"O produto do item {indice + 1} deve ser texto.")

        subtotal = round(preco * quantidade, 2)
        total = round(total + subtotal, 2)

        detalhes.append({
            "produto": produto,
            "quantidade": quantidade,
            "preco_brl": preco,
            "subtotal_brl": subtotal,
        })
        
    return {"itens": detalhes, "total_brl": total}
