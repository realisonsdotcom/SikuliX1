#!/usr/bin/env python3
"""
Example 4: Batch Processing with SikuliX

This example demonstrates:
1. Processing multiple tasks in parallel using server mode
2. Queue management
3. Result aggregation
4. Error handling and retries
"""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sikulix_client import SikulixServer


class BatchProcessor:
    """Batch script processor using SikuliX server"""

    def __init__(self, server_url="http://localhost:50001"):
        self.server = SikulixServer(base_url=server_url)
        self.results = []

    def submit_task(self, script_name, args=None):
        """Submit a script for async execution"""
        task = self.server.run_script_async(script_name, args=args)
        if "error" in task:
            return None
        return task.get("id")

    def wait_for_task(self, task_id, poll_interval=1, timeout=300):
        """Wait for a task to complete"""
        start_time = time.time()

        while time.time() - start_time < timeout:
            status = self.server.get_task(task_id)

            if "error" in status:
                return {"error": status["error"], "task_id": task_id}

            current_status = status.get("status")

            if current_status in ["FINISHED", "FAILED", "CANCELED"]:
                return status

            time.sleep(poll_interval)

        # Timeout
        return {
            "error": f"Task {task_id} timed out after {timeout}s",
            "task_id": task_id,
            "status": "TIMEOUT"
        }

    def process_batch(self, tasks, max_workers=5):
        """
        Process a batch of tasks

        Args:
            tasks: List of (script_name, args) tuples
            max_workers: Max concurrent workers
        """
        print(f"Batch Processing: {len(tasks)} tasks")
        print("=" * 50)
        print()

        # Submit all tasks
        print("Submitting tasks...")
        task_ids = []
        for i, (script_name, args) in enumerate(tasks, 1):
            print(f"  [{i}/{len(tasks)}] {script_name}... ", end="", flush=True)
            task_id = self.submit_task(script_name, args)
            if task_id:
                task_ids.append((task_id, script_name, args))
                print(f"✓ (task_id: {task_id})")
            else:
                print("✗ Failed to submit")

        print()
        print(f"Submitted {len(task_ids)} tasks successfully")
        print()

        # Wait for all tasks using thread pool
        print("Waiting for completion...")
        results = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit wait jobs
            future_to_task = {
                executor.submit(self.wait_for_task, task_id): (task_id, script_name, args)
                for task_id, script_name, args in task_ids
            }

            # Process as they complete
            for future in as_completed(future_to_task):
                task_id, script_name, args = future_to_task[future]

                try:
                    result = future.result()
                    results.append({
                        "task_id": task_id,
                        "script": script_name,
                        "args": args,
                        "status": result.get("status"),
                        "exitCode": result.get("exitCode"),
                        "error": result.get("error")
                    })

                    status_symbol = "✓" if result.get("exitCode") == 0 else "✗"
                    print(f"  {status_symbol} Task {task_id} ({script_name}): {result.get('status')}")

                except Exception as e:
                    results.append({
                        "task_id": task_id,
                        "script": script_name,
                        "args": args,
                        "error": str(e),
                        "status": "ERROR"
                    })
                    print(f"  ✗ Task {task_id} ({script_name}): ERROR - {e}")

        print()
        self.results = results
        return results

    def print_summary(self):
        """Print execution summary"""
        print("Execution Summary")
        print("=" * 50)

        total = len(self.results)
        successful = sum(1 for r in self.results if r.get("exitCode") == 0)
        failed = sum(1 for r in self.results if r.get("exitCode") != 0 or r.get("error"))

        print(f"Total tasks: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Success rate: {(successful/total*100) if total > 0 else 0:.1f}%")
        print()

        if failed > 0:
            print("Failed tasks:")
            for result in self.results:
                if result.get("exitCode") != 0 or result.get("error"):
                    print(f"  - {result['script']} (task {result['task_id']})")
                    if result.get("error"):
                        print(f"    Error: {result['error']}")

        return successful == total


def main():
    # Example batch of tasks
    tasks = [
        ("test1.sikuli", ["arg1"]),
        ("test2.sikuli", ["arg2", "arg3"]),
        ("validation.sikuli", None),
        ("report.sikuli", ["monthly"]),
        ("cleanup.sikuli", None),
    ]

    processor = BatchProcessor()

    try:
        results = processor.process_batch(tasks, max_workers=3)

        # Print summary
        print()
        all_successful = processor.print_summary()

        # Save results to file
        output_file = "batch_results.json"
        with open(output_file, "w") as f:
            json.dump({
                "timestamp": time.time(),
                "tasks": results
            }, f, indent=2)

        print()
        print(f"Results saved to: {output_file}")

        return 0 if all_successful else 1

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
