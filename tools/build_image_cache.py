#!/usr/bin/env python3
"""Shared, thread-safe cache of fetched remote-image Forms (keyed by URL).
Avoids refetching the same image across renders / repeated <img> tags. Failed
fetches are negatively cached so dead URLs aren't retried every render."""
from genie import G

g = G()
PKG = "PharOffice-Web"

g.klass("PharoWebImageCache", "Object", PKG)
g.evp("PharoWebImageCache classvars",
      "PharoWebImageCache class instanceVariableNames: ''. "
      "PharoWebImageCache addClassVarNamed: #Cache. PharoWebImageCache addClassVarNamed: #Lock. true")

g.method("PharoWebImageCache class", """cache
	^ Cache ifNil: [ Cache := Dictionary new ]""")
g.method("PharoWebImageCache class", """lock
	^ Lock ifNil: [ Lock := Mutex new ]""")
g.method("PharoWebImageCache class", """reset
	self lock critical: [ Cache := Dictionary new ]""")
g.method("PharoWebImageCache class", """size
	^ self lock critical: [ self cache size ]""")
g.method("PharoWebImageCache class", "missingMarker\n\t^ #pharoWebMissingImage")

# raw accessors (used by tests + internals)
g.method("PharoWebImageCache class", """at: aUrl put: aFormOrMarker
	self lock critical: [ self cache at: aUrl put: aFormOrMarker ].
	^ aFormOrMarker""")
g.method("PharoWebImageCache class", """rawAt: aUrl
	^ self lock critical: [ self cache at: aUrl ifAbsent: [ nil ] ]""")

# main entry: cached Form, or fetch+decode+cache, or nil
g.method("PharoWebImageCache class", """formForUrl: aUrl
	| entry |
	entry := self rawAt: aUrl.
	entry ifNotNil: [ ^ entry == self missingMarker ifTrue: [ nil ] ifFalse: [ entry ] ].
	^ self fetchAndCache: aUrl""")
g.method("PharoWebImageCache class", """fetchAndCache: aUrl
	| bytes form |
	bytes := PharoWebHttp getBytes: aUrl.
	form := bytes ifNotNil: [ [ ImageReadWriter formFromStream: bytes readStream ] on: Error do: [ :e | nil ] ].
	self at: aUrl put: (form ifNil: [ self missingMarker ]).
	^ form""")

# route the renderer's remote fetch through the cache
g.method("PharoHtmlTextRenderer", """fetchImageForm: src
	(src beginsWith: 'cid:') ifTrue: [ ^ self resolveCid: (src allButFirst: 4) ].
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [
		^ PharoWebImageCache formForUrl: src ].
	^ nil""")

g.report()
