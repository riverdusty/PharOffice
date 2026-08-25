from genie import G
g = G()
code = r"""[ | addr s reader line len bytes form |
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
len := 0.
line := reader nextLine.
[ line isEmpty ] whileFalse: [
	(line asLowercase beginsWith: 'content-length:') ifTrue: [
		len := (line copyFrom: (line indexOf: $:) + 1 to: line size) trimBoth asNumber ].
	line := reader nextLine ].
bytes := (s next: len) asByteArray.
form := ImageReadWriter formFromStream: bytes readStream.
{ len . bytes size . form class name . form width . form height } ] on: Error do: [ :e | { 'ERR' . e class name . (e messageText ifNil: [ '(nil)' ]) } ]"""
print(g.ev(code).get("result"))
