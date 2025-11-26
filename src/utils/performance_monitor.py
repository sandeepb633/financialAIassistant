"""Performance monitoring and profiling utilities."""

import time
import logging
import psutil
import os
from typing import Dict, Any, Optional, Callable
from functools import wraps
from datetime import datetime
from collections import defaultdict
import json

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitor and track performance metrics."""

    def __init__(self):
        """Initialize performance monitor."""
        self.metrics = defaultdict(list)
        self.process = psutil.Process(os.getpid())

    def record_metric(self, name: str, value: float, metadata: Optional[Dict] = None):
        """
        Record a performance metric.

        Args:
            name: Metric name
            value: Metric value
            metadata: Optional metadata
        """
        self.metrics[name].append({
            'value': value,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        })

    def get_metrics(self, name: str) -> list:
        """
        Get recorded metrics for a name.

        Args:
            name: Metric name

        Returns:
            List of metric records
        """
        return self.metrics.get(name, [])

    def get_statistics(self, name: str) -> Dict[str, float]:
        """
        Get statistics for a metric.

        Args:
            name: Metric name

        Returns:
            Dictionary with min, max, avg, count
        """
        values = [m['value'] for m in self.metrics.get(name, [])]

        if not values:
            return {'min': 0, 'max': 0, 'avg': 0, 'count': 0}

        return {
            'min': min(values),
            'max': max(values),
            'avg': sum(values) / len(values),
            'count': len(values),
            'latest': values[-1]
        }

    def get_all_statistics(self) -> Dict[str, Dict[str, float]]:
        """
        Get statistics for all metrics.

        Returns:
            Dictionary of metric statistics
        """
        return {
            name: self.get_statistics(name)
            for name in self.metrics.keys()
        }

    def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get current system metrics.

        Returns:
            Dictionary with CPU, memory, disk usage
        """
        try:
            return {
                'cpu_percent': self.process.cpu_percent(interval=0.1),
                'memory_mb': self.process.memory_info().rss / 1024 / 1024,
                'memory_percent': self.process.memory_percent(),
                'num_threads': self.process.num_threads(),
                'num_fds': self.process.num_fds() if hasattr(self.process, 'num_fds') else None,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting system metrics: {e}")
            return {}

    def clear_metrics(self, name: Optional[str] = None):
        """
        Clear recorded metrics.

        Args:
            name: Metric name (clears all if None)
        """
        if name:
            self.metrics[name] = []
        else:
            self.metrics.clear()

    def export_metrics(self, filepath: str):
        """
        Export metrics to JSON file.

        Args:
            filepath: Path to save metrics
        """
        with open(filepath, 'w') as f:
            json.dump(dict(self.metrics), f, indent=2)
        logger.info(f"Metrics exported to {filepath}")


def monitor_performance(metric_name: Optional[str] = None, monitor: Optional[PerformanceMonitor] = None):
    """
    Decorator to monitor function performance.

    Args:
        metric_name: Name for the metric (uses function name if not provided)
        monitor: PerformanceMonitor instance (creates new if not provided)

    Returns:
        Decorated function
    """
    if monitor is None:
        monitor = PerformanceMonitor()

    def decorator(func: Callable):
        name = metric_name or f"{func.__module__}.{func.__name__}"

        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 / 1024

            try:
                result = func(*args, **kwargs)
                success = True
                error = None
            except Exception as e:
                success = False
                error = str(e)
                raise
            finally:
                end_time = time.time()
                end_memory = psutil.Process().memory_info().rss / 1024 / 1024

                duration = end_time - start_time
                memory_delta = end_memory - start_memory

                # Record metrics
                monitor.record_metric(
                    f"{name}.duration",
                    duration,
                    {
                        'success': success,
                        'error': error,
                        'memory_delta_mb': memory_delta
                    }
                )

                if duration > 1.0:  # Log slow operations
                    logger.warning(
                        f"Slow operation: {name} took {duration:.2f}s "
                        f"(memory: {memory_delta:+.2f}MB)"
                    )
                else:
                    logger.debug(f"{name} completed in {duration:.2f}s")

            return result

        # Add methods to access metrics
        wrapper.get_stats = lambda: monitor.get_statistics(f"{name}.duration")
        wrapper.get_metrics = lambda: monitor.get_metrics(f"{name}.duration")
        wrapper.clear_stats = lambda: monitor.clear_metrics(f"{name}.duration")

        return wrapper

    return decorator


class QueryPerformanceTracker:
    """Track performance of database queries."""

    def __init__(self):
        """Initialize query tracker."""
        self.queries = []
        self.slow_query_threshold = 1.0  # seconds

    def record_query(
        self,
        query: str,
        duration: float,
        result_count: int = 0,
        success: bool = True,
        error: Optional[str] = None
    ):
        """
        Record a database query.

        Args:
            query: Query string
            duration: Query duration in seconds
            result_count: Number of results returned
            success: Whether query succeeded
            error: Error message if failed
        """
        record = {
            'query': query[:200],  # Truncate long queries
            'duration': duration,
            'result_count': result_count,
            'success': success,
            'error': error,
            'timestamp': datetime.now().isoformat(),
            'is_slow': duration > self.slow_query_threshold
        }

        self.queries.append(record)

        # Log slow queries
        if record['is_slow']:
            logger.warning(
                f"Slow query detected ({duration:.2f}s): {query[:100]}..."
            )

    def get_slow_queries(self) -> list:
        """Get all slow queries."""
        return [q for q in self.queries if q['is_slow']]

    def get_statistics(self) -> Dict[str, Any]:
        """Get query statistics."""
        if not self.queries:
            return {
                'total_queries': 0,
                'avg_duration': 0,
                'slow_queries': 0,
                'failed_queries': 0
            }

        durations = [q['duration'] for q in self.queries]
        return {
            'total_queries': len(self.queries),
            'avg_duration': sum(durations) / len(durations),
            'min_duration': min(durations),
            'max_duration': max(durations),
            'slow_queries': len(self.get_slow_queries()),
            'failed_queries': len([q for q in self.queries if not q['success']])
        }

    def export_report(self, filepath: str):
        """
        Export query report.

        Args:
            filepath: Path to save report
        """
        report = {
            'statistics': self.get_statistics(),
            'slow_queries': self.get_slow_queries(),
            'recent_queries': self.queries[-50:]  # Last 50 queries
        }

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)

        logger.info(f"Query report exported to {filepath}")


# Global instances
global_performance_monitor = PerformanceMonitor()
global_query_tracker = QueryPerformanceTracker()


if __name__ == "__main__":
    # Test performance monitoring
    logging.basicConfig(level=logging.DEBUG)

    monitor = PerformanceMonitor()

    @monitor_performance(monitor=monitor)
    def test_function(sleep_time=0.5):
        """Test function that sleeps."""
        time.sleep(sleep_time)
        return "Done"

    print("Testing Performance Monitor...")

    # Run test function multiple times
    for i in range(3):
        result = test_function(sleep_time=0.3 * (i + 1))
        print(f"Call {i + 1}: {result}")

    # Get statistics
    print("\nStatistics:")
    print(json.dumps(monitor.get_all_statistics(), indent=2))

    print("\nSystem Metrics:")
    print(json.dumps(monitor.get_system_metrics(), indent=2))
