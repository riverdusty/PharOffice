#!/usr/bin/env python3
"""Install Soil from the Windows-fixed fork riverdusty/Soil."""
import json, urllib.request, sys

URL = "http://127.0.0.1:8087/mcp"

def rpc(method, params, timeout=540):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                       "params": params}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())

def ev(code, timeout=540):
    r = rpc("tools/call", {"name": "eval", "arguments": {"code": code}}, timeout)
    if "error" in r:
        return {"success": False, "error": r["error"]}
    txt = r["result"]["content"][0]["text"]
    try:
        return json.loads(txt)
    except Exception:
        return {"success": True, "result": txt}

rpc("initialize", {})
branch = sys.argv[1] if len(sys.argv) > 1 else "main"
code = """[ Metacello new
	baseline: 'Soil';
	repository: 'github://riverdusty/Soil:%s/src';
	onConflict: [ :ex | ex useIncoming ];
	load.
  'LOADED' ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '' ]) ]""" % branch
print("branch:", branch)
print(ev(code))
print("Soil present:", ev("(Smalltalk includesKey: #Soil)"))
