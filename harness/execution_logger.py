import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SENSITIVE_KEYS = {
    "api_key",
    "authorization",
    "password",
    "secret",
    "token"
}

class ExecutionLogger:
    def __init__(self, log_path: Path | None = None) -> None:
        self.events: list[dict[str, Any]] = []
        self.run_id: str | None = None
        self.log_path = (
            log_path
            if log_path is not None
            else Path(__file__).resolve().parents[1]
            / "logs"
            / "executions.jsonl"
        )

    def set_run_id(self, run_id: str) -> None:
        self.run_id = run_id

    def sanitize(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {
                key: "[REDACTADO]"
                if key.lower() in SENSITIVE_KEYS
                else self.sanitize(item)
                for key, item in value.items()
            }

        if isinstance(value, list):
            return [self.sanitize(item) for item in value]

        return deepcopy(value)
    
    def log(
            self,
            *,
            tool_name: str,
            decision: str,
            arguments: Any = None,
            approval: bool | None = None,
            duration_ms: int | None = None,
            result: Any = None,
            error: str | None = None,
    ) -> dict[str, Any]:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": self.run_id,
            "tool_name": tool_name,
            "decision": decision,
            "arguments": self.sanitize(arguments),
            "approval": approval,
            "duration_ms": duration_ms,
            "result": self.sanitize(result),
            "error": error,
        }

        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(event, ensure_ascii=False) + "\n")

        self.events.append(event)
        return deepcopy(event)

    def get_events(self) -> list[dict[str, Any]]:
        return deepcopy(self.events)