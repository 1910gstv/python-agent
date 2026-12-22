import json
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

def test_execution_logger_appends_json_lines_to_file(tmp_path):
    log_path = tmp_path / "logs" / "executions.jsonl"
    logger = ExecutionLogger(log_path=log_path)
    logger.set_run_id("run-456")

    logger.log(
        tool_name="ler_catalogo",
        decision="allow",
        result=[{"produto": "Café"}],
    )
    logger.log(
        tool_name="calcular_pedido",
        decision="allow",
        arguments={"token": "segredo"},
    )

    lines = log_path.read_text(encoding="utf-8").splitlines()
    events = [json.loads(line) for line in lines]

    assert len(events) == 2
    assert events[0]["run_id"] == "run-456"
    assert events[0]["result"] == [{"produto": "Café"}]
    assert events[1]["arguments"]["token"] == "[REDACTADO]"