import asyncio
import time
import statistics
import uuid
import math
import argparse

import httpx


API_URL = "http://127.0.0.1:8000/analyze"
async def send_request(client, request_number, semaphore, results, scheduled_time):

    delay = scheduled_time - time.perf_counter()

    if delay > 0:
        await asyncio.sleep(delay)

    async with semaphore:

        payload = {
            "call_id": f"LOAD-{uuid.uuid4().hex}",
            "transcript": (
                f"Agent: This is normal customer support call "
                f"number {request_number}."
            )
        }

        start_time = time.perf_counter()

        try:
            response = await client.post(API_URL, json=payload)

            elapsed = time.perf_counter() - start_time
            results["latencies"].append(elapsed)

            if response.status_code == 200:
                results["success"] += 1
            else:
                results["failed"] += 1

        except httpx.RequestError:
            elapsed = time.perf_counter() - start_time
            results["latencies"].append(elapsed)
            results["failed"] += 1


async def run_load_test(total_requests, target_rps, concurrency):

    results = {
        "success": 0,
        "failed": 0,
        "latencies": []
    }

    semaphore = asyncio.Semaphore(concurrency)

    limits = httpx.Limits(
        max_connections=concurrency,
        max_keepalive_connections=concurrency
    )

    async with httpx.AsyncClient(
        limits=limits,
        timeout=30
    ) as client:

        start = time.perf_counter()

        tasks = []

        for i in range(total_requests):

            scheduled_time = start + (i / target_rps)

            tasks.append(
                send_request(
                    client,
                    i,
                    semaphore,
                    results,
                    scheduled_time
                )
            )

        await asyncio.gather(*tasks)

        total_time = time.perf_counter() - start

    latencies = results["latencies"]

    print("\n========== VOXGUARD LOAD TEST ==========")
    print("Total requests:", total_requests)
    print("Target request rate:", target_rps, "requests/sec")
    print("Concurrency:", concurrency)
    print("Successful:", results["success"])
    print("Failed:", results["failed"])
    print("Total duration:", round(total_time, 2), "seconds")

    if latencies:

        sorted_latencies = sorted(latencies)

        def percentile(value):
            index = max(0, math.ceil(value * len(sorted_latencies)) - 1)
            return sorted_latencies[index] * 1000

        print("Average latency:", round(statistics.mean(latencies) * 1000, 2), "ms")
        print("P50 latency:", round(percentile(0.50), 2), "ms")
        print("P95 latency:", round(percentile(0.95), 2), "ms")
        print("P99 latency:", round(percentile(0.99), 2), "ms")

    actual_rps = results["success"] / total_time if total_time else 0

    error_rate = (
        results["failed"] / total_requests * 100
        if total_requests else 0
    )

    print("Actual throughput:", round(actual_rps, 2), "requests/sec")
    print("Error rate:", round(error_rate, 2), "%")
    print("========================================")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--requests", type=int, default=300)
    parser.add_argument("--rps", type=float, default=1.2)
    parser.add_argument("--concurrency", type=int, default=20)

    args = parser.parse_args()

    asyncio.run(
        run_load_test(
            args.requests,
            args.rps,
            args.concurrency
        )
    )