"""Context utilities for Spindle."""

from typing import List, Optional

# Thread-local storage for filter stack
import threading
_local = threading.local()


def with_current_filter(filter_name: str):
    """Add a filter to the current execution stack."""
    stack = current_filter_stack()
    stack.append(filter_name)
    return filter_name


def current_filter() -> str:
    """Return the currently executing filter name."""
    stack = current_filter_stack()
    return stack[-1] if stack else ""


def current_filter_stack() -> List[str]:
    """Return the full stack of currently executing filters."""
    if not hasattr(_local, 'filter_stack'):
        _local.filter_stack = []
    return _local.filter_stack


def doing_filter(filter_name: str) -> bool:
    """Check if a specific filter is currently executing."""
    return filter_name in current_filter_stack()


def reset_filter_stack():
    """Reset the filter stack (useful for testing)."""
    _local.filter_stack = []
