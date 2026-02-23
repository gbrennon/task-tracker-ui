from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ToggleTaskTimerRequest:
    task_id: str


@dataclass(frozen=True)
class ToggleTaskTimerResponse:
    message: str


class ToggleTaskTimerPort(Protocol):
    async def execute(self, request: ToggleTaskTimerRequest) -> ToggleTaskTimerResponse:
        ...
