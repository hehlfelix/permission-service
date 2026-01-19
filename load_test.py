#!/usr/bin/env python3
"""
Load testing script for the permission-service.
Uses asyncio + aiohttp for high concurrency.

Usage:
    python load_test.py [--url BASE_URL] [--duration SECONDS] [--concurrency N]

Requirements:
    pip install aiohttp
"""

import asyncio
import argparse
import random
import time
from dataclasses import dataclass, field
from typing import List
import statistics

try:
    import aiohttp
except ImportError:
    print("Please install aiohttp: pip install aiohttp")
    exit(1)


@dataclass
class Stats:
    """Collects request statistics."""
    success: int = 0
    errors: int = 0
    latencies: List[float] = field(default_factory=list)
    error_messages: List[str] = field(default_factory=list)


# Data ranges from populate.py
USER_IDS = tuple(range(1, 201))           # 200 users
MASTER_DATA_TYPE_IDS = tuple(range(1, 1501))  # 1500 master data types
LAB_IDS = tuple(f"{i:04d}" for i in range(10000))  # 4-digit lab IDs like "0025"


def random_endpoint() -> str:
    """Generate a random endpoint with valid IDs."""
    user_id = random.choice(USER_IDS)
    choice = random.randint(0, 5)
    if choice == 0:
        return "/hello"
    elif choice == 1:
        return f"/users/{user_id}/master-data-types"
    elif choice == 2:
        mdt_id = random.choice(MASTER_DATA_TYPE_IDS)
        return f"/users/{user_id}/master-data-types/{mdt_id}"
    elif choice == 3:
        lab_id = random.choice(LAB_IDS)
        return f"/users/{user_id}/labs/{lab_id}"
    elif choice == 4:
        return "/reference-data/master-data-types"
    else:
        return "/reference-data/labs"


async def make_request(session: aiohttp.ClientSession, url: str, stats: Stats):
    """Make a single request and record stats."""
    start = time.perf_counter()
    try:
        async with session.get(url) as response:
            await response.read()
            elapsed = time.perf_counter() - start
            if response.status == 200:
                stats.success += 1
                stats.latencies.append(elapsed * 1000)  # ms
            else:
                stats.errors += 1
                stats.error_messages.append(f"HTTP {response.status}")
    except Exception as e:
        elapsed = time.perf_counter() - start
        stats.errors += 1
        stats.error_messages.append(str(e)[:50])


async def worker(session: aiohttp.ClientSession, base_url: str, stats: Stats,
                 stop_event: asyncio.Event, endpoint_idx: int):
    """Worker that continuously makes requests until stopped."""
    while not stop_event.is_set():
        url = f"{base_url}{random_endpoint()}"
        await make_request(session, url, stats)


async def run_load_test(base_url: str, duration: int, concurrency: int):
    """Run the load test."""
    stats = Stats()
    stop_event = asyncio.Event()

    # Connection pool settings
    connector = aiohttp.TCPConnector(limit=concurrency, limit_per_host=concurrency)
    timeout = aiohttp.ClientTimeout(total=30)

    print(f"Load Testing: {base_url}")
    print(f"Duration: {duration}s | Concurrency: {concurrency}")
    print(f"Endpoints: /hello, /reference-data/master-data-types, /reference-data/labs,")
    print(f"           /users/{{1-200}}/master-data-types, /users/{{1-200}}/master-data-types/{{1-1500}},")
    print(f"           /users/{{1-200}}/labs/{{0000-9999}}")
    print("-" * 60)

    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        # Warm up - single request to check connectivity
        try:
            async with session.get(f"{base_url}/hello") as resp:
                if resp.status != 200:
                    print(f"Warning: /hello returned {resp.status}")
        except Exception as e:
            print(f"Error connecting to {base_url}: {e}")
            print("Make sure the service is running!")
            return

        print("Starting load test...")
        start_time = time.perf_counter()

        # Create workers
        workers = [
            asyncio.create_task(worker(session, base_url, stats, stop_event, i))
            for i in range(concurrency)
        ]

        # Progress updates
        while time.perf_counter() - start_time < duration:
            await asyncio.sleep(1)
            elapsed = time.perf_counter() - start_time
            total = stats.success + stats.errors
            rps = total / elapsed if elapsed > 0 else 0
            print(f"  {elapsed:.0f}s: {total} requests, {rps:.1f} req/s, {stats.errors} errors")

        # Stop workers
        stop_event.set()
        await asyncio.gather(*workers, return_exceptions=True)

        total_time = time.perf_counter() - start_time

    # Print results
    print("-" * 60)
    print("RESULTS")
    print("-" * 60)

    total_requests = stats.success + stats.errors
    rps = total_requests / total_time

    print(f"Total Requests:    {total_requests}")
    print(f"Successful:        {stats.success}")
    print(f"Errors:            {stats.errors}")
    print(f"Duration:          {total_time:.2f}s")
    print(f"Requests/sec:      {rps:.2f}")

    if stats.latencies:
        print(f"\nLatency (ms):")
        print(f"  Min:    {min(stats.latencies):.2f}")
        print(f"  Max:    {max(stats.latencies):.2f}")
        print(f"  Mean:   {statistics.mean(stats.latencies):.2f}")
        print(f"  Median: {statistics.median(stats.latencies):.2f}")
        if len(stats.latencies) > 1:
            print(f"  StdDev: {statistics.stdev(stats.latencies):.2f}")
        # Percentiles
        sorted_lat = sorted(stats.latencies)
        p95_idx = int(len(sorted_lat) * 0.95)
        p99_idx = int(len(sorted_lat) * 0.99)
        print(f"  P95:    {sorted_lat[p95_idx]:.2f}")
        print(f"  P99:    {sorted_lat[p99_idx]:.2f}")

    if stats.error_messages:
        unique_errors = {}
        for msg in stats.error_messages:
            unique_errors[msg] = unique_errors.get(msg, 0) + 1
        print(f"\nError breakdown:")
        for msg, count in sorted(unique_errors.items(), key=lambda x: -x[1])[:5]:
            print(f"  {count}x: {msg}")

    print("-" * 60)
    print(f">>> Throughput: ~{rps:.0f} requests/second <<<")
    print("-" * 60)


def main():
    parser = argparse.ArgumentParser(description="Load test the permission-service")
    parser.add_argument("--url", default="http://localhost:8080",
                        help="Base URL (default: http://localhost:8080)")
    parser.add_argument("--duration", type=int, default=10,
                        help="Test duration in seconds (default: 10)")
    parser.add_argument("--concurrency", type=int, default=50,
                        help="Number of concurrent connections (default: 50)")
    args = parser.parse_args()

    asyncio.run(run_load_test(args.url, args.duration, args.concurrency))


if __name__ == "__main__":
    main()