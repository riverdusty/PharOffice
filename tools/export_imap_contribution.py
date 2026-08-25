#!/usr/bin/env python3
"""Export the Pharo-Core-bound IMAP classes as Tonel .class.st files,
laid out by target package, ready to drop into a pharo-project/pharo fork."""
import json, urllib.request, os

BASE = r"C:\Users\Admin\Documents\Claude\PharOffice\pharo-imap-contribution\src"

def rpc(m, p):
    b = json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "http://127.0.0.1:8087/mcp", data=b, headers={"Content-Type": "application/json"})).read())

def class_source(name):
    r = rpc("tools/call", {"name": "get_class_source", "arguments": {"class_name": name}})
    return r["result"]["content"][0]["text"]

rpc("initialize", {})

layout = {
    "Network-Protocols": ["IMAPClient", "IMAPResponse", "IMAPMailbox", "IMAPFetchResult"],
    "Zodiac-Extra":      ["ZdcSecureIMAPClient"],
    "Network-Tests":     ["IMAPClientTest", "IMAPMockStream"],
}

for pkg, classes in layout.items():
    d = os.path.join(BASE, pkg)
    os.makedirs(d, exist_ok=True)
    # Tonel package marker
    with open(os.path.join(d, "package.st"), "w", encoding="utf-8", newline="\n") as f:
        f.write("Package { #name : '%s' }\n" % pkg)
    for cls in classes:
        src = class_source(cls).replace("\r\n", "\n")
        with open(os.path.join(d, cls + ".class.st"), "w", encoding="utf-8", newline="\n") as f:
            f.write(src)
        print("wrote", pkg + "/" + cls + ".class.st", "(%d bytes)" % len(src))

# tonel format marker at repo root
with open(os.path.join(BASE, ".properties"), "w", encoding="utf-8", newline="\n") as f:
    f.write("{ #format : #tonel }")
print("done ->", BASE)
