#!/usr/bin/env python3
"""
Example 2: Automated Monitoring with SikuliX

This example demonstrates how to:
1. Run multiple SikuliX scripts for monitoring
2. Collect results in JSON format
3. Log results to a file
4. Send alerts on failures
"""

import json
import sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sikulix_client import SikulixCLI


def monitor_scripts(scripts, log_file="monitoring.log"):
    """
    Run multiple monitoring scripts and log results

    Args:
        scripts: List of script paths to monitor
        log_file: Path to log file
    """
    client = SikulixCLI(output_format="json")

    results = []
    failed_scripts = []

    print("SikuliX Monitoring Script")
    print("=" * 50)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Scripts to monitor: {len(scripts)}")
    print()

    for script in scripts:
        print(f"Running: {script}... ", end="", flush=True)

        result = client.run_script(
            script_path=script,
            console=True,
            timeout=60  # 60 second timeout
        )

        results.append({
            "script": script,
            "timestamp": result["timestamp"],
            "status": result["status"],
            "exitCode": result["exitCode"],
            "duration": result.get("duration", 0)
        })

        if result["exitCode"] == 0:
            print(f"✓ OK ({result.get('duration', 0):.2f}s)")
        else:
            print(f"✗ FAILED (exit code: {result['exitCode']})")
            failed_scripts.append(script)

    # Write results to log file
    with open(log_file, "a") as f:
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "total_scripts": len(scripts),
            "failed_count": len(failed_scripts),
            "results": results
        }
        f.write(json.dumps(log_entry) + "\n")

    # Summary
    print()
    print("Summary")
    print("-" * 50)
    print(f"Total scripts: {len(scripts)}")
    print(f"Successful: {len(scripts) - len(failed_scripts)}")
    print(f"Failed: {len(failed_scripts)}")

    if failed_scripts:
        print()
        print("Failed scripts:")
        for script in failed_scripts:
            print(f"  - {script}")

        # Send alert (example)
        send_alert(failed_scripts)
        return 1

    return 0


def send_alert(failed_scripts):
    """
    Send alert for failed scripts
    (Example - implement with email, Slack, etc.)
    """
    print()
    print("ALERT: Sending notification...")
    print(f"Failed scripts: {', '.join(failed_scripts)}")

    # Example: Write to alert file
    with open("alerts.log", "a") as f:
        f.write(f"{datetime.now().isoformat()} - FAILED: {failed_scripts}\n")


if __name__ == "__main__":
    # Example monitoring scripts
    monitoring_scripts = [
        "checks/login_check.sikuli",
        "checks/dashboard_check.sikuli",
        "checks/api_health_check.sikuli"
    ]

    # Override with command line arguments if provided
    if len(sys.argv) > 1:
        monitoring_scripts = sys.argv[1:]

    exit_code = monitor_scripts(monitoring_scripts)
    sys.exit(exit_code)
