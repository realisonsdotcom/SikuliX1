#!/usr/bin/env python3
"""
SikuliX AI-friendly Python Client
Copyright (c) 2025 - MIT License

This module provides both a CLI interface and a Python API
for interacting with SikuliX, with full JSON support.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import requests


class SikulixCLI:
    """SikuliX CLI wrapper with AI-friendly interface"""

    def __init__(
        self,
        jar_path: Optional[str] = None,
        java_cmd: str = "java",
        output_format: str = "json"
    ):
        """
        Initialize SikuliX CLI client

        Args:
            jar_path: Path to SikuliX JAR file (default: SIKULIX_JAR env or ./sikulix.jar)
            java_cmd: Java command (default: java)
            output_format: Output format: json or text (default: json)
        """
        self.jar_path = jar_path or os.getenv("SIKULIX_JAR", "sikulix.jar")
        self.java_cmd = java_cmd
        self.output_format = output_format

        if not Path(self.jar_path).exists():
            raise FileNotFoundError(f"SikuliX JAR not found: {self.jar_path}")

    def _execute(
        self,
        args: List[str],
        capture_output: bool = True,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute SikuliX command

        Args:
            args: Command arguments
            capture_output: Capture stdout/stderr
            timeout: Command timeout in seconds

        Returns:
            Dictionary with execution results
        """
        cmd = [self.java_cmd, "-jar", self.jar_path] + args
        start_time = time.time()

        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                timeout=timeout,
                check=False
            )

            duration = time.time() - start_time

            return {
                "status": "success" if result.returncode == 0 else "error",
                "exitCode": result.returncode,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "duration": round(duration, 3),
                "stdout": result.stdout if capture_output else None,
                "stderr": result.stderr if capture_output else None,
                "command": " ".join(cmd)
            }

        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            return {
                "status": "timeout",
                "exitCode": -1,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "duration": round(duration, 3),
                "error": f"Command timed out after {timeout} seconds",
                "command": " ".join(cmd)
            }

        except Exception as e:
            duration = time.time() - start_time
            return {
                "status": "error",
                "exitCode": -1,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "duration": round(duration, 3),
                "error": str(e),
                "command": " ".join(cmd)
            }

    def run_script(
        self,
        script_path: str,
        console: bool = True,
        debug_level: Optional[int] = None,
        quiet: bool = False,
        verbose: bool = False,
        logfile: Optional[str] = None,
        userlog: Optional[str] = None,
        script_args: Optional[List[str]] = None,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Run a SikuliX script

        Args:
            script_path: Path to .sikuli script
            console: Output to console
            debug_level: Debug level (1-3)
            quiet: Quiet mode
            verbose: Verbose mode
            logfile: Log file path
            userlog: User log file path
            script_args: Arguments to pass to script
            timeout: Execution timeout in seconds

        Returns:
            Dictionary with execution results
        """
        args = ["--run", script_path]

        if console:
            args.append("--console")
        if debug_level is not None:
            args.extend(["--debug", str(debug_level)])
        if quiet:
            args.append("--quiet")
        if verbose:
            args.append("--verbose")
        if logfile:
            args.extend(["--logfile", logfile])
        if userlog:
            args.extend(["--userlog", userlog])
        if script_args:
            args.extend(script_args)

        result = self._execute(args, timeout=timeout)
        result["script"] = script_path
        return result

    def get_build_date(self) -> Dict[str, Any]:
        """Get SikuliX build date"""
        result = self._execute(["buildDate"])
        if result["status"] == "success":
            result["buildDate"] = result["stdout"].strip()
        return result

    def get_version(self) -> Dict[str, Any]:
        """Get version information"""
        build_result = self.get_build_date()

        # Get Java version
        try:
            java_result = subprocess.run(
                [self.java_cmd, "-version"],
                capture_output=True,
                text=True,
                check=False
            )
            java_version = java_result.stderr.split("\n")[0]
        except Exception:
            java_version = "unknown"

        return {
            "status": "success",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "sikulix": {
                "jar": self.jar_path,
                "buildDate": build_result.get("buildDate", "unknown")
            },
            "java": {
                "command": self.java_cmd,
                "version": java_version
            }
        }


class SikulixServer:
    """SikuliX Server API client"""

    def __init__(self, base_url: str = "http://localhost:50001"):
        """
        Initialize SikuliX Server client

        Args:
            base_url: Base URL of SikuliX server
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make HTTP request to server"""
        url = f"{self.base_url}{endpoint}"

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                "error": str(e),
                "status": "error"
            }

    # Server control
    def stop_server(self) -> Dict[str, Any]:
        """Stop the server"""
        return self._request("POST", "/stop")

    def pause_execution(self) -> Dict[str, Any]:
        """Pause script execution"""
        return self._request("POST", "/pause")

    def resume_execution(self) -> Dict[str, Any]:
        """Resume script execution"""
        return self._request("POST", "/resume")

    # Groups
    def list_groups(self) -> List[Dict[str, Any]]:
        """List all groups"""
        return self._request("GET", "/groups")

    def get_group(self, group_name: str) -> Dict[str, Any]:
        """Get group details"""
        return self._request("GET", f"/groups/{group_name}")

    # Scripts
    def list_scripts(self, group_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all scripts"""
        if group_name:
            return self._request("GET", f"/groups/{group_name}/scripts")
        return self._request("GET", "/scripts")

    def get_script(self, script_name: str, group_name: Optional[str] = None) -> Dict[str, Any]:
        """Get script information"""
        if group_name:
            return self._request("GET", f"/groups/{group_name}/scripts/{script_name}")
        return self._request("GET", f"/scripts/{script_name}")

    def run_script_sync(
        self,
        script_name: str,
        args: Optional[List[str]] = None,
        group_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run script synchronously (wait for completion)

        Args:
            script_name: Name of script to run
            args: Script arguments
            group_name: Group name (optional)

        Returns:
            Task result with exit code
        """
        endpoint = f"/groups/{group_name}/scripts/{script_name}/run" if group_name else f"/scripts/{script_name}/run"
        data = {}
        if args:
            data["args"] = ";".join(args)

        return self._request("POST", endpoint, data=data)

    def run_script_async(
        self,
        script_name: str,
        args: Optional[List[str]] = None,
        group_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run script asynchronously (returns immediately)

        Args:
            script_name: Name of script to run
            args: Script arguments
            group_name: Group name (optional)

        Returns:
            Task information
        """
        endpoint = f"/groups/{group_name}/scripts/{script_name}/task" if group_name else f"/scripts/{script_name}/task"
        data = {}
        if args:
            data["args"] = ";".join(args)

        return self._request("POST", endpoint, data=data)

    # Tasks
    def list_tasks(self) -> List[Dict[str, Any]]:
        """List all tasks"""
        return self._request("GET", "/tasks")

    def get_task(self, task_id: str) -> Dict[str, Any]:
        """Get task status"""
        return self._request("GET", f"/tasks/{task_id}")

    def cancel_task(self, task_id: str) -> Dict[str, Any]:
        """Cancel a task"""
        return self._request("PUT", f"/tasks/{task_id}/cancel")


def cli_main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description="SikuliX AI-friendly Python Client",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--jar",
        help="Path to SikuliX JAR file",
        default=os.getenv("SIKULIX_JAR", "sikulix.jar")
    )
    parser.add_argument(
        "--java",
        help="Java command",
        default="java"
    )
    parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="Output format"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run a script")
    run_parser.add_argument("script", help="Script path")
    run_parser.add_argument("-c", "--console", action="store_true", help="Console output")
    run_parser.add_argument("-d", "--debug", type=int, help="Debug level (1-3)")
    run_parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode")
    run_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose mode")
    run_parser.add_argument("-f", "--logfile", help="Log file path")
    run_parser.add_argument("-u", "--userlog", help="User log file path")
    run_parser.add_argument("-t", "--timeout", type=int, help="Timeout in seconds")
    run_parser.add_argument("script_args", nargs="*", help="Script arguments")

    # Version command
    subparsers.add_parser("version", help="Show version")

    # Build date command
    subparsers.add_parser("build-date", help="Show build date")

    # Server commands
    server_parser = subparsers.add_parser("server", help="Server operations")
    server_subparsers = server_parser.add_subparsers(dest="server_command")

    # Server - list scripts
    list_scripts_parser = server_subparsers.add_parser("list-scripts", help="List scripts")
    list_scripts_parser.add_argument("--url", default="http://localhost:50001", help="Server URL")
    list_scripts_parser.add_argument("--group", help="Group name")

    # Server - run script
    run_server_parser = server_subparsers.add_parser("run-script", help="Run script on server")
    run_server_parser.add_argument("script", help="Script name")
    run_server_parser.add_argument("--url", default="http://localhost:50001", help="Server URL")
    run_server_parser.add_argument("--group", help="Group name")
    run_server_parser.add_argument("--async", dest="async_run", action="store_true", help="Async execution")
    run_server_parser.add_argument("args", nargs="*", help="Script arguments")

    # Server - list tasks
    list_tasks_parser = server_subparsers.add_parser("list-tasks", help="List tasks")
    list_tasks_parser.add_argument("--url", default="http://localhost:50001", help="Server URL")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        # Initialize client
        if args.command != "server":
            client = SikulixCLI(
                jar_path=args.jar,
                java_cmd=args.java,
                output_format=args.format
            )

        # Execute command
        if args.command == "run":
            result = client.run_script(
                script_path=args.script,
                console=args.console,
                debug_level=args.debug,
                quiet=args.quiet,
                verbose=args.verbose,
                logfile=args.logfile,
                userlog=args.userlog,
                script_args=args.script_args if args.script_args else None,
                timeout=args.timeout
            )

        elif args.command == "version":
            result = client.get_version()

        elif args.command == "build-date":
            result = client.get_build_date()

        elif args.command == "server":
            server = SikulixServer(base_url=args.url if hasattr(args, "url") else "http://localhost:50001")

            if args.server_command == "list-scripts":
                result = {"scripts": server.list_scripts(group_name=args.group)}

            elif args.server_command == "run-script":
                if args.async_run:
                    result = server.run_script_async(
                        script_name=args.script,
                        args=args.args if args.args else None,
                        group_name=args.group
                    )
                else:
                    result = server.run_script_sync(
                        script_name=args.script,
                        args=args.args if args.args else None,
                        group_name=args.group
                    )

            elif args.server_command == "list-tasks":
                result = {"tasks": server.list_tasks()}

            else:
                parser.print_help()
                sys.exit(1)

        else:
            parser.print_help()
            sys.exit(1)

        # Output result
        if args.format == "json":
            print(json.dumps(result, indent=2))
        else:
            if result.get("status") == "success":
                print(f"Success: {result.get('stdout', '')}")
            else:
                print(f"Error: {result.get('error', result.get('stderr', 'Unknown error'))}", file=sys.stderr)
                sys.exit(result.get("exitCode", 1))

    except Exception as e:
        error_result = {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

        if args.format == "json":
            print(json.dumps(error_result, indent=2))
        else:
            print(f"Error: {e}", file=sys.stderr)

        sys.exit(1)


if __name__ == "__main__":
    cli_main()
