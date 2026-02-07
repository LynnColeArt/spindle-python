"""Tests for Spindle core functionality."""

import pytest
from spindle import Registry, add_filter, apply_filters, remove_filter


class TestRegistry:
    """Test the Registry class."""
    
    def test_add_filter(self):
        """Test adding a filter."""
        registry = Registry()
        
        def double(x):
            return x * 2
        
        filter_id = registry.add_filter("test_hook", double, priority=10)
        assert filter_id.startswith("filter_")
        assert registry.has_filter("test_hook")
    
    def test_apply_filters(self):
        """Test applying filters."""
        registry = Registry()
        
        def add_one(x):
            return x + 1
        
        def double(x):
            return x * 2
        
        registry.add_filter("math", add_one, priority=10)
        registry.add_filter("math", double, priority=5)  # Lower = first
        
        result = registry.apply("math", 5)
        # 5 -> double -> 10 -> add_one -> 11
        assert result == 11
    
    def test_filter_priority_ordering(self):
        """Test that filters execute in priority order."""
        registry = Registry()
        order = []
        
        def first(x):
            order.append(1)
            return x
        
        def second(x):
            order.append(2)
            return x
        
        def third(x):
            order.append(3)
            return x
        
        registry.add_filter("order", second, priority=20)
        registry.add_filter("order", first, priority=10)
        registry.add_filter("order", third, priority=30)
        
        registry.apply("order", None)
        assert order == [1, 2, 3]
    
    def test_remove_filter(self):
        """Test removing a filter."""
        registry = Registry()
        
        def dummy(x):
            return x
        
        filter_id = registry.add_filter("test", dummy)
        assert registry.has_filter("test")
        
        result = registry.remove_filter("test", filter_id)
        assert result is True
        assert not registry.has_filter("test")
    
    def test_remove_nonexistent_filter(self):
        """Test removing a filter that doesn't exist."""
        registry = Registry()
        result = registry.remove_filter("test", "fake_id")
        assert result is False
    
    def test_apply_no_filters(self):
        """Test applying when no filters exist."""
        registry = Registry()
        result = registry.apply("nonexistent", "value")
        assert result == "value"
    
    def test_remove_all_filters(self):
        """Test removing all filters for a hook."""
        registry = Registry()
        
        registry.add_filter("test", lambda x: x)
        registry.add_filter("test", lambda x: x)
        
        assert registry.has_filter("test")
        registry.remove_all_filters("test")
        assert not registry.has_filter("test")


class TestGlobalFunctions:
    """Test global convenience functions."""
    
    def test_global_add_and_apply(self):
        """Test global add_filter and apply_filters."""
        import spindle
        
        # Clear any existing filters
        spindle.remove_all_filters("global_test")
        
        def capitalize(s):
            return s.upper()
        
        filter_id = add_filter("global_test", capitalize)
        result = apply_filters("global_test", "hello")
        
        assert result == "HELLO"
        
        # Cleanup
        remove_filter("global_test", filter_id)


class TestActions:
    """Test action (side-effect) functionality."""
    
    def test_add_action(self):
        """Test adding and firing an action."""
        registry = Registry()
        called = []
        
        def handler(arg1, arg2):
            called.append((arg1, arg2))
        
        action_id = registry.add_action("test_action", handler)
        registry.do_action("test_action", "hello", "world")
        
        assert len(called) == 1
        assert called[0] == ("hello", "world")
    
    def test_multiple_actions(self):
        """Test multiple action handlers."""
        registry = Registry()
        results = []
        
        def handler1(x):
            results.append(f"1:{x}")
        
        def handler2(x):
            results.append(f"2:{x}")
        
        registry.add_action("multi", handler1, priority=10)
        registry.add_action("multi", handler2, priority=5)
        
        registry.do_action("multi", "test")
        
        assert results == ["2:test", "1:test"]
    
    def test_did_action(self):
        """Test action counting."""
        registry = Registry()
        
        def handler():
            pass
        
        registry.add_action("counted", handler)
        assert registry.did_action("counted") == 0
        
        registry.do_action("counted")
        registry.do_action("counted")
        
        assert registry.did_action("counted") == 2


class TestErrorHandling:
    """Test error handling."""
    
    def test_filter_raises_exception(self):
        """Test that filter exceptions propagate correctly."""
        registry = Registry()
        
        def bad_filter(x):
            raise ValueError("Test error")
        
        registry.add_filter("error_test", bad_filter)
        
        with pytest.raises(RuntimeError) as exc_info:
            registry.apply("error_test", "value")
        
        assert "Test error" in str(exc_info.value)
    
    def test_none_handler_raises(self):
        """Test that None handler raises ValueError."""
        registry = Registry()
        
        with pytest.raises(ValueError, match="cannot be None"):
            registry.add_filter("test", None)


class TestContext:
    """Test context passing."""
    
    def test_context_passed_to_filter(self):
        """Test that context is passed to filters."""
        registry = Registry()
        received_context = {}
        
        def context_filter(x, context=None):
            received_context.update(context or {})
            return x
        
        registry.add_filter("ctx_test", context_filter)
        registry.apply("ctx_test", "value", context={"key": "test"})
        
        assert received_context.get("key") == "test"


class TestRegistryStats:
    """Test registry statistics."""
    
    def test_get_stats(self):
        """Test registry statistics."""
        registry = Registry()
        
        stats = registry.get_stats()
        assert stats["total_hooks"] == 0
        assert stats["total_filters"] == 0
        
        registry.add_filter("hook1", lambda x: x)
        registry.add_filter("hook1", lambda x: x)
        registry.add_filter("hook2", lambda x: x)
        
        stats = registry.get_stats()
        assert stats["total_hooks"] == 2
        assert stats["total_filters"] == 3
