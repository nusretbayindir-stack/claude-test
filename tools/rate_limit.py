"""
Rate Limit & Retry Utility - Exponential backoff for API calls

This module provides retry logic with exponential backoff for handling
rate limits and transient failures.

Usage:
    from tools.rate_limit import with_retry, RateLimitConfig

    @with_retry()
    def api_call():
        # Your API call here
        pass

    # Or with custom config
    @with_retry(max_retries=5, base_delay=1.0)
    def custom_call():
        pass

    # Or use the class directly
    config = RateLimitConfig(max_retries=4, base_delay=2.0)
    result = config.execute(lambda: api_call())
"""

import time
import logging
from typing import Callable, TypeVar, Optional, Any, List, Type
from functools import wraps
from dataclasses import dataclass


# Setup logging
logger = logging.getLogger(__name__)


# Type variable for generic return types
T = TypeVar('T')


# Default retryable exceptions
DEFAULT_RETRYABLE_EXCEPTIONS = (
    ConnectionError,
    TimeoutError,
    OSError,
)


@dataclass
class RateLimitConfig:
    """
    Configuration for retry/backoff policy.

    Attributes:
        max_retries: Maximum number of retry attempts (default: 4)
        base_delay: Base delay in seconds (default: 2.0)
        max_delay: Maximum delay between retries (default: 60.0)
        exponential_base: Base for exponential calculation (default: 2.0)
        jitter: Add random jitter to prevent thundering herd (default: True)
    """
    max_retries: int = 4
    base_delay: float = 2.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True

    def calculate_delay(self, attempt: int) -> float:
        """
        Calculate delay for given attempt using exponential backoff.

        Formula: min(base_delay * (exponential_base ^ attempt), max_delay)

        Args:
            attempt: Current attempt number (0-indexed)

        Returns:
            Delay in seconds
        """
        delay = self.base_delay * (self.exponential_base ** attempt)
        delay = min(delay, self.max_delay)

        # Add jitter to prevent thundering herd
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)

        return delay

    def execute(
        self,
        func: Callable[[], T],
        retryable_exceptions: Optional[tuple] = None,
        on_retry: Optional[Callable[[int, Exception], None]] = None
    ) -> T:
        """
        Execute function with retry logic.

        Args:
            func: Function to execute
            retryable_exceptions: Tuple of exceptions that trigger retry
            on_retry: Optional callback called on each retry (attempt, exception)

        Returns:
            Function result

        Raises:
            Last exception if all retries exhausted
        """
        exceptions = retryable_exceptions or DEFAULT_RETRYABLE_EXCEPTIONS
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return func()

            except exceptions as e:
                last_exception = e

                if attempt >= self.max_retries:
                    logger.error(
                        f"All {self.max_retries} retries exhausted. "
                        f"Last error: {e}"
                    )
                    raise

                delay = self.calculate_delay(attempt)
                logger.warning(
                    f"Attempt {attempt + 1}/{self.max_retries + 1} failed: {e}. "
                    f"Retrying in {delay:.2f}s..."
                )

                # Call retry callback if provided
                if on_retry:
                    on_retry(attempt, e)

                time.sleep(delay)

        # Should never reach here, but satisfy type checker
        raise last_exception or Exception("Unknown error")


# Default config instance
default_config = RateLimitConfig()


def with_retry(
    max_retries: int = 4,
    base_delay: float = 2.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retryable_exceptions: Optional[tuple] = None,
    on_retry: Optional[Callable[[int, Exception], None]] = None
):
    """
    Decorator for adding retry logic to functions.

    Example:
        @with_retry(max_retries=5, base_delay=1.0)
        def fetch_data():
            response = requests.get('https://api.example.com/data')
            return response.json()

    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Base delay in seconds
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential calculation
        jitter: Add random jitter
        retryable_exceptions: Tuple of exceptions that trigger retry
        on_retry: Optional callback called on each retry

    Returns:
        Decorated function
    """
    config = RateLimitConfig(
        max_retries=max_retries,
        base_delay=base_delay,
        max_delay=max_delay,
        exponential_base=exponential_base,
        jitter=jitter
    )

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            return config.execute(
                lambda: func(*args, **kwargs),
                retryable_exceptions=retryable_exceptions,
                on_retry=on_retry
            )
        return wrapper
    return decorator


class RateLimiter:
    """
    Rate limiter with token bucket algorithm.

    Example:
        limiter = RateLimiter(rate=10, per=1.0)  # 10 calls per second

        for i in range(100):
            with limiter:
                api_call()
    """

    def __init__(self, rate: int, per: float = 1.0):
        """
        Initialize rate limiter.

        Args:
            rate: Number of allowed calls
            per: Time period in seconds
        """
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = time.time()

    def __enter__(self):
        """Acquire rate limit token."""
        current = time.time()
        time_passed = current - self.last_check
        self.last_check = current

        # Refill tokens
        self.allowance += time_passed * (self.rate / self.per)
        if self.allowance > self.rate:
            self.allowance = self.rate

        # Wait if no tokens available
        if self.allowance < 1.0:
            sleep_time = (1.0 - self.allowance) * (self.per / self.rate)
            time.sleep(sleep_time)
            self.allowance = 0.0
        else:
            self.allowance -= 1.0

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context."""
        pass


# Convenience function
def retry_on_rate_limit(
    func: Callable[[], T],
    max_retries: int = 4,
    base_delay: float = 2.0
) -> T:
    """
    Execute function with rate limit retry.

    Example:
        result = retry_on_rate_limit(lambda: expensive_api_call(), max_retries=5)

    Args:
        func: Function to execute
        max_retries: Maximum retry attempts
        base_delay: Base delay between retries

    Returns:
        Function result
    """
    config = RateLimitConfig(max_retries=max_retries, base_delay=base_delay)
    return config.execute(func)
