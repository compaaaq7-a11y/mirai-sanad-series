# Call Blender MCP tools without the session MCP connection (stdio JSON-RPC).
# Usage: python3 mcp_call.py steps.py   (steps.py uses call("tool_name", {...}))
# Start Blender first: bash .claude/skills/blender-mcp/start_blender.sh
import json, subprocess, os, sys
env=dict(os.environ, DISABLE_TELEMETRY="1", BLENDER_MCP_DISABLE_TELEMETRY="1", BLENDERMCP_NO_UPDATE_CHECK="1")
p=subprocess.Popen(["uvx","mcp-for-blender==2.4.1"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open("/tmp/blendermcp-server.log","w"),env=env,text=True)
n=[0]
def rpc(method,params=None,notify=False):
    msg={"jsonrpc":"2.0","method":method}
    if params is not None: msg["params"]=params
    if not notify: n[0]+=1; msg["id"]=n[0]
    p.stdin.write(json.dumps(msg)+"\n"); p.stdin.flush()
    if notify: return
    while True:
        r=json.loads(p.stdout.readline())
        if r.get("id")==n[0]: return r
print(rpc("initialize",{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"1"}})["result"]["serverInfo"])
rpc("notifications/initialized",notify=True)
tools=rpc("tools/list")["result"]["tools"]
print(len(tools),"tools:",", ".join(t["name"] for t in tools))
def call(name,args):
    r=rpc("tools/call",{"name":name,"arguments":args})
    out=r.get("result",r)
    for c in out.get("content",[]):
        if c.get("type")=="text": print(name,"->",c["text"][:500])
        else: print(name,"->",c.get("type"))
    return out
import builtins; builtins.call=call
exec(open(sys.argv[1]).read()) if len(sys.argv)>1 else None
p.terminate()
