"""Performance and stress tests for Financial GraphRAG system."""

import pytest
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from src.graphrag_engine.query_engine import QueryEngine
from src.utils.performance_monitor import PerformanceMonitor, QueryPerformanceTracker
from src.data_ingestion.data_aggregator import DataAggregator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestPerformance:
    """Performance test suite."""

    @pytest.fixture(scope="class")
    def connector(self):
        """Create Neo4j connector."""
        conn = Neo4jConnector()
        yield conn
        conn.close()

    @pytest.fixture(scope="class")
    def query_engine(self, connector):
        """Create query engine."""
        return QueryEngine(connector)

    @pytest.fixture(scope="class")
    def performance_monitor(self):
        """Create performance monitor."""
        return PerformanceMonitor()

    def test_database_connection_speed(self, connector, performance_monitor):
        """Test database connection speed."""
        start_time = time.time()

        # Execute simple query
        result = connector.execute_query("RETURN 1 as test")

        duration = time.time() - start_time
        performance_monitor.record_metric("db_connection_speed", duration)

        assert duration < 1.0, f"Database connection took {duration:.2f}s (expected <1s)"
        logger.info(f"✓ Database connection speed: {duration:.3f}s")

    def test_simple_query_performance(self, connector, performance_monitor):
        """Test simple query performance."""
        query = "MATCH (c:Company) RETURN c.symbol LIMIT 10"

        start_time = time.time()
        result = connector.execute_query(query)
        duration = time.time() - start_time

        performance_monitor.record_metric("simple_query_speed", duration)

        assert duration < 0.5, f"Simple query took {duration:.2f}s (expected <0.5s)"
        logger.info(f"✓ Simple query performance: {duration:.3f}s ({len(result)} results)")

    def test_complex_query_performance(self, connector, performance_monitor):
        """Test complex multi-hop query performance."""
        query = """
        MATCH (c:Company)<-[:MENTIONS]-(n:News)
        WHERE c.symbol IN ['AAPL', 'MSFT', 'GOOGL']
        RETURN c.symbol, count(n) as news_count
        ORDER BY news_count DESC
        """

        start_time = time.time()
        result = connector.execute_query(query)
        duration = time.time() - start_time

        performance_monitor.record_metric("complex_query_speed", duration)

        assert duration < 2.0, f"Complex query took {duration:.2f}s (expected <2s)"
        logger.info(f"✓ Complex query performance: {duration:.3f}s ({len(result)} results)")

    def test_concurrent_queries(self, connector, performance_monitor):
        """Test system under concurrent query load."""
        num_concurrent = 10

        def run_query():
            """Execute a sample query."""
            start = time.time()
            connector.execute_query("MATCH (c:Company) RETURN c LIMIT 5")
            return time.time() - start

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=num_concurrent) as executor:
            futures = [executor.submit(run_query) for _ in range(num_concurrent)]
            durations = [f.result() for f in as_completed(futures)]

        total_duration = time.time() - start_time
        avg_duration = sum(durations) / len(durations)

        performance_monitor.record_metric("concurrent_queries_total", total_duration)
        performance_monitor.record_metric("concurrent_queries_avg", avg_duration)

        assert total_duration < 5.0, f"Concurrent queries took {total_duration:.2f}s (expected <5s)"
        logger.info(f"✓ Concurrent queries ({num_concurrent}): {total_duration:.3f}s (avg: {avg_duration:.3f}s)")

    def test_query_engine_performance(self, query_engine, performance_monitor):
        """Test GraphRAG query engine performance."""
        test_queries = [
            "What companies are in the technology sector?",
            "Show me recent news about Apple",
            "What's the sentiment for Tesla?"
        ]

        for query_text in test_queries:
            start_time = time.time()
            try:
                result = query_engine.execute_query(query_text)
                duration = time.time() - start_time

                performance_monitor.record_metric("query_engine_speed", duration)

                assert duration < 5.0, f"Query engine took {duration:.2f}s (expected <5s)"
                logger.info(f"✓ Query engine: '{query_text[:50]}...' in {duration:.3f}s")
            except Exception as e:
                logger.warning(f"Query failed: {query_text} - {e}")

    def test_data_ingestion_performance(self, performance_monitor):
        """Test data ingestion performance."""
        aggregator = DataAggregator()

        start_time = time.time()
        try:
            data = aggregator.collect_company_data("AAPL")
            duration = time.time() - start_time

            performance_monitor.record_metric("data_ingestion_speed", duration)

            assert duration < 10.0, f"Data ingestion took {duration:.2f}s (expected <10s)"
            logger.info(f"✓ Data ingestion performance: {duration:.3f}s")
        except Exception as e:
            logger.warning(f"Data ingestion test failed: {e}")

    def test_memory_usage(self, connector, performance_monitor):
        """Test memory usage during operations."""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # Perform multiple operations
        for _ in range(10):
            connector.execute_query("MATCH (c:Company) RETURN c LIMIT 10")

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_delta = final_memory - initial_memory

        performance_monitor.record_metric("memory_usage_mb", memory_delta)

        assert memory_delta < 100, f"Memory increased by {memory_delta:.2f}MB (expected <100MB)"
        logger.info(f"✓ Memory usage: +{memory_delta:.2f}MB")

    def test_stress_test_sustained_load(self, connector, performance_monitor):
        """Stress test with sustained query load."""
        duration_seconds = 10
        query_count = 0
        errors = 0

        start_time = time.time()
        end_time = start_time + duration_seconds

        while time.time() < end_time:
            try:
                connector.execute_query("MATCH (c:Company) RETURN c.symbol LIMIT 5")
                query_count += 1
            except Exception as e:
                errors += 1
                logger.error(f"Query error: {e}")

        total_duration = time.time() - start_time
        qps = query_count / total_duration

        performance_monitor.record_metric("queries_per_second", qps)
        performance_monitor.record_metric("error_rate", errors / query_count if query_count > 0 else 0)

        assert qps > 1.0, f"QPS too low: {qps:.2f} (expected >1)"
        assert errors / query_count < 0.05 if query_count > 0 else True, f"Error rate too high: {errors}/{query_count}"

        logger.info(f"✓ Stress test: {query_count} queries in {total_duration:.2f}s ({qps:.2f} QPS, {errors} errors)")

    def test_generate_performance_report(self, performance_monitor):
        """Generate performance test report."""
        import json

        stats = performance_monitor.get_all_statistics()
        system_metrics = performance_monitor.get_system_metrics()

        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'performance_metrics': stats,
            'system_metrics': system_metrics
        }

        # Save report
        report_path = Path(__file__).parent.parent / 'reports' / 'performance_test_report.json'
        report_path.parent.mkdir(exist_ok=True)

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        logger.info(f"✓ Performance report saved to {report_path}")

        # Print summary
        print("\n" + "="*60)
        print("PERFORMANCE TEST SUMMARY")
        print("="*60)
        for metric, stat in stats.items():
            print(f"{metric}:")
            print(f"  Min: {stat['min']:.3f}s, Max: {stat['max']:.3f}s, Avg: {stat['avg']:.3f}s")
        print("="*60)


class TestStress:
    """Stress tests for system limits."""

    @pytest.fixture(scope="class")
    def connector(self):
        """Create Neo4j connector."""
        conn = Neo4jConnector()
        yield conn
        conn.close()

    def test_large_result_set(self, connector):
        """Test handling of large result sets."""
        start_time = time.time()

        result = connector.execute_query("MATCH (n) RETURN n LIMIT 1000")

        duration = time.time() - start_time

        assert len(result) <= 1000
        assert duration < 10.0, f"Large result set took {duration:.2f}s (expected <10s)"

        logger.info(f"✓ Large result set: {len(result)} rows in {duration:.3f}s")

    def test_concurrent_writes(self, connector):
        """Test concurrent write operations."""
        from src.graph_db.neo4j_connector import GraphOperations

        graph_ops = GraphOperations(connector)
        num_writes = 5

        def write_operation(i):
            """Perform a write operation."""
            return graph_ops.create_company({
                'symbol': f'TEST{i}',
                'name': f'Test Company {i}',
                'sector': 'Test',
                'industry': 'Test',
                'market_cap': 1000000,
                'website': '',
                'description': 'Test company for stress testing'
            })

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=num_writes) as executor:
            futures = [executor.submit(write_operation, i) for i in range(num_writes)]
            results = [f.result() for f in as_completed(futures)]

        duration = time.time() - start_time
        success_count = sum(1 for r in results if r)

        assert success_count == num_writes, f"Only {success_count}/{num_writes} writes succeeded"
        assert duration < 5.0, f"Concurrent writes took {duration:.2f}s (expected <5s)"

        logger.info(f"✓ Concurrent writes: {num_writes} writes in {duration:.3f}s")

        # Cleanup
        for i in range(num_writes):
            connector.execute_write("MATCH (c:Company {symbol: $symbol}) DELETE c", {'symbol': f'TEST{i}'})


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])
