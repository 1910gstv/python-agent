from strands import tool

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
