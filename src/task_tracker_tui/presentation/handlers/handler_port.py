"""Port (interface) for presentation layer handlers.

Defines the contract that all handler implementations must follow,
enabling dependency injection and testability without tight coupling
to specific handler implementations.
"""

from typing import Protocol, TypeVar, Generic

RequestT = TypeVar("RequestT")
ResponseT = TypeVar("ResponseT")


class HandlerPort(Protocol[RequestT, ResponseT]):
    """Protocol defining the interface for presentation layer handlers.
    
    All handlers must implement a single `handle` method that processes
    a typed request and returns a typed response. This enables:
    - Dependency injection of different handlers
    - Easy mocking in tests
    - Clear contracts for handler behavior
    - Type-safe request/response handling
    
    Type parameters:
        RequestT: The request type this handler accepts
        ResponseT: The response type this handler returns
    """

    async def handle(self, request: RequestT) -> ResponseT:
        """Process a request and return a response.
        
        Args:
            request: The typed request object
            
        Returns:
            The typed response object
            
        Raises:
            ValueError: If the request is invalid or cannot be processed
            TypeError: If required dependencies are missing
        """
        ...
