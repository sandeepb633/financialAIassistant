"""Benchmark script for Financial GraphRAG system performance."""

import sys
import time
import logging
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List
import psutil
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from src.graphrag_engine.query_engine import QueryEngine
from src.data_ingestion.data_aggregator import DataAggregator
from src.utils.performance_monitor import PerformanceMonitor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SystemBenchmark:
    """Comprehensive system benchmark."""

    def __init__(self):
        """Initialize benchmark."""
        self.monitor = PerformanceMonitor()
        self.results = {}

    def benchmark_database_operations(self):
        """Benchmark database operations."""
        logger.info("Benchmarking database operations...")

        connector = Neo4jConnector()
        results = {}

        # Test 1: Simple read query
        query_times = []
        for _ in range(10):
            start = time.time()
            connector.execute_query("MATCH (c:Company) RETURN c LIMIT 10")
            query_times.append(time.time() - start)

        results['simple_read_avg'] = sum(query_times) / len(query_times)
        results['simple_read_min'] = min(query_times)
        results['simple_read_max'] = max(query_times)

        # Test 2: Complex aggregation query
        query = """
        MATCH (c:Company)<-[:MENTIONS]-(n:News)
        RETURN c.symbol, count(n) as count
        ORDER BY count DESC
        LIMIT 10
        """

        start = time.time()
        result = connector.execute_query(query)
        results['complex_aggregation'] = time.time() - start
        results['aggregation_result_count'] = len(result)

        # Test 3: Graph traversal
        query = """
        MATCH (c:Company)-[:BELONGS_TO]->(s:Sector)
        RETURN c.symbol, s.name
        LIMIT 20
        """

        start = time.time()
        result = connector.execute_query(query)
        results['graph_traversal'] = time.time() - start
        results['traversal_result_count'] = len(result)

        connector.close()

        logger.info(f"Database operations benchmark complete: {results}")
        self.results['database'] = results

    def benchmark_query_engine(self):
        """Benchmark GraphRAG query engine."""
        logger.info("Benchmarking query engine...")

        connector = Neo4jConnector()
        query_engine = QueryEngine(connector)
        results = {}

        test_queries = [
            "What companies are in the technology sector?",
            "Show me news about Apple",
            "What's the market sentiment?",
            "Which companies have positive news?",
            "Show me companies with recent events"
        ]

        query_times = []
        successful_queries = 0

        for query in test_queries:
            try:
                start = time.time()
                result = query_engine.execute_query(query)
                duration = time.time() - start

                query_times.append(duration)
                successful_queries += 1

                logger.info(f"Query '{query[:40]}...' executed in {duration:.2f}s")
            except Exception as e:
                logger.error(f"Query failed: {query} - {e}")

        results['total_queries'] = len(test_queries)
        results['successful_queries'] = successful_queries
        results['avg_query_time'] = sum(query_times) / len(query_times) if query_times else 0
        results['min_query_time'] = min(query_times) if query_times else 0
        results['max_query_time'] = max(query_times) if query_times else 0

        connector.close()

        logger.info(f"Query engine benchmark complete: {results}")
        self.results['query_engine'] = results

    def benchmark_data_ingestion(self):
        """Benchmark data ingestion performance."""
        logger.info("Benchmarking data ingestion...")

        aggregator = DataAggregator()
        results = {}

        test_symbols = ['AAPL', 'MSFT', 'GOOGL']
        ingestion_times = []

        for symbol in test_symbols:
            try:
                start = time.time()
                data = aggregator.collect_company_data(symbol)
                duration = time.time() - start

                ingestion_times.append(duration)

                logger.info(f"Data for {symbol} collected in {duration:.2f}s")
            except Exception as e:
                logger.error(f"Data collection failed for {symbol}: {e}")

        results['symbols_tested'] = len(test_symbols)
        results['avg_ingestion_time'] = sum(ingestion_times) / len(ingestion_times) if ingestion_times else 0
        results['min_ingestion_time'] = min(ingestion_times) if ingestion_times else 0
        results['max_ingestion_time'] = max(ingestion_times) if ingestion_times else 0
        results['total_time'] = sum(ingestion_times)

        logger.info(f"Data ingestion benchmark complete: {results}")
        self.results['data_ingestion'] = results

    def benchmark_system_resources(self):
        """Benchmark system resource usage."""
        logger.info("Benchmarking system resources...")

        process = psutil.Process(os.getpid())

        results = {
            'cpu_percent': process.cpu_percent(interval=1.0),
            'memory_mb': process.memory_info().rss / 1024 / 1024,
            'memory_percent': process.memory_percent(),
            'num_threads': process.num_threads(),
            'system_cpu_percent': psutil.cpu_percent(interval=1.0),
            'system_memory_percent': psutil.virtual_memory().percent,
            'disk_usage_percent': psutil.disk_usage('/').percent
        }

        logger.info(f"System resources: {results}")
        self.results['system_resources'] = results

    def benchmark_concurrent_load(self):
        """Benchmark system under concurrent load."""
        logger.info("Benchmarking concurrent load...")

        from concurrent.futures import ThreadPoolExecutor, as_completed

        connector = Neo4jConnector()
        num_concurrent = 20
        num_queries_per_thread = 5

        def run_queries():
            """Run multiple queries."""
            times = []
            for _ in range(num_queries_per_thread):
                start = time.time()
                connector.execute_query("MATCH (c:Company) RETURN c LIMIT 5")
                times.append(time.time() - start)
            return times

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=num_concurrent) as executor:
            futures = [executor.submit(run_queries) for _ in range(num_concurrent)]
            all_times = []
            for future in as_completed(futures):
                all_times.extend(future.result())

        total_duration = time.time() - start_time
        total_queries = num_concurrent * num_queries_per_thread

        results = {
            'concurrent_threads': num_concurrent,
            'queries_per_thread': num_queries_per_thread,
            'total_queries': total_queries,
            'total_duration': total_duration,
            'queries_per_second': total_queries / total_duration,
            'avg_query_time': sum(all_times) / len(all_times),
            'min_query_time': min(all_times),
            'max_query_time': max(all_times)
        }

        connector.close()

        logger.info(f"Concurrent load benchmark complete: {results}")
        self.results['concurrent_load'] = results

    def run_all_benchmarks(self):
        """Run all benchmarks."""
        print("\n" + "="*70)
        print("FINANCIAL GRAPHRAG SYSTEM BENCHMARK")
        print("="*70)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        try:
            self.benchmark_database_operations()
            print("✓ Database operations benchmark completed")

            self.benchmark_query_engine()
            print("✓ Query engine benchmark completed")

            self.benchmark_data_ingestion()
            print("✓ Data ingestion benchmark completed")

            self.benchmark_concurrent_load()
            print("✓ Concurrent load benchmark completed")

            self.benchmark_system_resources()
            print("✓ System resources benchmark completed")

        except Exception as e:
            logger.error(f"Benchmark error: {e}")
            raise

        print("\n" + "="*70)
        print("BENCHMARK COMPLETE")
        print("="*70)

    def generate_report(self, filepath: str = None):
        """Generate benchmark report."""
        if filepath is None:
            filepath = Path(__file__).parent.parent / 'reports' / 'benchmark_report.json'

        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        report = {
            'benchmark_date': datetime.now().isoformat(),
            'results': self.results,
            'summary': self._generate_summary()
        }

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)

        logger.info(f"Benchmark report saved to {filepath}")

        # Generate markdown report
        md_filepath = filepath.with_suffix('.md')
        self._generate_markdown_report(md_filepath, report)

        return filepath

    def _generate_summary(self) -> Dict:
        """Generate benchmark summary."""
        summary = {}

        if 'database' in self.results:
            db = self.results['database']
            summary['avg_query_time'] = db.get('simple_read_avg', 0)

        if 'query_engine' in self.results:
            qe = self.results['query_engine']
            summary['query_success_rate'] = (
                qe.get('successful_queries', 0) / qe.get('total_queries', 1)
            )

        if 'concurrent_load' in self.results:
            cl = self.results['concurrent_load']
            summary['queries_per_second'] = cl.get('queries_per_second', 0)

        if 'system_resources' in self.results:
            sr = self.results['system_resources']
            summary['memory_usage_mb'] = sr.get('memory_mb', 0)

        return summary

    def _generate_markdown_report(self, filepath: Path, report: Dict):
        """Generate markdown benchmark report."""
        lines = [
            "# Financial GraphRAG System - Benchmark Report",
            "",
            f"**Date:** {report['benchmark_date']}",
            "",
            "## Summary",
            ""
        ]

        summary = report['summary']
        lines.extend([
            f"- **Average Query Time:** {summary.get('avg_query_time', 0):.3f}s",
            f"- **Query Success Rate:** {summary.get('query_success_rate', 0):.1%}",
            f"- **Queries Per Second:** {summary.get('queries_per_second', 0):.2f}",
            f"- **Memory Usage:** {summary.get('memory_usage_mb', 0):.2f} MB",
            "",
            "## Detailed Results",
            ""
        ])

        for category, results in report['results'].items():
            lines.append(f"### {category.replace('_', ' ').title()}")
            lines.append("")
            for key, value in results.items():
                if isinstance(value, float):
                    lines.append(f"- **{key.replace('_', ' ').title()}:** {value:.3f}")
                else:
                    lines.append(f"- **{key.replace('_', ' ').title()}:** {value}")
            lines.append("")

        with open(filepath, 'w') as f:
            f.write('\n'.join(lines))

        logger.info(f"Markdown report saved to {filepath}")

    def print_summary(self):
        """Print benchmark summary to console."""
        print("\n" + "="*70)
        print("BENCHMARK SUMMARY")
        print("="*70)

        summary = self._generate_summary()

        print(f"\nAverage Query Time:    {summary.get('avg_query_time', 0):.3f}s")
        print(f"Query Success Rate:    {summary.get('query_success_rate', 0):.1%}")
        print(f"Queries Per Second:    {summary.get('queries_per_second', 0):.2f}")
        print(f"Memory Usage:          {summary.get('memory_usage_mb', 0):.2f} MB")

        print("\n" + "="*70)


def main():
    """Run benchmark."""
    benchmark = SystemBenchmark()

    try:
        benchmark.run_all_benchmarks()
        report_path = benchmark.generate_report()
        benchmark.print_summary()

        print(f"\n📊 Full report saved to: {report_path}")
        print(f"📄 Markdown report: {report_path.with_suffix('.md')}")

    except Exception as e:
        logger.error(f"Benchmark failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
