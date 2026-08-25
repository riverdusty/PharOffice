#!/usr/bin/env python3
"""SNI-aware HTTP(S) byte fetcher for images. ZnClient omits TLS SNI, so
CDN-hosted (Akamai/CloudFront) email images fail; this uses ZdcSecureSocketStream
with sslSession serverName: (the proven path)."""
from genie import G

g = G()
PKG = "PharOffice-Web"

g.klass("PharoWebHttp", "Object", PKG)

g.method("PharoWebHttp class", """getBytes: aUrlString
	"Answer the response body as a ByteArray, or nil on failure. Follows redirects."
	^ self getBytes: aUrlString depth: 0""")

g.method("PharoWebHttp class", """getBytes: aUrlString depth: n
	n > 5 ifTrue: [ ^ nil ].
	^ [ self basicGet: aUrlString depth: n ] on: Error do: [ :e | nil ]""")

g.method("PharoWebHttp class", """basicGet: aUrlString depth: n
	| parts scheme host port path stream reader line status len loc |
	parts := self parseUrl: aUrlString.
	parts ifNil: [ ^ nil ].
	scheme := parts at: 1. host := parts at: 2. port := parts at: 3. path := parts at: 4.
	stream := scheme = 'https'
		ifTrue: [ self openSecureTo: host port: port ]
		ifFalse: [ SocketStream openConnectionToHostNamed: host port: port ].
	stream ifNil: [ ^ nil ].
	[ stream nextPutAll: 'GET ' , path , ' HTTP/1.1' , String crlf.
	  stream nextPutAll: 'Host: ' , host , String crlf.
	  stream nextPutAll: 'User-Agent: PharOffice/1.0' , String crlf.
	  stream nextPutAll: 'Accept: image/*,*/*' , String crlf.
	  stream nextPutAll: 'Connection: close' , String crlf , String crlf.
	  stream flush.
	  reader := ZnLineReader on: stream.
	  line := reader nextLine.
	  status := ((line substrings: ' ') at: 2 ifAbsent: [ '0' ]) asInteger.
	  len := nil. loc := nil.
	  [ line := reader nextLine. line isEmpty ] whileFalse: [
		(line asLowercase beginsWith: 'content-length:') ifTrue: [ len := (line copyAfter: $:) trimBoth asInteger ].
		(line asLowercase beginsWith: 'location:') ifTrue: [ loc := (line copyAfter: $:) trimBoth ] ].
	  (status between: 300 and: 399) ifTrue: [
		^ loc ifNil: [ nil ] ifNotNil: [ self getBytes: (self resolve: loc against: host scheme: scheme) depth: n + 1 ] ].
	  status = 200 ifFalse: [ ^ nil ].
	  ^ len notNil
		ifTrue: [ (stream next: len) asByteArray ]
		ifFalse: [ stream upToEnd asByteArray ] ]
	ensure: [ [ stream close ] on: Error do: [ :e | ] ]""")

g.method("PharoWebHttp class", """openSecureTo: host port: port
	| addr s |
	addr := NetNameResolver addressForName: host timeout: 20.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [ ^ nil ].
	s := ZdcSecureSocketStream openConnectionToHost: addr port: port.
	s sslSession serverName: host.
	s connect.
	^ s""")

g.method("PharoWebHttp class", """parseUrl: aUrlString
	"-> { scheme. host. port. pathAndQuery } or nil"
	| s scheme rest slash hostPort host port |
	s := aUrlString trimBoth.
	(s includesSubstring: '://') ifFalse: [ ^ nil ].
	scheme := (s copyUpToSubstring: '://') asLowercase.
	rest := s allButFirst: ((s indexOfSubCollection: '://') + 2).
	slash := rest indexOf: $/.
	hostPort := slash = 0 ifTrue: [ rest ] ifFalse: [ rest copyFrom: 1 to: slash - 1 ].
	host := (hostPort includes: $:) ifTrue: [ hostPort copyUpTo: $: ] ifFalse: [ hostPort ].
	port := (hostPort includes: $:) ifTrue: [ (hostPort copyAfter: $:) asInteger ] ifFalse: [ scheme = 'https' ifTrue: [ 443 ] ifFalse: [ 80 ] ].
	^ { scheme. host. port. (slash = 0 ifTrue: [ '/' ] ifFalse: [ rest copyFrom: slash to: rest size ]) }""")

g.method("PharoWebHttp class", """resolve: aLocation against: host scheme: scheme
	(aLocation includesSubstring: '://') ifTrue: [ ^ aLocation ].
	(aLocation beginsWith: '/') ifTrue: [ ^ scheme , '://' , host , aLocation ].
	^ scheme , '://' , host , '/' , aLocation""")

# --- route the renderer's image fetch through PharoWebHttp -------------------
g.method("PharoHtmlTextRenderer", """fetchImageForm: src
	(src beginsWith: 'cid:') ifTrue: [ ^ self resolveCid: (src allButFirst: 4) ].
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [
		| bytes |
		bytes := PharoWebHttp getBytes: src.
		bytes ifNil: [ ^ nil ].
		^ [ ImageReadWriter formFromStream: bytes readStream ] on: Error do: [ :e | nil ] ].
	^ nil""")

g.report()
