# SikuliX Command-Line Interface Reference

**Version**: 2.1.0-SNAPSHOT
**Compatibility**: Java 11+

## Table of Contents

- [Overview](#overview)
- [Basic Usage](#basic-usage)
- [Common Options](#common-options)
- [Commands](#commands)
- [Exit Codes](#exit-codes)
- [JSON Output Mode](#json-output-mode)
- [Examples](#examples)

## Overview

SikuliX provides two JAR files with CLI interfaces:

1. **sikulixapi.jar** - Core API library (minimal CLI)
2. **sikulixide.jar** - Full IDE with extended CLI features

This reference covers **sikulixide.jar** which provides the complete CLI experience.

## Basic Usage

```bash
java -jar sikulixide.jar [OPTIONS] [COMMAND]
```

**Environment Requirements**:
- Java 11 or later (Java 17 LTS recommended)
- 64-bit JVM
- GUI display (for some operations)

## Common Options

### Help

**Options**: `--help`, `-h`
**Description**: Show help message and exit

```bash
java -jar sikulixide.jar --help
```

### Run Script

**Options**: `--run <script>`, `-r <script>`
**Description**: Execute a SikuliX script

**Supported Formats**:
- `.sikuli` - SikuliX script folder
- `.py` - Python/Jython script
- `.rb` - Ruby/JRuby script
- `.jar` - Packaged script
- `.zip` - Zipped script

**Examples**:

```bash
# Run a .sikuli script
java -jar sikulixide.jar --run test.sikuli

# Run with console output
java -jar sikulixide.jar -r test.sikuli --console

# Run multiple scripts
java -jar sikulixide.jar -r script1.sikuli script2.sikuli -c
```

**Script Arguments**: Add `--` to separate script arguments

```bash
java -jar sikulixide.jar -r test.sikuli -c -- arg1 arg2 arg3
```

### Console Output

**Options**: `--console`, `-c`
**Description**: Print all output to console (stdout/stderr)

```bash
java -jar sikulixide.jar -r test.sikuli --console
```

**Default Behavior**: Without `-c`, output goes to IDE message area only

### Debug Level

**Options**: `--debug <level>`, `-d <level>`
**Description**: Set debug level (1-3)
**Default**: 0 (no debug output)

**Levels**:
- `1` - Basic debug information
- `2` - Detailed debug information
- `3` - Verbose debug with stack traces

```bash
java -jar sikulixide.jar -r test.sikuli -d 2 -c
```

### Verbose Mode

**Options**: `--verbose`, `-v`
**Description**: Enable verbose mode (equivalent to `-d 3` + timing info)

```bash
java -jar sikulixide.jar -r test.sikuli --verbose
```

**Output**: Shows startup timing and debug level 3 messages

### Quiet Mode

**Options**: `--quiet`, `-q`
**Description**: Suppress all output except errors

```bash
java -jar sikulixide.jar -r test.sikuli --quiet
```

### Log Files

#### SikuliX Log File

**Options**: `--logfile <file>`, `-f <file>`
**Description**: Specify SikuliX system log file
**Default**: `WorkingDir/SikuliLog.txt`

```bash
java -jar sikulixide.jar -r test.sikuli -f /var/log/sikulix.log
```

#### User Log File

**Options**: `--userlog <file>`, `-u <file>`
**Description**: Specify user log file for custom logging
**Default**: `WorkingDir/UserLog.txt`

```bash
java -jar sikulixide.jar -r test.sikuli -u /var/log/user.log
```

### JSON Output Mode

**Options**: `--json`, `-j`
**Description**: Output results in JSON format (AI-friendly)
**New in**: 2.1.0-SNAPSHOT

```bash
java -jar sikulixide.jar -r test.sikuli -c --json
```

**JSON Response Format**:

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

See [JSON Output Mode](#json-output-mode) for details.

### Load Script in IDE

**Options**: `--load <script>`, `-l <script>`
**Description**: Preload script(s) in IDE (does not execute)

```bash
java -jar sikulixide.jar --load test.sikuli example.sikuli
```

### Multiple IDE Instances

**Options**: `--multi`, `-m`
**Description**: Allow multiple IDE instances to run simultaneously
**Default**: Only one IDE instance allowed

```bash
java -jar sikulixide.jar --multi
```

### Custom AppData Path

**Options**: `--appdata <path>`, `-a <path>`
**Description**: Set custom application data directory
**Default**: OS-specific (e.g., `~/.Sikulix/`)

```bash
java -jar sikulixide.jar -a /custom/appdata/path
```

## Commands

### Server Mode

**Options**: `--server <spec>`, `-s <spec>`
**Description**: Run SikuliX in server mode with REST API

**Formats**:
- `<port>` - Listen on all interfaces with specified port
- `<ip>:<port>` - Listen on specific IP and port
- `<file>` - Read server configuration from file

**Examples**:

```bash
# Listen on localhost:50001
java -jar sikulixide.jar --server localhost:50001

# Listen on all interfaces, port 8080
java -jar sikulixide.jar --server 8080

# Use configuration file
java -jar sikulixide.jar --server server-config.txt
```

**Server Configuration File** (`server-config.txt`):

```text
localhost:50001
192.168.1.10:50002
```

#### Server - Groups

**Options**: `--groups <spec>`, `-g <spec>`
**Description**: Define script groups for server mode

**Formats**:
- `<folder>` - Set DEFAULT_GROUP to folder
- `<file.txt>` - Read groups from text file
- `<file.json>` - Read groups from JSON file (not implemented yet)

**Groups Text File** (`groups.txt`):

```text
# Group name : folder path
DEFAULT_GROUP=/path/to/default/scripts
automation=/path/to/automation/scripts
testing=/path/to/test/scripts
```

**Example**:

```bash
java -jar sikulixide.jar -s localhost:50001 -g groups.txt
```

#### Server - Extra Options

**Options**: `--xtras <spec>`, `-x <spec>`
**Description**: Server extra options (currently: allowed IPs)

**Formats**:
- `<ip>` - Allow single IP
- `<file.txt>` - Read allowed IPs from file

**Allowed IPs File** (`allowed-ips.txt`):

```text
localhost
127.0.0.1
192.168.1.0/24
```

**Example**:

```bash
java -jar sikulixide.jar -s localhost:50001 -x allowed-ips.txt
```

### Python Server Mode

**Options**: `--pythonserver`, `-p`
**Description**: Run server for Python integration via Py4J

```bash
java -jar sikulixide.jar --pythonserver
```

**Use Case**: Allows Python scripts to use SikuliX features via Py4J bridge

## Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | Success |
| `1` | General error |
| `254` | Abort key pressed / interrupted |
| `255+` | Reserved for internal errors (normalized to 254) |

**Script-Specific**: Scripts can return custom exit codes (0-255)

**In JSON Mode**: Exit code is included in JSON response

```json
{
  "status": "error",
  "exitCode": 1,
  "error": "Script execution failed"
}
```

## JSON Output Mode

**New in 2.1.0-SNAPSHOT**: The `--json` flag enables structured JSON output for AI-friendly interaction.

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

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | `success`, `error`, or `timeout` |
| `exitCode` | integer | Process exit code |
| `timestamp` | string | ISO 8601 timestamp (UTC) |
| `message` | string | Success message (optional) |
| `error` | string | Error message (optional) |
| `data` | object | Additional data (optional) |

### Usage with Wrappers

**Bash Wrapper**:

```bash
export SIKULIX_OUTPUT_FORMAT=json
./sikulix-cli run test.sikuli --console
```

**Python Wrapper**:

```python
from sikulix_client import SikulixCLI

client = SikulixCLI(output_format="json")
result = client.run_script("test.sikuli", console=True)
print(result)
```

## Examples

### Basic Script Execution

```bash
# Simple run
java -jar sikulixide.jar -r test.sikuli -c

# With debug logging
java -jar sikulixide.jar -r test.sikuli -c -d 2

# With custom log files
java -jar sikulixide.jar -r test.sikuli -c \
     -f /var/log/sikulix.log \
     -u /var/log/user.log
```

### JSON Output

```bash
# Run with JSON output
java -jar sikulixide.jar -r test.sikuli -c --json

# Capture JSON to file
java -jar sikulixide.jar -r test.sikuli -c --json > result.json

# Parse with jq
java -jar sikulixide.jar -r test.sikuli -c --json | jq '.exitCode'
```

### Server Mode

```bash
# Start server
java -jar sikulixide.jar --server localhost:50001 \
     --groups groups.txt \
     --xtras allowed-ips.txt

# Run server in background
nohup java -jar sikulixide.jar -s localhost:50001 > server.log 2>&1 &
```

### Script Arguments

```bash
# Pass arguments to script
java -jar sikulixide.jar -r test.sikuli -c -- arg1 "arg with spaces" arg3

# Access in Python script (test.sikuli/test.py):
# import sys
# args = sys.argv[1:]  # ['arg1', 'arg with spaces', 'arg3']
```

### Multiple Scripts

```bash
# Run scripts sequentially
java -jar sikulixide.jar -r script1.sikuli script2.sikuli script3.sikuli -c

# First failure stops execution
# Exit code will be from the failed script
```

### Quiet Automation

```bash
# Run silently (cron job friendly)
java -jar sikulixide.jar -r automation.sikuli -q

# With JSON output for monitoring
java -jar sikulixide.jar -r automation.sikuli -c -q --json > /var/log/automation.json
```

### IDE Usage

```bash
# Start IDE with preloaded scripts
java -jar sikulixide.jar --load test.sikuli example.sikuli

# Multiple IDE instances
java -jar sikulixide.jar --multi

# Custom appdata location
java -jar sikulixide.jar -a /custom/path
```

## Environment Variables

### Java Options

```bash
# Set Java heap size
export JAVA_OPTS="-Xmx2G -Xms512M"
java $JAVA_OPTS -jar sikulixide.jar -r test.sikuli -c

# Enable Java assertions
java -ea -jar sikulixide.jar -r test.sikuli -c
```

### SikuliX Settings

```bash
# Custom JAR location
export SIKULIX_JAR=/path/to/sikulixide.jar

# Python 3 support (if configured)
export SIKULIX_PYTHON3=true
```

## Performance Tips

1. **Heap Size**: Increase for image-heavy scripts
   ```bash
   java -Xmx4G -jar sikulixide.jar -r test.sikuli -c
   ```

2. **Console Output**: Use `-c` only when needed (overhead for GUI)

3. **Debug Logging**: Disable in production (`-q` or no debug flags)

4. **JSON Mode**: Minimal overhead, safe for production

5. **Multiple Scripts**: Run separately for better error isolation

## Troubleshooting

### Script Not Found

```
Error: File not found: test.sikuli
```

**Solutions**:
- Use absolute paths
- Verify working directory
- Check file permissions

### Display Issues

```
Error: Can't connect to X11 window server
```

**Solutions**:
- Set `DISPLAY` environment variable
- Use Xvfb for headless execution:
  ```bash
  xvfb-run java -jar sikulixide.jar -r test.sikuli -c
  ```

### Java Version Errors

```
Error: Unsupported class file major version
```

**Solution**: Use Java 11 or later
```bash
java -version  # Check version
```

### Permission Denied

```
Error: Permission denied
```

**Solutions**:
- Check JAR file permissions: `chmod +x sikulixide.jar`
- Check script folder permissions
- Run with appropriate user permissions

### Lock File Error (IDE)

```
Error: IDE already running
```

**Solutions**:
- Use `--multi` flag for multiple instances
- Remove lock file manually (advanced)
- Kill existing IDE process

## Best Practices

1. **Always use `-c`** for CLI automation (console output)

2. **Use `--json`** for AI/automation integration

3. **Set explicit log files** for production: `-f` and `-u`

4. **Use absolute paths** for scripts and resources

5. **Handle exit codes** properly in automation scripts

6. **Test with `-d 2`** during development, `-q` in production

7. **Use server mode** for concurrent executions (multiple server instances)

8. **Validate input** when passing script arguments

9. **Monitor resources** (CPU, memory) for long-running scripts

10. **Use environment variables** for configuration management

## Related Documentation

- [Server API Reference](API_SERVER.md)
- [SikuliX Documentation](https://sikulix-2014.readthedocs.io/)
- [GitHub Repository](https://github.com/RaiMan/SikuliX1)

## Support

For issues and questions:
- GitHub Issues: https://github.com/RaiMan/SikuliX1/issues
- Documentation: https://sikulix-2014.readthedocs.io/
