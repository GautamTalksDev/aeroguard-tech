"""
Unified timeout and retry policy for external calls
"""
import asyncio
from typing import Callable, TypeVar, Optional, Awaitable
from functools import wraps

T = TypeVar('T')

async def with_timeout(
    coro: Awaitable[T],
    timeout: float = 3.0,
    default: Optional[T] = None,
    error_msg: str = "Operation timed out"
) -> T:
    """Execute coroutine with timeout, return default on timeout"""
    try:
        return await asyncio.wait_for(coro, timeout=timeout)
    except asyncio.TimeoutError:
        if default is not None:
            return default
        raise TimeoutError(error_msg)

def retry_on_failure(
    max_retries: int = 2,
    timeout: float = 3.0,
    idempotent: bool = True
):
    """Decorator for retrying idempotent operations"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            if not idempotent:
                # Non-idempotent: no retry, just timeout
                return await with_timeout(
                    func(*args, **kwargs),
                    timeout=timeout
                )
            
            # Idempotent: retry up to max_retries
            last_error = None
            for attempt in range(max_retries + 1):
                try:
                    return await with_timeout(
                        func(*args, **kwargs),
                        timeout=timeout
                    )
                except Exception as e:
                    last_error = e
                    if attempt < max_retries:
                        await asyncio.sleep(0.1 * (attempt + 1))  # Exponential backoff
                    continue
            raise last_error
        return wrapper
    return decorator
