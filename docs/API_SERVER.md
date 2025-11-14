# SikuliX Server REST API Documentation

**Version**: 2.1.0-SNAPSHOT
**Status**: EXPERIMENTAL (subject to changes)
**Protocol**: HTTP/REST
**Response Format**: JSON

## Overview

SikuliX Server provides a REST API for remote script execution and management. The server uses **Undertow** as the embedded HTTP server and supports asynchronous task execution.

## Starting the Server

### Command Line

```bash
# Default: listen on 0.0.0.0:50001
java -jar sikulixide.jar --server

# Specify IP and port
java -jar sikulixide.jar --server localhost:50001

# Use configuration file
java -jar sikulixide.jar --server server-config.txt

# With groups and access control
java -jar sikulixide.jar --server localhost:50001 \
     --groups groups.txt \
     --xtras allowed-ips.txt
```

### Server Configuration File

Create a text file with one listener per line:

```text
# server-config.txt
localhost:50001
192.168.1.10:50002
0.0.0.0:50003
```

### Groups Configuration

Define script groups and their base directories:

```text
# groups.txt
DEFAULT_GROUP=/path/to/default/scripts
automation=/path/to/automation/scripts
testing=/path/to/test/scripts
```

### Access Control

Restrict access by IP address:

```text
# allowed-ips.txt
localhost
127.0.0.1
192.168.1.0/24
```

## API Endpoints

### Server Control

#### Stop Server

Stop the SikuliX server gracefully.

**Endpoint**: `POST /stop` or `GET /stop`
**Response**:

```json
{
  "message": "stopping server"
}
```

#### Pause Execution

Pause script execution queue (current script will complete).

**Endpoint**: `POST /pause` or `GET /pause`
**Response** (success):

```json
{
  "message": "pause the script execution after the currently running script ends"
}
```

**Response** (already paused):

```json
{
  "message": "the script execution is already paused"
}
```

#### Resume Execution

Resume paused script execution.

**Endpoint**: `POST /resume` or `GET /resume`
**Response** (success):

```json
{
  "message": "resumed the script execution"
}
```

**Response** (already resumed):

```json
{
  "message": "the script execution is already resumed"
}
```

---

### Groups

#### List All Groups

Get list of all configured script groups.

**Endpoint**: `GET /groups`
**Response**:

```json
[
  {
    "name": "DEFAULT_GROUP",
    "folder": "/path/to/default/scripts"
  },
  {
    "name": "automation",
    "folder": "/path/to/automation/scripts"
  }
]
```

#### Get Group Tree

Get folder structure and scripts in a group.

**Endpoint**: `GET /groups/{name}`
**Path Parameters**:
- `name` (string): Group name

**Response**:

```json
[
  {
    "folder": "subfolder1",
    "children": [
      {
        "folder": "test.sikuli",
        "innerScript": "test.py"
      }
    ]
  },
  {
    "folder": "example.sikuli",
    "innerScript": "example.py"
  }
]
```

**Error Response** (404):

```json
{
  "error": "group not found: unknown_group"
}
```

---

### Scripts

#### List All Scripts

Get list of all available scripts.

**Endpoint**: `GET /scripts`
**Response**:

```json
[
  {
    "name": "test",
    "type": "jython"
  },
  {
    "name": "subfolder/example",
    "type": "jython"
  }
]
```

#### List Scripts in Group

**Endpoint**: `GET /groups/{groupName}/scripts`
**Path Parameters**:
- `groupName` (string): Group name

**Response**: Same as `/scripts`

#### Get Script Info

Get information about a specific script.

**Endpoint**: `GET /scripts/{scriptName}`
**Path Parameters**:
- `scriptName` (string): Script name (without .sikuli extension)

**Response**:

```json
{
  "name": "test",
  "group": "DEFAULT_GROUP",
  "type": "jython",
  "file": "/path/to/scripts/test.sikuli/test.py"
}
```

**Error Response** (404):

```json
{
  "error": "script not found 'unknown_script'"
}
```

#### Run Script Synchronously

Execute a script and wait for completion.

**Endpoint**: `POST /scripts/{scriptName}/run` or `GET /scripts/{scriptName}/run`
**Path Parameters**:
- `scriptName` (string): Script name

**Query Parameters**:
- `args` (string, optional): Script arguments separated by `;`

**Form Data** (POST only):
- `args` (string, optional): Script arguments separated by `;`

**Example**:

```bash
# GET request with query parameters
curl "http://localhost:50001/scripts/test/run?args=arg1;arg2;arg3"

# POST request with form data
curl -X POST http://localhost:50001/scripts/test/run \
     -d "args=arg1;arg2;arg3"
```

**Response** (success):

```json
{
  "id": "1",
  "groupName": "DEFAULT_GROUP",
  "scriptName": "test",
  "scriptArgs": ["arg1", "arg2", "arg3"],
  "isAsync": false,
  "status": "FINISHED",
  "startDate": "2025-01-14T10:30:00.123Z",
  "endDate": "2025-01-14T10:30:05.456Z",
  "exitCode": 0
}
```

**Response** (script not found - 404):

```json
{
  "error": "script not found 'unknown_script'"
}
```

**Response** (execution failed - 503):

```json
{
  "error": "script failed exitCode='1'"
}
```

**Response** (execution paused - 406):

```json
{
  "error": "the script execution is paused"
}
```

#### Run Script Asynchronously

Queue a script for execution and return immediately.

**Endpoint**: `POST /scripts/{scriptName}/task`
**Path Parameters**:
- `scriptName` (string): Script name

**Form Data**:
- `args` (string, optional): Script arguments separated by `;`

**Response**:

```json
{
  "id": "2",
  "groupName": "DEFAULT_GROUP",
  "scriptName": "test",
  "scriptArgs": ["arg1"],
  "isAsync": true,
  "status": "WAITING",
  "startDate": null,
  "endDate": null,
  "exitCode": 0
}
```

#### Run Script in Group

Same as above but scoped to a specific group.

**Endpoints**:
- `POST /groups/{groupName}/scripts/{scriptName}/run`
- `GET /groups/{groupName}/scripts/{scriptName}/run`
- `POST /groups/{groupName}/scripts/{scriptName}/task`

---

### Tasks

#### List All Tasks

Get list of all tasks (queued, running, completed).

**Endpoint**: `GET /tasks`
**Response**:

```json
{
  "1": {
    "id": "1",
    "groupName": "DEFAULT_GROUP",
    "scriptName": "test",
    "scriptArgs": [],
    "isAsync": false,
    "status": "FINISHED",
    "startDate": "2025-01-14T10:30:00.123Z",
    "endDate": "2025-01-14T10:30:05.456Z",
    "exitCode": 0
  },
  "2": {
    "id": "2",
    "groupName": "DEFAULT_GROUP",
    "scriptName": "example",
    "scriptArgs": ["arg1"],
    "isAsync": true,
    "status": "RUNNING",
    "startDate": "2025-01-14T10:31:00.000Z",
    "endDate": null,
    "exitCode": 0
  }
}
```

#### Get Task Status

Get status of a specific task.

**Endpoint**: `GET /tasks/{id}`
**Path Parameters**:
- `id` (string): Task ID

**Response**:

```json
{
  "id": "1",
  "groupName": "DEFAULT_GROUP",
  "scriptName": "test",
  "scriptArgs": [],
  "isAsync": false,
  "status": "FINISHED",
  "startDate": "2025-01-14T10:30:00.123Z",
  "endDate": "2025-01-14T10:30:05.456Z",
  "exitCode": 0
}
```

**Error Response** (404):

```json
{
  "error": "not found the task: id='999'"
}
```

#### Cancel Task

Cancel a waiting task.

**Endpoint**: `PUT /tasks/{id}/cancel`
**Path Parameters**:
- `id` (string): Task ID

**Response** (success):

```json
{
  "message": "the task has been canceled"
}
```

**Error Response** (404):

```json
{
  "error": "no cancelable task found: id='999'"
}
```

**Note**: Only tasks with status `WAITING` can be canceled. Running tasks cannot be canceled.

---

## Task Status Values

| Status | Description |
|--------|-------------|
| `WAITING` | Task is queued, not yet started |
| `RUNNING` | Task is currently executing |
| `FINISHED` | Task completed successfully |
| `FAILED` | Task failed during execution |
| `CANCELED` | Task was canceled before execution |

## Exit Codes

| Exit Code | Description |
|-----------|-------------|
| `0` | Success |
| `1-255` | Script-specific error codes |
| `-1` | File not found |
| `-2` | Script type not supported |
| `<0` or `>255` | Internal error (reported as FAILED) |

## Error Responses

All error responses follow this format:

```json
{
  "error": "Error message describing what went wrong"
}
```

HTTP status codes:
- `200 OK` - Request successful
- `202 ACCEPTED` - Request accepted (informational)
- `400 BAD REQUEST` - Invalid request
- `404 NOT FOUND` - Resource not found
- `406 NOT ACCEPTABLE` - Request cannot be processed (e.g., server paused)
- `500 INTERNAL SERVER ERROR` - Server error
- `503 SERVICE UNAVAILABLE` - Script execution failed

## Python Client Example

```python
import requests

# Server URL
base_url = "http://localhost:50001"

# List all scripts
response = requests.get(f"{base_url}/scripts")
scripts = response.json()
print(f"Available scripts: {scripts}")

# Run script synchronously
response = requests.post(
    f"{base_url}/scripts/test/run",
    data={"args": "arg1;arg2"}
)
result = response.json()
print(f"Exit code: {result['exitCode']}")

# Run script asynchronously
response = requests.post(
    f"{base_url}/scripts/test/task",
    data={"args": "arg1"}
)
task = response.json()
task_id = task['id']

# Check task status
response = requests.get(f"{base_url}/tasks/{task_id}")
status = response.json()
print(f"Task status: {status['status']}")

# List all tasks
response = requests.get(f"{base_url}/tasks")
all_tasks = response.json()
print(f"Total tasks: {len(all_tasks)}")
```

## cURL Examples

```bash
# List groups
curl http://localhost:50001/groups

# List scripts
curl http://localhost:50001/scripts

# Run script with GET
curl "http://localhost:50001/scripts/test/run?args=hello;world"

# Run script with POST
curl -X POST http://localhost:50001/scripts/test/run \
     -d "args=hello;world"

# Run script asynchronously
curl -X POST http://localhost:50001/scripts/test/task

# Get task status
curl http://localhost:50001/tasks/1

# Cancel task
curl -X PUT http://localhost:50001/tasks/2/cancel

# Pause execution
curl -X POST http://localhost:50001/pause

# Resume execution
curl -X POST http://localhost:50001/resume

# Stop server
curl -X POST http://localhost:50001/stop
```

## Notes and Limitations

1. **Single execution thread**: Scripts execute sequentially in a single thread
2. **Task queue**: Async tasks are queued and executed in order
3. **No output capture**: Script stdout/stderr are not returned via API (use logfiles)
4. **Cancel limitations**: Only waiting tasks can be canceled, not running ones
5. **Script arguments**: Must be URL-encoded and separated by semicolons
6. **Security**: No built-in authentication (use firewall or reverse proxy)
7. **EXPERIMENTAL**: API may change in future versions

## Security Considerations

1. **Access Control**: Use `--xtras` to restrict by IP
2. **Network**: Bind to localhost for local-only access
3. **Reverse Proxy**: Use nginx/Apache for HTTPS and authentication
4. **Firewall**: Block external access to server port
5. **Script Validation**: Validate script names to prevent path traversal

## Troubleshooting

**Server won't start**:
- Check if port is already in use
- Verify Java version (requires Java 11+)
- Check permissions on lock file location

**Scripts not found**:
- Verify group configuration
- Check script file permissions
- Ensure script has correct extension (.sikuli)

**Tasks stuck in WAITING**:
- Check if execution is paused (`/tasks` shows current state)
- Resume with `/resume` endpoint

**Performance issues**:
- Scripts run sequentially; consider multiple server instances
- Use async execution for long-running scripts
- Monitor task queue length
