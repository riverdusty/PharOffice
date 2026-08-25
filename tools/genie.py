#!/usr/bin/env python3
"""Batch driver for the SmalltalkGenie MCP bridge (live Pharo image).

Usage as a library:
    from genie import G
    g = G()
    g.klass(name='Foo', superclass='Object', package='Pkg', slots=['a','b'])
    g.method('Foo', "bar\n\t^ a + b")
    g.method('Foo class', "default\n\t^ self new")
    print(g.ev("Foo new bar"))
    g.test('FooTest')            # run a TestCase
    g.report()                   # summary of failures

All ops print PASS/FAIL as they run. Keep this the single choke point so
error surfacing is uniform.
"""
import json, sys, urllib.request

URL = "http://127.0.0.1:8087/mcp"


def _rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                       "params": params}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def _call(name, args):
    r = _rpc("tools/call", {"name": name, "arguments": args})
    if "error" in r:
        return {"success": False, "error": r["error"]}
    txt = r["result"]["content"][0]["text"]
    try:
        return json.loads(txt)
    except Exception:
        return {"success": True, "result": txt}


class G:
    def __init__(self):
        _rpc("initialize", {})
        self.fails = []

    def _ok(self, label, res):
        good = res.get("success", False)
        tag = "PASS" if good else "FAIL"
        detail = res.get("result", res.get("error", ""))
        print(f"[{tag}] {label}  {str(detail)[:180]}")
        if not good:
            self.fails.append((label, res))
        return good

    def ev(self, code):
        return _call("eval", {"code": code})

    def evp(self, label, code):
        return self._ok(f"eval {label}", self.ev(code))

    def klass(self, name, superclass, package, slots=None, category=None):
        fields = " ".join(slots) if slots else ""
        args = {"class_name": name, "superclass_name": superclass,
                "fields": fields, "package_name": package}
        return self._ok(f"class {name}", _call("define_class", args))

    def method(self, class_name, source, protocol=None):
        sel = source.strip().split("\n")[0].strip()
        args = {"class_name": class_name, "source": source}
        if protocol:
            args["protocol"] = protocol
        return self._ok(f"method {class_name} >> {sel[:48]}",
                        _call("define_method", args))

    def test(self, class_name):
        r = _call("run_test", {"class_name": class_name})
        return self._ok(f"test {class_name}", r)

    def save(self):
        return self._ok("save_image", _call("save_image", {}))

    def report(self):
        print("\n==== SUMMARY ====")
        if not self.fails:
            print("ALL GREEN")
            return True
        for label, res in self.fails:
            print(f"  FAIL {label}: {res.get('error', res)}")
        print(f"{len(self.fails)} failure(s)")
        return False


if __name__ == "__main__":
    g = G()
    print(g.ev(sys.argv[1] if len(sys.argv) > 1 else "1 + 1"))
