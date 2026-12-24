from enum import Enum

class PolicyDecision(Enum):
    ALLOW="allow"
    REQUIRE_APPROVAL="require_approval"
    DENY="deny"

class PolicyEngine:

    def __init__(self):
        self.policies = {
            "ler_catalogo": PolicyDecision.ALLOW,
            "calcular_pedido": PolicyDecision.ALLOW,
            "criar_pedido": PolicyDecision.ALLOW,
            "realizar_pagamento": PolicyDecision.REQUIRE_APPROVAL,
            "cancelar_pedido": PolicyDecision.REQUIRE_APPROVAL,
            "excluir_pedido": PolicyDecision.DENY,
        }

    def authorize(self, tool_name: str) -> PolicyDecision:

        return self.policies.get(
            tool_name,
            PolicyDecision.DENY #se não encontrar o tool_name, retorna deny padrão
        )

    def list_policies(self) -> list[str]:
        return list(self.policies.keys())