#!/usr/bin/env python3
"""SNI-aware secure POP3/SMTP clients + route backends through them + a
connection diagnostic. Fixes 'Invalid STAT response' against SNI-only servers."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

# ---------------------------------------------- SNI-aware secure POP3 client
g.klass("PharoMailSecurePop3Client", "ZdcSecurePOP3Client", PKG, ["sniHost"])
g.method("PharoMailSecurePop3Client", "sniHost\n\t^ sniHost")
g.method("PharoMailSecurePop3Client", "sniHost: aString\n\tsniHost := aString")
# same as the superclass, but sets the TLS SNI server name before connecting
g.method("PharoMailSecurePop3Client", """setupStreamForSSL
	| s |
	s := ZdcSecureSocketStream openConnectionToHost: self host port: self port.
	sniHost ifNotNil: [ :h | s sslSession serverName: h ].
	s connect.
	self stream: s.
	self logVerbose: 'SSL Connect OK (SNI: ' , (sniHost ifNil: [ '-' ]) , ').'""")

# ---------------------------------------------- SNI-aware secure SMTP client
g.klass("PharoMailSecureSmtpClient", "ZdcSecureSMTPClient", PKG, ["sniHost"])
g.method("PharoMailSecureSmtpClient", "sniHost\n\t^ sniHost")
g.method("PharoMailSecureSmtpClient", "sniHost: aString\n\tsniHost := aString")
g.method("PharoMailSecureSmtpClient", """setupStreamForSSL
	| s |
	s := ZdcSecureSocketStream openConnectionToHost: self host port: self port.
	sniHost ifNotNil: [ :h | s sslSession serverName: h ].
	s connect.
	self stream: s.
	self logVerbose: 'SSL Connect OK (SNI: ' , (sniHost ifNil: [ '-' ]) , ').'.
	self checkResponse""")
# STARTTLS: base opens plain, EHLO, STARTTLS, then upgrades the SAME stream in place.
# ZdcSecureSocketStream>>startTLS negotiates on the live socket; set SNI first.
g.method("PharoMailSecureSmtpClient", """startTLS
	(self stream respondsTo: #sslSession) ifTrue: [
		sniHost ifNotNil: [ :h | self stream sslSession serverName: h ] ].
	^ super startTLS""")

# ---------------------------------------------- route Pop3Backend through it
g.method("Pop3Backend", """openClient
	| client addr |
	account incomingSecurity = #none ifTrue: [
		client := POP3Client openOnHostNamed: account incomingHost port: account incomingPort.
		client loginUser: account incomingUser password: account incomingPassword.
		^ client ].
	addr := NetNameResolver addressForName: account incomingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [
		^ self error: 'Cannot resolve ' , account incomingHost ].
	client := PharoMailSecurePop3Client new.
	client sniHost: account incomingHost.
	client openOnHost: addr port: account incomingPort.
	client loginUser: account incomingUser password: account incomingPassword.
	^ client""")

# ---------------------------------------------- route SmtpSender through it
g.method("SmtpSender", """openSecureClient
	| client addr |
	client := PharoMailSecureSmtpClient new.
	client sniHost: account outgoingHost.
	account outgoingSecurity = #starttls
		ifTrue: [ client useStartTLS ]
		ifFalse: [ client useSSL ].
	addr := NetNameResolver addressForName: account outgoingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ])
		ifTrue: [ ^ self error: 'Cannot resolve ' , account outgoingHost ].
	client openOnHost: addr port: account outgoingPort.
	^ client""")

# ---------------------------------------------- connection diagnostic
# Returns a human-readable transcript of the POP3 dialogue (server greeting +
# CAPA + STAT). Does NOT print the password. Runs synchronously.
g.method("Pop3Backend", """diagnose
	^ String streamContents: [ :out |
		| client count |
		out nextPutAll: 'Connecting to '; nextPutAll: account incomingHost;
			nextPut: $:; print: account incomingPort;
			nextPutAll: ' security='; print: account incomingSecurity; cr.
		[ client := self openClient.
		  out nextPutAll: 'Login OK. Greeting/last: '; nextPutAll: client lastResponse; cr.
		  count := client messageCount.
		  out nextPutAll: 'STAT OK. messageCount='; print: count; cr.
		  client quit ]
		on: Error
		do: [ :e | out nextPutAll: 'FAILED: '; nextPutAll: e class name;
			nextPutAll: ' -> '; nextPutAll: (e messageText ifNil: [ '' ]); cr ].
		[ client ifNotNil: [ client close ] ] on: Error do: [ :e2 | ] ]""")
g.method("MailAccount", "diagnoseIncoming\n\t^ self backend diagnose")

g.report()
