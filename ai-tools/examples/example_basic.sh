#!/bin/bash
#
# Example 1: Basic SikuliX Script Execution with JSON Output
#
# This example shows how to run a simple SikuliX script and
# capture the JSON response for processing.

set -e

SIKULIX_JAR="${SIKULIX_JAR:-sikulix.jar}"
SCRIPT_PATH="${1:-test.sikuli}"

echo "Example 1: Basic Script Execution with JSON"
echo "============================================"
echo ""

# Run script with JSON output
echo "Running script: $SCRIPT_PATH"
result=$(java -jar "$SIKULIX_JAR" --run "$SCRIPT_PATH" --console --json)

# Parse JSON response
echo ""
echo "JSON Response:"
echo "$result" | jq '.'

# Extract exit code
exit_code=$(echo "$result" | jq -r '.exitCode')
status=$(echo "$result" | jq -r '.status')

echo ""
echo "Status: $status"
echo "Exit Code: $exit_code"

# Check if successful
if [ "$exit_code" -eq 0 ]; then
    echo "✓ Script executed successfully"
    exit 0
else
    echo "✗ Script failed"
    exit "$exit_code"
fi
