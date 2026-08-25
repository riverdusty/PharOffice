from genie import G
g = G()
code = r"""[ | addr s line1 |
addr := NetNameResolver addressForName: 'image.email.clicks.co.za' timeout: 20.
s := ZdcSecureSocketStream openConnectionToHost: addr port: 443.
s sslSession serverName: 'image.email.clicks.co.za'.
s connect.
s nextPutAll: 'GET /lib/fe4111717564057d761070/m/1/770bec8c-faa4-4396-9a42-c87f75dec70a.png HTTP/1.1', String crlf.
s nextPutAll: 'Host: image.email.clicks.co.za', String crlf.
s nextPutAll: 'User-Agent: PharOffice', String crlf.
s nextPutAll: 'Connection: close', String crlf, String crlf.
s flush.
line1 := (ZnLineReader on: s) nextLine.
'STATUS LINE: ' , line1 ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print(g.ev(code).get("result"))
