#!/usr/bin/env python3
"""
Example 3: SikuliX Server API Usage

This example demonstrates:
1. Connecting to SikuliX server
2. Listing available scripts
3. Running scripts via REST API
4. Monitoring task status
5. Managing execution queue
"""

import json
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sikulix_client import SikulixServer


def main():
    # Connect to server
    server = SikulixServer(base_url="http://localhost:50001")

    print("SikuliX Server API Example")
    print("=" * 50)
    print()

    # 1. List available groups
    print("1. Listing groups...")
    groups = server.list_groups()
    print(json.dumps(groups, indent=2))
    print()

    # 2. List available scripts
    print("2. Listing scripts...")
    scripts = server.list_scripts()
    print(json.dumps(scripts, indent=2))
    print()

    if not scripts or "error" in scripts:
        print("No scripts available or error occurred")
        return 1

    # 3. Get script information
    script_name = scripts[0]["name"] if scripts else None
    if script_name:
        print(f"3. Getting info for script: {script_name}")
        script_info = server.get_script(script_name)
        print(json.dumps(script_info, indent=2))
        print()

    # 4. Run script asynchronously
    print("4. Running script asynchronously...")
    task = server.run_script_async(
        script_name=script_name,
        args=["arg1", "arg2"]
    )
    print(json.dumps(task, indent=2))
    task_id = task.get("id")
    print()

    # 5. Monitor task status
    if task_id:
        print(f"5. Monitoring task {task_id}...")
        while True:
            status = server.get_task(task_id)
            current_status = status.get("status")

            print(f"   Status: {current_status}")

            if current_status in ["FINISHED", "FAILED", "CANCELED"]:
                print()
                print("   Final result:")
                print(json.dumps(status, indent=2))
                break

            time.sleep(1)
        print()

    # 6. Run script synchronously (waits for completion)
    print("6. Running script synchronously...")
    result = server.run_script_sync(
        script_name=script_name,
        args=["test"]
    )
    print(json.dumps(result, indent=2))
    print()

    # 7. List all tasks
    print("7. Listing all tasks...")
    all_tasks = server.list_tasks()
    print(json.dumps(all_tasks, indent=2))
    print()

    # 8. Server control examples
    print("8. Server control operations:")

    # Pause execution
    print("   - Pausing execution...")
    pause_result = server.pause_execution()
    print(f"     {pause_result}")

    # Resume execution
    print("   - Resuming execution...")
    resume_result = server.resume_execution()
    print(f"     {resume_result}")
    print()

    print("Example completed successfully!")
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
