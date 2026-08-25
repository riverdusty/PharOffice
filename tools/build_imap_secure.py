#!/usr/bin/env python3
"""ZdcSecureIMAPClient (Zodiac-Extra) — TLS IMAP with SNI. Reads lines via a
ZnLineReader (ZdcSecureSocketStream has no #nextLine), byte literals via next:,
and writes directly to the stream (no #sendCommand: on the secure stream)."""
from genie import G

g = G()
PKG = "Zodiac-Extra"

g.klass("ZdcSecureIMAPClient", "IMAPClient", PKG, ["sniHost", "lineReader"])
g.method("ZdcSecureIMAPClient class", "defaultPortNumber\n\t^ 993")
g.method("ZdcSecureIMAPClient class", "defaultPortForSSL\n\t^ 993")
g.method("ZdcSecureIMAPClient", "sniHost\n\t^ sniHost")
g.method("ZdcSecureIMAPClient", "sniHost: aString\n\tsniHost := aString")

g.method("ZdcSecureIMAPClient", """setupStream
	| s |
	s := ZdcSecureSocketStream openConnectionToHost: self host port: self port.
	sniHost ifNotNil: [ :h | s sslSession serverName: h ].
	s connect.
	self stream: s.
	lineReader := ZnLineReader on: s""")

g.method("ZdcSecureIMAPClient", """readRawLine
	^ lineReader nextLine""")
g.method("ZdcSecureIMAPClient", """readRawBytes: anInteger
	^ (self stream next: anInteger) asString""")
g.method("ZdcSecureIMAPClient", """writeCommand: aString
	self stream nextPutAll: aString; nextPutAll: String crlf; flush""")

g.report()
