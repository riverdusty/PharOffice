#!/usr/bin/env python3
"""Install XMLParserHTML (lenient HTML->DOM) from pharo-contributions."""
import json, urllib.request

URL = "http://127.0.0.1:8087/mcp"

def rpc(method, params, timeout=540):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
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
code = """[ Metacello new
	baseline: 'XMLParserHTML';
	repository: 'github://pharo-contributions/XML-XMLParserHTML/src';
	onConflict: [ :ex | ex useIncoming ];
	load.
  'LOADED' ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '' ]) ]"""
print(ev(code))
print("XMLHTMLParser present:", ev("Smalltalk includesKey: #XMLHTMLParser"))
