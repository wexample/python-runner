from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RunnerResult:
    stdout: str
    stderr: str
    exit_code: int

    def is_success(self) -> bool:
        return self.exit_code == 0

    def raise_on_error(self) -> None:
        if not self.is_success():
            raise RuntimeError(
                f"Command failed (exit {self.exit_code}):\n{self.stderr or self.stdout}"
            )
