"""Introspection utilities for Spindle."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class FilterInfo:
    """Information about a registered filter."""
    id: str
    priority: int
    function: str


@dataclass
class HookInfo:
    """Information about a registered hook."""
    name: str
    filter_count: int
    filters: List[FilterInfo]


@dataclass
class RegistryStats:
    """Statistics about a registry."""
    total_hooks: int
    total_filters: int


def print_hooks(registry=None):
    """Print a formatted list of all hooks."""
    if registry is None:
        from . import _default_registry as registry
    
    hooks = registry.list_hooks()
    if not hooks:
        print("No hooks registered")
        return
    
    print("Registered Hooks:")
    print("================")
    for hook_name in hooks:
        stats = registry.get_stats()
        print(f"\n{hook_name}")
