"""
Lightweight local load-test script for AI LearnPath API.
Run ONLY against a local server (never against production).
Usage: python scripts/load_test.py --url http://127.0.0.1:5000 --requests 50 --concurrency 5
"""
import argparse
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests


def hit_endpoint(base_url: str, path: str) -> tuple[int, float]:
    start = time.perf_counter()
    resp = requests.get(f"{base_url.rstrip('/')}{path}", timeout=10)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return resp.status_code, elapsed_ms


def main():
    parser = argparse.ArgumentParser(description="Local load test for AI LearnPath")
    parser.add_argument("--url", default="http://127.0.0.1:5000")
    parser.add_argument("--path", default="/api/health")
    parser.add_argument("--requests", type=int, default=40)
    parser.add_argument("--concurrency", type=int, default=4)
    args = parser.parse_args()

    if "onrender.com" in args.url or "vercel.app" in args.url:
        raise SystemExit("Refusing to run load test against a production URL.")

    latencies = []
    statuses = {}
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(hit_endpoint, args.url, args.path) for _ in range(args.requests)]
        for fut in as_completed(futures):
            code, ms = fut.result()
            statuses[code] = statuses.get(code, 0) + 1
            latencies.append(ms)

    latencies.sort()
    p95 = latencies[int(0.95 * (len(latencies) - 1))] if latencies else 0.0
    print(f"Requests: {args.requests}, Concurrency: {args.concurrency}")
    print(f"Status codes: {statuses}")
    print(f"Avg: {statistics.mean(latencies):.1f}ms | Median: {statistics.median(latencies):.1f}ms | P95: {p95:.1f}ms")


if __name__ == "__main__":
    main()
