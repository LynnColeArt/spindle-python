"""Action support for Spindle."""

from dataclasses import dataclass
from typing import Callable


@dataclass
class Action:
    """Represents a side-effect action handler."""
    id: str
    priority: int
    handler: Callable
