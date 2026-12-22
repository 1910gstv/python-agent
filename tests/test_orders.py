import pytest

from tools.orders import calcular_pedido


def test_calcular_pedido_returns_expected_total():
    result = calcular_pedido(
        itens=[
            {
                "produto": "Café",
                "preco_brl": 8.0,
                "quantidade": 2,
            }
        ]
    )

    assert result["total_brl"] == 16.0
    assert result["itens"][0]["subtotal_brl"] == 16.0


@pytest.mark.parametrize(
    "itens",
    [
        [],
        [{"preco_brl": 10.0}],
        [{"preco_brl": 10.0, "quantidade": 0}],
        [{"preco_brl": 10.0, "quantidade": -2}],
        [{"preco_brl": -1.0, "quantidade": 1}],
    ],
)
def test_calcular_pedido_rejects_invalid_items(itens):
    with pytest.raises(ValueError):
        calcular_pedido(itens=itens)