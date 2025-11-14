#!/usr/bin/env python3
"""
Example 5: AI Agent Integration with SikuliX

This example shows how an AI agent can:
1. Analyze task requirements
2. Select appropriate SikuliX scripts
3. Execute scripts with dynamic parameters
4. Interpret results and make decisions
5. Handle errors and retry logic
"""

import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional
sys.path.insert(0, str(Path(__file__).parent.parent))

from sikulix_client import SikulixCLI, SikulixServer


class AIAgent:
    """AI Agent that uses SikuliX for GUI automation"""

    def __init__(self, use_server=False, server_url="http://localhost:50001"):
        """
        Initialize AI Agent

        Args:
            use_server: Use SikuliX server mode (True) or CLI mode (False)
            server_url: Server URL if using server mode
        """
        self.use_server = use_server

        if use_server:
            self.server = SikulixServer(base_url=server_url)
            self.cli = None
        else:
            self.cli = SikulixCLI(output_format="json")
            self.server = None

        self.execution_history = []

    def analyze_task(self, task_description: str) -> Dict:
        """
        Analyze task and determine required scripts
        (In real implementation, this would use LLM/NLP)
        """
        print(f"AI Agent: Analyzing task...")
        print(f"  Task: {task_description}")

        # Simple keyword-based analysis (placeholder for real AI)
        task_lower = task_description.lower()

        scripts = []
        if "login" in task_lower:
            scripts.append(("login.sikuli", []))
        if "navigate" in task_lower or "open" in task_lower:
            scripts.append(("navigate.sikuli", [task_lower.split()[-1]]))
        if "click" in task_lower or "button" in task_lower:
            scripts.append(("click_button.sikuli", []))
        if "verify" in task_lower or "check" in task_lower:
            scripts.append(("verify.sikuli", []))

        # Default: use generic automation script
        if not scripts:
            scripts.append(("generic_automation.sikuli", [task_description]))

        print(f"  Selected {len(scripts)} scripts")
        return {"scripts": scripts, "task": task_description}

    def execute_script(self, script_name: str, args: List[str], retry=3) -> Dict:
        """
        Execute a SikuliX script with retry logic

        Args:
            script_name: Script to execute
            args: Script arguments
            retry: Number of retry attempts
        """
        for attempt in range(retry):
            print(f"  Executing: {script_name} (attempt {attempt + 1}/{retry})")

            try:
                if self.use_server:
                    result = self.server.run_script_sync(script_name, args=args)
                else:
                    result = self.cli.run_script(
                        script_path=script_name,
                        console=True,
                        script_args=args
                    )

                # Check result
                if result.get("exitCode") == 0:
                    print(f"    ✓ Success")
                    return result
                else:
                    print(f"    ✗ Failed (exit code: {result.get('exitCode')})")

                    # Analyze failure
                    if attempt < retry - 1:
                        print(f"    Retrying...")
                        time.sleep(2)  # Wait before retry

            except Exception as e:
                print(f"    ✗ Error: {e}")
                if attempt < retry - 1:
                    time.sleep(2)

        return {"status": "error", "exitCode": -1, "error": "Max retries exceeded"}

    def execute_task(self, task_description: str) -> Dict:
        """
        Execute a complete task

        Args:
            task_description: Natural language task description

        Returns:
            Execution result
        """
        print()
        print("=" * 60)
        print(f"AI Agent: Executing Task")
        print("=" * 60)

        # Analyze task
        analysis = self.analyze_task(task_description)
        scripts = analysis["scripts"]

        print()
        print(f"Execution Plan:")
        for i, (script, args) in enumerate(scripts, 1):
            args_str = f" with args: {args}" if args else ""
            print(f"  {i}. {script}{args_str}")
        print()

        # Execute scripts
        results = []
        for script_name, args in scripts:
            result = self.execute_script(script_name, args)
            results.append({
                "script": script_name,
                "result": result
            })

            # Stop on failure
            if result.get("exitCode") != 0:
                print()
                print(f"AI Agent: Task failed at step {script_name}")
                break

        # Store in history
        task_result = {
            "timestamp": time.time(),
            "task": task_description,
            "results": results,
            "success": all(r["result"].get("exitCode") == 0 for r in results)
        }
        self.execution_history.append(task_result)

        return task_result

    def interpret_result(self, result: Dict) -> str:
        """
        Interpret execution result and provide natural language response
        (In real implementation, this would use LLM)
        """
        if result["success"]:
            return f"Task completed successfully. Executed {len(result['results'])} steps."
        else:
            failed_step = next(
                (r["script"] for r in result["results"] if r["result"].get("exitCode") != 0),
                "unknown"
            )
            return f"Task failed at step: {failed_step}"

    def get_execution_summary(self) -> str:
        """Get summary of execution history"""
        total = len(self.execution_history)
        successful = sum(1 for r in self.execution_history if r["success"])

        return f"""
AI Agent Execution Summary
==========================
Total tasks executed: {total}
Successful: {successful}
Failed: {total - successful}
Success rate: {(successful/total*100) if total > 0 else 0:.1f}%
"""


def main():
    print("AI Agent + SikuliX Integration Example")
    print()

    # Initialize agent
    agent = AIAgent(use_server=False)  # Change to True for server mode

    # Example tasks
    tasks = [
        "Login to the application",
        "Navigate to dashboard and verify status",
        "Click the export button and save report",
        "Verify all data is correct",
    ]

    # Execute tasks
    for task in tasks:
        result = agent.execute_task(task)
        interpretation = agent.interpret_result(result)

        print()
        print(f"AI Agent: {interpretation}")
        print()

        # Save result
        with open(f"task_{len(agent.execution_history)}.json", "w") as f:
            json.dump(result, f, indent=2)

    # Print summary
    print()
    print(agent.get_execution_summary())

    # Overall success
    all_successful = all(r["success"] for r in agent.execution_history)
    return 0 if all_successful else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
