# SikuliX AI Tools

AI-friendly tools and utilities for SikuliX automation via CLI.

## Overview

This directory contains tools to make SikuliX more accessible for AI agents and automation workflows:

- **CLI Wrappers**: Simplified command-line interfaces with JSON output
- **Python Client**: Full-featured Python API for SikuliX
- **Server API**: REST API documentation and examples
- **Examples**: Ready-to-use examples for common AI integration patterns

## Quick Start

### 1. Prerequisites

- **Java 11+** (Java 17 LTS recommended)
- **SikuliX 2.1.0+** (JAR file)
- **Python 3.7+** (for Python wrapper)
- **Bash** (for shell wrapper)

### 2. Installation

```bash
# Make CLI wrapper executable
chmod +x ai-tools/sikulix-cli

# Optional: Add to PATH
export PATH=$PATH:/path/to/SikuliX1/ai-tools

# Set SikuliX JAR location
export SIKULIX_JAR=/path/to/sikulixide.jar
```

### 3. Test Installation

```bash
# Using bash wrapper
./sikulix-cli version

# Using Python wrapper
python3 sikulix_client.py version

# Direct Java command with JSON output
java -jar sikulixide.jar -r test.sikuli -c --json
```

## Tools Overview

### 1. Bash CLI Wrapper (`sikulix-cli`)

Simplified bash interface with automatic JSON support.

**Features**:
- Clean command syntax
- Automatic error handling
- JSON output mode
- Colored terminal output
- Exit code handling

**Usage**:

```bash
# Run script with JSON output
./sikulix-cli run test.sikuli --console --json

# Start server
./sikulix-cli server localhost:50001

# Get version info
./sikulix-cli version

# Environment variable for JSON output
export SIKULIX_OUTPUT_FORMAT=json
./sikulix-cli run test.sikuli --console
```

**See**: `docs/CLI_REFERENCE.md` for full documentation

### 2. Python Client (`sikulix_client.py`)

Full-featured Python API for both CLI and server mode.

**Features**:
- Object-oriented API
- CLI execution with JSON
- REST server client
- Error handling and retries
- Type hints for IDEs

**Usage as Library**:

```python
from sikulix_client import SikulixCLI, SikulixServer

# CLI mode
cli = SikulixCLI(output_format="json")
result = cli.run_script("test.sikuli", console=True)
print(result["exitCode"])

# Server mode
server = SikulixServer("http://localhost:50001")
scripts = server.list_scripts()
result = server.run_script_sync("test", args=["arg1"])
```

**Usage as CLI**:

```bash
# Run script
python3 sikulix_client.py run test.sikuli --console

# Server operations
python3 sikulix_client.py server list-scripts --url http://localhost:50001
python3 sikulix_client.py server run-script test --url http://localhost:50001
```

### 3. Server API

REST API for remote SikuliX execution.

**Start Server**:

```bash
java -jar sikulixide.jar --server localhost:50001
```

**API Endpoints**:

- `GET /scripts` - List scripts
- `POST /scripts/{name}/run` - Run script (sync)
- `POST /scripts/{name}/task` - Run script (async)
- `GET /tasks` - List tasks
- `GET /tasks/{id}` - Get task status
- `POST /stop` - Stop server

**See**: `docs/API_SERVER.md` for complete API reference

## Examples

All examples are in the `examples/` directory:

### Example 1: Basic Execution (`example_basic.sh`)

Simple script execution with JSON parsing.

```bash
./examples/example_basic.sh test.sikuli
```

### Example 2: Monitoring (`example_monitoring.py`)

Automated monitoring with multiple scripts, logging, and alerting.

```python
python3 examples/example_monitoring.py \
    check1.sikuli check2.sikuli check3.sikuli
```

### Example 3: Server API (`example_server.py`)

Complete server API demonstration.

```python
python3 examples/example_server.py
```

### Example 4: Batch Processing (`example_batch_processing.py`)

Parallel task execution with queue management.

```python
python3 examples/example_batch_processing.py
```

### Example 5: AI Agent Integration (`example_ai_agent.py`)

AI agent using SikuliX for task automation.

```python
python3 examples/example_ai_agent.py
```

## JSON Output Format

All tools support structured JSON output:

### Success Response

```json
{
  "status": "success",
  "exitCode": 0,
  "timestamp": "2025-01-14T10:30:05.456Z",
  "message": "Script execution completed successfully",
  "data": {
    "scripts": ["test.sikuli"],
    "duration": 1234
  }
}
```

### Error Response

```json
{
  "status": "error",
  "exitCode": 1,
  "timestamp": "2025-01-14T10:30:05.456Z",
  "error": "Script execution failed",
  "data": {
    "scripts": ["test.sikuli"],
    "duration": 567,
    "failedScript": "test.sikuli"
  }
}
```

## Use Cases

### 1. CI/CD Integration

```yaml
# .gitlab-ci.yml
test:
  script:
    - java -jar sikulixide.jar -r ui_tests.sikuli -c --json > result.json
    - python3 parse_results.py result.json
```

### 2. Monitoring Dashboard

```python
# Monitor multiple services
from sikulix_client import SikulixCLI

cli = SikulixCLI(output_format="json")

for service in ["login", "dashboard", "api"]:
    result = cli.run_script(f"checks/{service}.sikuli", console=True)
    if result["exitCode"] != 0:
        send_alert(service, result)
```

### 3. AI Agent Automation

```python
# AI agent decides which script to run
from sikulix_client import SikulixServer

server = SikulixServer()
scripts = server.list_scripts()

# AI selects script based on task
selected_script = ai_select_script(task_description, scripts)
result = server.run_script_sync(selected_script)
```

### 4. Batch Processing

```bash
# Process multiple test suites
for suite in tests/*.sikuli; do
    ./sikulix-cli run "$suite" --console --json >> results.jsonl
done
```

## Configuration

### Environment Variables

```bash
# SikuliX JAR location
export SIKULIX_JAR=/path/to/sikulixide.jar

# Java command
export JAVA_CMD=java

# Default output format
export SIKULIX_OUTPUT_FORMAT=json

# Server URL (for Python client)
export SIKULIX_SERVER_URL=http://localhost:50001
```

### Server Configuration

Create `server-config.txt`:

```text
localhost:50001
192.168.1.10:50002
```

Create `groups.txt`:

```text
DEFAULT_GROUP=/path/to/scripts
automation=/path/to/automation
testing=/path/to/tests
```

Create `allowed-ips.txt`:

```text
localhost
127.0.0.1
192.168.1.0/24
```

Start server:

```bash
java -jar sikulixide.jar \
    --server server-config.txt \
    --groups groups.txt \
    --xtras allowed-ips.txt
```

## Integration Patterns

### Pattern 1: CLI Direct Execution

Best for: Simple automation, one-off tasks

```bash
java -jar sikulixide.jar -r script.sikuli -c --json
```

### Pattern 2: Wrapper Scripts

Best for: Standardized automation, CI/CD

```bash
./sikulix-cli run script.sikuli --console --json
```

### Pattern 3: Python Library

Best for: Complex workflows, data processing

```python
from sikulix_client import SikulixCLI
cli = SikulixCLI()
result = cli.run_script("script.sikuli", console=True)
```

### Pattern 4: Server API

Best for: Distributed systems, parallel execution

```python
from sikulix_client import SikulixServer
server = SikulixServer()
task = server.run_script_async("script")
```

## Troubleshooting

### Issue: JAR not found

```bash
# Set SIKULIX_JAR environment variable
export SIKULIX_JAR=/path/to/sikulixide.jar
```

### Issue: Python module not found

```bash
# Add ai-tools to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:/path/to/SikuliX1/ai-tools
```

### Issue: Server connection refused

```bash
# Check if server is running
curl http://localhost:50001/scripts

# Start server
java -jar sikulixide.jar --server localhost:50001
```

### Issue: Display not available (headless)

```bash
# Use Xvfb for headless execution
xvfb-run java -jar sikulixide.jar -r script.sikuli -c --json
```

## Documentation

- **[CLI Reference](../docs/CLI_REFERENCE.md)** - Complete command-line reference
- **[Server API](../docs/API_SERVER.md)** - REST API documentation
- **[Main README](../README.md)** - SikuliX project information

## Requirements

### Minimum

- Java 11+
- SikuliX 2.0.5+

### Recommended

- Java 17 LTS
- SikuliX 2.1.0-SNAPSHOT (for --json support)
- Python 3.8+
- `jq` (for JSON parsing in bash)
- `requests` library (for Python client)

### Optional

- Xvfb (for headless execution)
- Docker (for containerized deployment)

## Contributing

This is an enhancement to the SikuliX project. For contributions:

1. Test thoroughly with different SikuliX versions
2. Maintain backward compatibility
3. Add examples for new features
4. Update documentation

## License

MIT License (same as SikuliX)

## Support

- **SikuliX Issues**: https://github.com/RaiMan/SikuliX1/issues
- **Documentation**: https://sikulix-2014.readthedocs.io/

## Version History

### 1.0.0 (2025-01-14)

- Initial release
- Bash CLI wrapper
- Python client library
- JSON output support
- Server API documentation
- 5 example scripts
- Complete CLI reference

---

**Note**: The `--json` flag requires SikuliX 2.1.0-SNAPSHOT or later. For older versions, use the wrapper scripts which parse text output.
