from harness.policy_engine import PolicyDecision, PolicyEngine

def test_catalogo_should_be_allowed():
    engine = PolicyEngine()

    decision = engine.authorize("ler_catalogo")

    assert decision == PolicyDecision.ALLOW

def test_payment_should_require_approval():
    engine = PolicyEngine()
    
    decision = engine.authorize("realizar_pagamento")

    assert decision == PolicyDecision.REQUIRE_APPROVAL

def test_payment_should_require_deny():
    engine = PolicyEngine()
    
    decision = engine.authorize("excluir_pedido")

    assert decision == PolicyDecision.DENY

def test_unknown_tool_should_be_denied():

    engine = PolicyEngine()

    decision = engine.authorize("ferramenta_desconhecida")

    assert decision == PolicyDecision.DENY