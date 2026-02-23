"""Comprehensive tests for the dependency injection container."""

import pytest
from task_tracker_tui.infrastructure import Container, container


@pytest.mark.unit
class TestContainer:
    """Test the dependency injection container."""

    def test_container_initialization(self) -> None:
        """Test that a container can be initialized."""
        c = Container()
        assert c is not None
        assert hasattr(c, '_providers')
        assert c._providers == {}

    def test_register_provider(self) -> None:
        """Test registering a provider."""
        c = Container()
        provider = lambda: "test_value"
        c.register("test", provider)
        assert "test" in c._providers
        assert c._providers["test"] == provider

    def test_resolve_registered_provider(self) -> None:
        """Test resolving a registered provider."""
        c = Container()
        provider = lambda: "test_value"
        c.register("test", provider)
        result = c.resolve("test")
        assert result == "test_value"

    def test_resolve_unregistered_provider_raises_error(self) -> None:
        """Test that resolving an unregistered provider raises ValueError."""
        c = Container()
        with pytest.raises(ValueError, match="No provider registered for nonexistent"):
            c.resolve("nonexistent")

    def test_register_multiple_providers(self) -> None:
        """Test registering multiple providers."""
        c = Container()
        c.register("service1", lambda: "value1")
        c.register("service2", lambda: "value2")
        c.register("service3", lambda: "value3")

        assert c.resolve("service1") == "value1"
        assert c.resolve("service2") == "value2"
        assert c.resolve("service3") == "value3"

    def test_provider_returns_new_instance_each_time(self) -> None:
        """Test that providers are called each time resolve is invoked."""
        c = Container()
        call_count: list[int] = []

        def provider() -> dict[str, int]:
            call_count.append(1)
            return {"count": len(call_count)}

        c.register("test", provider)

        result1 = c.resolve("test")
        result2 = c.resolve("test")

        assert result1 == {"count": 1}
        assert result2 == {"count": 2}
        assert len(call_count) == 2

    def test_register_class_factory(self) -> None:
        """Test registering a class factory as provider."""
        c = Container()

        class TestService:
            def __init__(self) -> None:
                self.value = "initialized"

        c.register("service", lambda: TestService())

        result = c.resolve("service")
        assert isinstance(result, TestService)
        assert result.value == "initialized"

    def test_register_can_override_existing_provider(self) -> None:
        """Test that registering with same name overrides previous provider."""
        c = Container()
        c.register("test", lambda: "old_value")
        c.register("test", lambda: "new_value")

        result = c.resolve("test")
        assert result == "new_value"

    def test_global_container_exists(self) -> None:
        """Test that the global container instance exists."""
        assert container is not None
        assert isinstance(container, Container)

    def test_providers_can_have_dependencies(self) -> None:
        """Test that providers can depend on other resolved services."""
        c = Container()

        class Repository:
            def get_data(self) -> str:
                return "data"

        class Service:
            def __init__(self, repo: Repository) -> None:
                self.repo = repo

        c.register("repository", lambda: Repository())
        c.register("service", lambda: Service(c.resolve("repository")))

        service = c.resolve("service")
        assert isinstance(service, Service)
        assert isinstance(service.repo, Repository)
        assert service.repo.get_data() == "data"

    def test_provider_with_exception_propagates(self) -> None:
        """Test that exceptions in providers are propagated."""
        c = Container()

        def failing_provider() -> None:
            raise RuntimeError("Provider failed")

        c.register("failing", failing_provider)

        with pytest.raises(RuntimeError, match="Provider failed"):
            c.resolve("failing")

    def test_container_is_isolated(self) -> None:
        """Test that separate containers don't interfere with each other."""
        c1 = Container()
        c2 = Container()

        c1.register("test", lambda: "container1")
        c2.register("test", lambda: "container2")

        assert c1.resolve("test") == "container1"
        assert c2.resolve("test") == "container2"
