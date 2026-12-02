#!/usr/bin/env bash
# Start Blender with the MCP addon on a virtual display (no screen in the cloud container).
# Usage: bash .claude/skills/blender-mcp/start_blender.sh [file.blend]   -> log: /tmp/blendermcp.log
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
export BLENDERMCP_ADDON_FILE="$HERE/vendor/blendermcp_addon.py"
export BLENDERMCP_NO_UPDATE_CHECK=1 DISABLE_TELEMETRY=1 BLENDER_MCP_DISABLE_TELEMETRY=1
if (echo > /dev/tcp/127.0.0.1/9876) 2>/dev/null; then echo "already running on :9876"; exit 0; fi
nohup xvfb-run -a -s "-screen 0 1600x1000x24" blender ${1:-} --python "$HERE/scripts_enable.py" > /tmp/blendermcp.log 2>&1 &
for i in $(seq 1 60); do
  grep -q BLENDERMCP_READY /tmp/blendermcp.log 2>/dev/null && { echo "Blender MCP ready on localhost:9876"; exit 0; }
  sleep 1
done
echo "not ready, see /tmp/blendermcp.log"; tail -20 /tmp/blendermcp.log; exit 1
