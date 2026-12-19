from harness.execution_logger import ExecutionLogger


def test_execution_logger_sanitizes_sensitive_arguments():
    logger = ExecutionLogger()
    logger.set_run_id("run-123")

    event = logger.log(
        tool_name="realizar_pagamento",
        decision="require_approval",
        arguments={
            "valor": 25.0,
            "token": "segredo",
            "cliente": {"api_key": "outra-chave"},
        },
    )

    assert event["run_id"] == "run-123"
    assert event["arguments"]["valor"] == 25.0
    assert event["arguments"]["token"] == "[REDACTADO]"
    assert event["arguments"]["cliente"]["api_key"] == "[REDACTADO]"


def test_execution_logger_returns_a_copy_of_events():
    logger = ExecutionLogger()

    logger.log(
        tool_name="ler_catalogo",
        decision="allow",
        result=[{"produto": "Café"}],
    )

    events = logger.get_events()
    events[0]["result"][0]["produto"] = "Alterado"

    assert logger.get_events()[0]["result"][0]["produto"] == "Café"