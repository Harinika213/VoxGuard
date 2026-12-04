
import asyncio
import time
import statistics
import uuid

import httpx


API_URL = "http://127.0.0.1:8000/analyze"

TOTAL_REQUESTS = 1000
CONCURRENT_REQUESTS = 50


async def send_request(client, request_number, semaphore, results):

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
            response = await client.post(
                API_URL,
                json=payload
            )

            elapsed = time.perf_counter() - start_time

            results["latencies"].append(elapsed)

            if response.status_code == 200:
                results["success"] += 1
            else:
                results["failed"] += 1
                print(
                    "Failed status:",
                    response.status_code,
                    response.text
                )

        except httpx.RequestError as error:
            results["failed"] += 1
            print("Request error:", repr(error))


async def run_load_test():

    results = {
        "success": 0,
        "failed": 0,
        "latencies": []
    }

    semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

    limits = httpx.Limits(
        max_connections=CONCURRENT_REQUESTS
    )

    async with httpx.AsyncClient(
        limits=limits,
        timeout=30
    ) as client:

        start = time.perf_counter()

        tasks = [
            send_request(client, i, semaphore, results)
            for i in range(TOTAL_REQUESTS)
        ]

        await asyncio.gather(*tasks)

        total_time = time.perf_counter() - start

    latencies = results["latencies"]

    print("\n========== VOXGUARD LOAD TEST ==========")
    print("Total requests:", TOTAL_REQUESTS)
    print("Concurrent requests:", CONCURRENT_REQUESTS)
    print("Successful:", results["success"])
    print("Failed:", results["failed"])
    print("Total time:", round(total_time, 3), "seconds")

    if latencies:

        sorted_latencies = sorted(latencies)

        p95_index = max(
            0,
            int(0.95 * len(sorted_latencies)) - 1
        )

        print(
            "Average latency:",
            round(statistics.mean(latencies) * 1000, 2),
            "ms"
        )

        print(
            "P95 latency:",
            round(sorted_latencies[p95_index] * 1000, 2),
            "ms"
        )

        print(
            "Throughput:",
            round(results["success"] / total_time, 2),
            "requests/second"
        )

    print("========================================")


if __name__ == "__main__":
    asyncio.run(run_load_test())
