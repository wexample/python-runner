from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_helpers.decorator.base_class import base_class
from wexample_helpers.service.registry import Registry

if TYPE_CHECKING:
    from wexample_runner.runner.abstract_runner import AbstractRunner


@base_class
class RunnerRegistry(Registry["AbstractRunner"]):
    """Registry of named AbstractRunner instances.

    Items are pre-configured AbstractRunner instances (e.g., DockerRunner(image='foo')).
    The caller provides the key explicitly: registry.register(runner, key='my-runner').
    """

    def get_or_raise(self, name: str) -> AbstractRunner:
        runner = self.get(name)
        if runner is None:
            raise KeyError(f"No runner registered under name '{name}'.")
        return runner

    def status(self) -> list[dict]:
        """Return a list of dicts describing the state of each registered runner."""
        return [
            {
                "name": name,
                "type": type(runner).__name__,
                "is_built": runner.is_built,
                "is_running": runner.is_running,
                "ephemeral": runner.ephemeral,
            }
            for name, runner in self._items.items()
        ]
