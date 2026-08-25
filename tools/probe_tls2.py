from genie import G
g = G()
code = r"""[ | addr s reader line headers |
addr := NetNameResolver addressForName: 'image.email.clicks.co.za' timeout: 20.
s := ZdcSecureSocketStream openConnectionToHost: addr port: 443.
s sslSession serverName: 'image.email.clicks.co.za'.
s connect.
s nextPutAll: 'GET /lib/fe4111717564057d761070/m/1/770bec8c-faa4-4396-9a42-c87f75dec70a.png HTTP/1.1', String crlf.
s nextPutAll: 'Host: image.email.clicks.co.za', String crlf.
s nextPutAll: 'User-Agent: PharOffice', String crlf.
s nextPutAll: 'Connection: close', String crlf, String crlf.
s flush.
reader := ZnLineReader on: s.
headers := OrderedCollection new.
line := reader nextLine.
[ line isEmpty ] whileFalse: [ headers add: line. line := reader nextLine ].
headers ] on: Error do: [ :e | { 'ERR' . e class name . (e messageText ifNil: [ '(nil)' ]) } ]"""
r = g.ev(code)
import sys
sys.stdout.buffer.write((str(r.get("result")).replace(", ", "\n") + "\n").encode("utf-8"))
