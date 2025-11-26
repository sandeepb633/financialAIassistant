"""Rate limiter with exponential backoff for API calls."""

import time
from typing import Callable, Optional
from functools import wraps
import logging
from collections import deque
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RateLimiter:
    """Token bucket rate limiter with exponential backoff."""

    def __init__(self, max_calls: int = 10, time_window: int = 60):
        """
        Initialize rate limiter.

        Args:
            max_calls: Maximum number of calls allowed in time window
            time_window: Time window in seconds
        """
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = deque()

    def can_proceed(self) -> bool:
        """
        Check if a new call can be made.

        Returns:
            True if call is allowed
        """
        now = time.time()

        # Remove old calls outside time window
        while self.calls and self.calls[0] < now - self.time_window:
            self.calls.popleft()

        return len(self.calls) < self.max_calls

    def add_call(self):
        """Record a new API call."""
        self.calls.append(time.time())

    def wait_if_needed(self):
        """Wait if rate limit is exceeded."""
        if not self.can_proceed():
            # Calculate wait time
            oldest_call = self.calls[0]
            wait_time = self.time_window - (time.time() - oldest_call)

            if wait_time > 0:
                logger.warning(f"Rate limit reached. Waiting {wait_time:.2f} seconds...")
                time.sleep(wait_time)

                # Clean up old calls after waiting
                now = time.time()
                while self.calls and self.calls[0] < now - self.time_window:
                    self.calls.popleft()

    def get_stats(self):
        """Get rate limiter statistics."""
        now = time.time()
        # Remove old calls
        while self.calls and self.calls[0] < now - self.time_window:
            self.calls.popleft()

        return {
            'calls_in_window': len(self.calls),
            'max_calls': self.max_calls,
            'time_window': self.time_window,
            'can_proceed': self.can_proceed()
        }


def rate_limited(max_calls: int = 10, time_window: int = 60, backoff: bool = True):
    """
    Decorator for rate-limited functions with optional exponential backoff.

    Args:
        max_calls: Maximum calls in time window
        time_window: Time window in seconds
        backoff: Enable exponential backoff on failures

    Returns:
        Decorated function
    """
    limiter = RateLimiter(max_calls, time_window)

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Wait if rate limit exceeded
            limiter.wait_if_needed()

            # Record the call
            limiter.add_call()

            # Execute with optional backoff
            if backoff:
                return exponential_backoff(func, *args, **kwargs)
            else:
                return func(*args, **kwargs)

        wrapper.rate_stats = lambda: limiter.get_stats()
        return wrapper

    return decorator


def exponential_backoff(
    func: Callable,
    *args,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    **kwargs
):
    """
    Execute function with exponential backoff on failure.

    Args:
        func: Function to execute
        *args: Function arguments
        max_retries: Maximum number of retries
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        **kwargs: Function keyword arguments

    Returns:
        Function result

    Raises:
        Last exception if all retries fail
    """
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)

        except Exception as e:
            last_exception = e

            # Don't retry on last attempt
            if attempt == max_retries:
                break

            # Calculate backoff delay
            delay = min(base_delay * (2 ** attempt), max_delay)

            logger.warning(
                f"Attempt {attempt + 1}/{max_retries + 1} failed: {str(e)}. "
                f"Retrying in {delay:.2f} seconds..."
            )
            time.sleep(delay)

    # All retries failed
    logger.error(f"All {max_retries + 1} attempts failed. Last error: {str(last_exception)}")
    raise last_exception


class APIRateLimiter:
    """Advanced rate limiter for multiple API endpoints."""

    def __init__(self):
        """Initialize API rate limiter with endpoint-specific limits."""
        self.limiters = {
            'yahoo_finance': RateLimiter(max_calls=5, time_window=60),  # 5 calls per minute
            'finnhub': RateLimiter(max_calls=30, time_window=60),  # 30 calls per minute (free tier)
            'newsapi': RateLimiter(max_calls=100, time_window=86400),  # 100 calls per day (free tier)
            'anthropic': RateLimiter(max_calls=50, time_window=60),  # 50 calls per minute
            'openai': RateLimiter(max_calls=60, time_window=60),  # 60 calls per minute
        }

    def wait_if_needed(self, endpoint: str):
        """
        Wait if rate limit is exceeded for endpoint.

        Args:
            endpoint: API endpoint name
        """
        if endpoint in self.limiters:
            self.limiters[endpoint].wait_if_needed()
        else:
            logger.warning(f"No rate limiter configured for endpoint: {endpoint}")

    def add_call(self, endpoint: str):
        """
        Record API call for endpoint.

        Args:
            endpoint: API endpoint name
        """
        if endpoint in self.limiters:
            self.limiters[endpoint].add_call()

    def get_all_stats(self):
        """Get statistics for all rate limiters."""
        return {
            endpoint: limiter.get_stats()
            for endpoint, limiter in self.limiters.items()
        }


# Global API rate limiter instance
api_rate_limiter = APIRateLimiter()


if __name__ == "__main__":
    # Test rate limiter
    logging.basicConfig(level=logging.INFO)

    limiter = RateLimiter(max_calls=3, time_window=5)

    print("Testing Rate Limiter (3 calls per 5 seconds)...")

    for i in range(5):
        limiter.wait_if_needed()
        limiter.add_call()
        print(f"Call {i + 1} executed at {datetime.now().strftime('%H:%M:%S')}")
        print(f"Stats: {limiter.get_stats()}")

    print("\nTesting exponential backoff...")

    @rate_limited(max_calls=2, time_window=5)
    def test_function(should_fail=False):
        if should_fail:
            raise Exception("Test error")
        return "Success"

    try:
        print(test_function(should_fail=False))
        print(test_function(should_fail=False))
        print(test_function(should_fail=False))  # This will wait
    except Exception as e:
        print(f"Error: {e}")
