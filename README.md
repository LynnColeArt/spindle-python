# Spindle-Python

A type-safe, high-performance hook system for Python, inspired by WordPress's plugin architecture.

This is a Python port of the [Go Spindle library](https://github.com/LynnColeArt/spindle) by Lynn Cole Art.

## Features

- 🎯 **Type-safe** - Full type hints with generic support
- ⚡ **Fast** - Minimal overhead for hook calls
- 🔒 **Thread-safe** - Concurrent-safe by design
- 📦 **Zero dependencies** - Pure Python, no external packages
- 🎮 **Simple API** - Familiar to WordPress developers

## Installation

```bash
pip install spindle-python
```

## Quick Start

```python
import spindle

# Add a filter
spindle.add_filter("the_title", lambda title: title.upper(), priority=10)

# Apply filters
result = spindle.apply_filters("the_title", "hello world")
# Result: "HELLO WORLD"
```

## Core Concepts

### Filters

Filters transform data by running it through a chain of functions:

```python
import spindle

# Add multiple filters with different priorities
spindle.add_filter("format_price", add_currency, priority=10)  # Runs first
spindle.add_filter("format_price", add_tax, priority=20)       # Runs second
spindle.add_filter("format_price", format_decimals, priority=30)  # Runs third

price = spindle.apply_filters("format_price", 100.0)
```

### Priority

Lower numbers run first (WordPress-compatible):

- Priority 5 runs before priority 10
- Same priority runs in order added

### Actions

Actions are side-effect hooks that don't return values:

```python
import spindle

# Register an action handler
spindle.add_action("save_post", lambda post_id: print(f"Post {post_id} saved!"), priority=10)

# Fire the action
spindle.do_action("save_post", 42)
```

## Registry Isolation

Create separate hook registries for different modules:

```python
from spindle import Registry

user_hooks = Registry()
user_hooks.add_filter("save_user", validate_user, priority=10)
```

## Context Support

Pass context through the filter chain:

```python
def context_filter(value, context=None):
    user = context.get("user") if context else None
    return f"{user}: {value}"

spindle.add_filter("greeting", context_filter)
result = spindle.apply_filters("greeting", "Hello", context={"user": "Alice"})
```

## Introspection

Inspect registered hooks:

```python
hooks = spindle.list_hooks()
stats = spindle.get_stats()
print(f"Total hooks: {stats['total_hooks']}")
```

## Safe Mode

Enable safe mode to recover from exceptions:

```python
import spindle

spindle.SAFE_MODE = True

# Even if a filter raises an exception, the original value is returned
result = spindle.apply_safe("risky_hook", "value")
```

## License

GPL-3.0 - See LICENSE file for details.

This ensures Spindle remains free software, just like WordPress.

## Credits

Original Go implementation by [Lynn Cole Art](https://github.com/LynnColeArt).
Python port maintained by the same.
