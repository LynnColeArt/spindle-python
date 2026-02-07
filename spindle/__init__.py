"""
Spindle - A type-safe, high-performance hook system for Python,
inspired by WordPress's plugin architecture.

Copyright (C) 2025 Lynn Cole Art
Licensed under GPL-3.0
"""

from .core import Registry, Filter, Hook
from .actions import Action
from .context import (
    with_current_filter,
    current_filter,
    current_filter_stack,
    doing_filter,
    reset_filter_stack,
)
from .introspect import (
    FilterInfo,
    HookInfo,
    RegistryStats,
    print_hooks,
)
from .safe import SAFE_MODE, apply_safe, apply_from_safe

__version__ = "1.0.0"
__author__ = "Lynn Cole Art"
__license__ = "GPL-3.0"

# Default global registry
_default_registry = Registry()

# Export convenience functions
def add_filter(hook_name, handler, priority=10):
    return _default_registry.add_filter(hook_name, handler, priority)

def apply_filters(hook_name, value, context=None):
    return _default_registry.apply(hook_name, value, context)

def remove_filter(hook_name, filter_id):
    return _default_registry.remove_filter(hook_name, filter_id)

def remove_all_filters(hook_name):
    return _default_registry.remove_all_filters(hook_name)

def has_filter(hook_name):
    return _default_registry.has_filter(hook_name)

def add_action(hook_name, handler, priority=10):
    return _default_registry.add_action(hook_name, handler, priority)

def do_action(hook_name, *args, context=None):
    return _default_registry.do_action(hook_name, *args, context=context)

def remove_action(hook_name, action_id):
    return _default_registry.remove_action(hook_name, action_id)

def did_action(hook_name):
    return _default_registry.did_action(hook_name)

def has_action(hook_name):
    return _default_registry.has_action(hook_name)

def list_hooks():
    return _default_registry.list_hooks()

def get_stats():
    return _default_registry.get_stats()

__all__ = [
    # Core classes
    "Registry",
    "Filter",
    "Hook",
    "Action",
    # Convenience functions
    "add_filter",
    "apply_filters",
    "remove_filter",
    "remove_all_filters",
    "has_filter",
    "add_action",
    "do_action",
    "remove_action",
    "did_action",
    "has_action",
    "list_hooks",
    "get_stats",
    # Context
    "with_current_filter",
    "current_filter",
    "current_filter_stack",
    "doing_filter",
    "reset_filter_stack",
    # Introspection
    "FilterInfo",
    "HookInfo",
    "RegistryStats",
    "print_hooks",
    # Safe mode
    "SAFE_MODE",
    "apply_safe",
    "apply_from_safe",
]
