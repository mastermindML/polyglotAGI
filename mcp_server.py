"""The tools over the Model Context Protocol: JSON-RPC, one message per line, on standard input and output."""
import json
import sys
import traceback

import tool
from model import ModelError

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


def handle(message, send):
    """Answer one message. Notifications get no answer."""
    if not isinstance(message, dict) or "method" not in message:
        if not isinstance(message, dict) or not ("result" in message or "error" in message):
            send({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Not a request"}})
        return
    if "id" not in message:
        return
    method, params = message["method"], message.get("params") or {}
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        asked = params.get("protocolVersion")
        reply["result"] = {"protocolVersion": asked if asked in VERSIONS else VERSIONS[0], "capabilities": {"tools": {}},
                           "serverInfo": {"name": "polyglotAGI", "version": "1.0.0"}}
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": tool.definitions("mcp")}
    elif method == "tools/call":
        token, count = (params.get("_meta") or {}).get("progressToken"), [0]

        def step(text):
            if token is not None:
                count[0] += 1
                send({"jsonrpc": "2.0", "method": "notifications/progress", "params": {"progressToken": token, "progress": count[0], "message": text}})
        try:
            result, failed = tool.call(params.get("name"), params.get("arguments"), step), False
        except (ValueError, ModelError) as e:
            result, failed = {"error": str(e)}, True
        except Exception:
            traceback.print_exc()                       # standard error; standard output carries the protocol only
            result, failed = {"error": "The tool failed. The server's log has the details."}, True
        reply["result"] = {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}], "isError": failed,
                           **({} if failed else {"structuredContent": result})}
    else:
        reply["error"] = {"code": -32601, "message": f"Unknown method: {method}"}
    send(reply)


def serve(lines=None, out=None):
    out = out or sys.stdout

    def send(message):
        out.write(json.dumps(message) + "\n")
        out.flush()
    for line in lines or sys.stdin:
        if line.strip():
            try:
                message = json.loads(line)
            except ValueError:
                send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Not JSON"}})
                continue
            handle(message, send)
