"""Safe mode utilities for Spindle with exception recovery."""

# Global safe mode flag
SAFE_MODE = False


def apply_safe(hook_name: str, value, context=None):
    """Apply filters with exception recovery."""
    from . import _default_registry as registry
    return apply_from_safe(registry, hook_name, value, context)


def apply_from_safe(registry, hook_name: str, value, context=None):
    """Apply filters from a specific registry with exception recovery."""
    if not SAFE_MODE:
        return registry.apply(hook_name, value, context)
    
    try:
        return registry.apply(hook_name, value, context)
    except Exception as e:
        # In safe mode, return original value on error
        return value
