"""Core Spindle implementation."""

import threading
import uuid
from typing import Any, Callable, Dict, Generic, List, Optional, TypeVar
from dataclasses import dataclass

T = TypeVar('T')


@dataclass
class Filter(Generic[T]):
    """Represents a typed filter function."""
    id: str
    priority: int
    handler: Callable[..., T]


class Hook(Generic[T]):
    """Manages a chain of filters for a hook point."""
    
    def __init__(self, name: str):
        self.name = name
        self._lock = threading.RLock()
        self._filters: List[Filter[T]] = []
    
    def add_filter(self, filter_obj: Filter[T]) -> None:
        with self._lock:
            self._filters.append(filter_obj)
            self._filters.sort(key=lambda f: (f.priority, f.id))
    
    def remove_filter(self, filter_id: str) -> bool:
        with self._lock:
            for i, f in enumerate(self._filters):
                if f.id == filter_id:
                    self._filters.pop(i)
                    return True
            return False
    
    def get_filters(self) -> List[Filter[T]]:
        with self._lock:
            return self._filters.copy()
    
    def clear(self) -> None:
        with self._lock:
            self._filters.clear()
    
    def __len__(self) -> int:
        with self._lock:
            return len(self._filters)


class Registry:
    """Manages all hooks with thread safety."""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._hooks: Dict[str, Hook] = {}
        self._action_counts: Dict[str, int] = {}
    
    def add_filter(self, hook_name: str, handler: Callable, priority: int = 10) -> str:
        if handler is None:
            raise ValueError("Handler cannot be None")
        
        filter_id = f"filter_{uuid.uuid4().hex[:8]}"
        
        with self._lock:
            if hook_name not in self._hooks:
                self._hooks[hook_name] = Hook(hook_name)
            self._hooks[hook_name].add_filter(Filter(filter_id, priority, handler))
        
        return filter_id
    
    def apply(self, hook_name: str, value, context=None):
        with self._lock:
            hook = self._hooks.get(hook_name)
            if hook is None:
                return value
            filters = hook.get_filters()
        
        result = value
        for f in filters:
            try:
                import inspect
                sig = inspect.signature(f.handler)
                if 'context' in sig.parameters:
                    result = f.handler(result, context=context)
                else:
                    result = f.handler(result)
            except Exception as e:
                raise RuntimeError(f"Filter {f.id} failed: {e}") from e
        return result
    
    def remove_filter(self, hook_name: str, filter_id: str) -> bool:
        with self._lock:
            hook = self._hooks.get(hook_name)
            return hook.remove_filter(filter_id) if hook else False
    
    def remove_all_filters(self, hook_name: str) -> bool:
        with self._lock:
            if hook_name in self._hooks:
                self._hooks[hook_name].clear()
                return True
            return False
    
    def has_filter(self, hook_name: str) -> bool:
        with self._lock:
            hook = self._hooks.get(hook_name)
            return hook is not None and len(hook) > 0
    
    def add_action(self, hook_name: str, handler: Callable, priority: int = 10) -> str:
        def wrapper(args_list, context=None):
            handler(*args_list)
            return args_list
        return self.add_filter(hook_name, wrapper, priority)
    
    def do_action(self, hook_name: str, *args, context=None):
        with self._lock:
            self._action_counts[hook_name] = self._action_counts.get(hook_name, 0) + 1
        self.apply(hook_name, list(args), context)
    
    def remove_action(self, hook_name: str, action_id: str) -> bool:
        return self.remove_filter(hook_name, action_id)
    
    def did_action(self, hook_name: str) -> int:
        with self._lock:
            return self._action_counts.get(hook_name, 0)
    
    def has_action(self, hook_name: str) -> bool:
        return self.has_filter(hook_name)
    
    def list_hooks(self) -> List[str]:
        with self._lock:
            return sorted(self._hooks.keys())
    
    def get_stats(self) -> dict:
        with self._lock:
            return {
                "total_hooks": len(self._hooks),
                "total_filters": sum(len(h) for h in self._hooks.values()),
            }
