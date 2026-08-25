#!/usr/bin/env python3
"""Offline IMAP tests using a scripted mock stream (Network-Tests).
No network — validates tag/response/literal/LIST/FETCH parsing."""
from genie import G

g = G()
TP = "Network-Tests"

# ------------------------------------------------------- scripted mock stream
# Plays canned server bytes; captures what the client sends.
g.klass("IMAPMockStream", "Object", TP, ["serverStream", "sent"])
g.method("IMAPMockStream class", """script: aString
	^ self new setScript: aString""")
g.method("IMAPMockStream", """setScript: aString
	serverStream := aString readStream.
	sent := String new writeStream""")
g.method("IMAPMockStream", "isConnected\n\t^ true")
g.method("IMAPMockStream", "sentText\n\t^ sent contents")
g.method("IMAPMockStream", """sendCommand: aString
	sent nextPutAll: aString; nextPutAll: String crlf""")
g.method("IMAPMockStream", "nextPutAll: aString\n\tsent nextPutAll: aString")
g.method("IMAPMockStream", "flush\n\t^ self")
g.method("IMAPMockStream", "close\n\t^ self")
g.method("IMAPMockStream", """next: anInteger
	^ serverStream next: anInteger""")
g.method("IMAPMockStream", """nextLine
	| line |
	serverStream atEnd ifTrue: [ ^ nil ].
	line := serverStream upTo: Character lf.
	(line notEmpty and: [ line last = Character cr ]) ifTrue: [ line := line allButLast ].
	^ line""")

# --------------------------------------------------------------- the tests
g.klass("IMAPClientTest", "TestCase", TP, ["client"])
g.method("IMAPClientTest", """clientOn: aScript
	| c |
	c := IMAPClient new.
	c stream: (IMAPMockStream script: aScript).
	^ c""")
g.method("IMAPClientTest", "crlf\n\t^ String crlf")

g.method("IMAPClientTest", """testTagIncrements
	| c |
	c := IMAPClient new.
	self assert: c nextTag equals: 'A0001'.
	self assert: c nextTag equals: 'A0002'""")

g.method("IMAPClientTest", """testLoginSendsQuotedCredentials
	| c |
	c := self clientOn: 'A0001 OK LOGIN completed' , self crlf.
	c loginUser: 'me@x.org' password: 'p@ss'.
	self assert: (c stream sentText includesSubstring: 'A0001 LOGIN "me@x.org" "p@ss"')""")

g.method("IMAPClientTest", """testLoginFailureRaises
	| c |
	c := self clientOn: 'A0001 NO [AUTHENTICATIONFAILED] bad creds' , self crlf.
	self should: [ c loginUser: 'me' password: 'wrong' ] raise: Error""")

g.method("IMAPClientTest", """testCapabilityParsed
	| c caps |
	c := self clientOn: '* CAPABILITY IMAP4rev1 IDLE UIDPLUS' , self crlf , 'A0001 OK done' , self crlf.
	caps := c capability.
	self assert: (caps includes: 'IDLE').
	self assert: (caps includes: 'UIDPLUS')""")

g.method("IMAPClientTest", """testListParsesNestedMailboxes
	| c boxes inbox sent |
	c := self clientOn: (String streamContents: [ :s |
		s nextPutAll: '* LIST (\\HasNoChildren) "." "INBOX"'; nextPutAll: self crlf.
		s nextPutAll: '* LIST (\\HasChildren) "." "INBOX.Work"'; nextPutAll: self crlf.
		s nextPutAll: '* LIST (\\HasNoChildren) "." "INBOX.Work.2026"'; nextPutAll: self crlf.
		s nextPutAll: 'A0001 OK LIST completed'; nextPutAll: self crlf ]).
	boxes := c mailboxes.
	self assert: boxes size equals: 3.
	inbox := boxes first.
	self assert: inbox name equals: 'INBOX'.
	self assert: inbox delimiter equals: '.'.
	sent := boxes last.
	self assert: sent pathComponents equals: #( 'INBOX' 'Work' '2026' )""")

g.method("IMAPClientTest", """testSelectReturnsExists
	| c n |
	c := self clientOn: (String streamContents: [ :s |
		s nextPutAll: '* 17 EXISTS'; nextPutAll: self crlf.
		s nextPutAll: '* 2 RECENT'; nextPutAll: self crlf.
		s nextPutAll: 'A0001 OK [READ-WRITE] SELECT completed'; nextPutAll: self crlf ]).
	n := c select: 'INBOX'.
	self assert: n equals: 17.
	self assert: c selectedMailbox equals: 'INBOX'.
	self assert: (c stream sentText includesSubstring: 'A0001 SELECT "INBOX"')""")

g.method("IMAPClientTest", """testFetchHeadersParsesLiteralAndFlags
	| c results r headerText |
	headerText := 'Subject: Hi there' , self crlf , 'From: alice@x.org' , self crlf.
	c := self clientOn: (String streamContents: [ :s |
		s nextPutAll: '* 1 FETCH (UID 42 FLAGS (\\Seen) BODY[HEADER] {'.
		s print: headerText size. s nextPutAll: '}'; nextPutAll: self crlf.
		s nextPutAll: headerText.
		s nextPutAll: ')'; nextPutAll: self crlf.
		s nextPutAll: 'A0001 OK FETCH completed'; nextPutAll: self crlf ]).
	results := c fetchHeaders: '1'.
	self assert: results size equals: 1.
	r := results first.
	self assert: r uid equals: 42.
	self assert: r sequenceNumber equals: 1.
	self assert: (r flags includes: '\\Seen').
	self assert: (r rawData includesSubstring: 'Subject: Hi there').
	self assert: (r rawData includesSubstring: 'alice@x.org')""")

g.method("IMAPClientTest", """testFetchMessageReturnsRawSource
	| c raw body |
	body := 'From: a@b.c' , self crlf , self crlf , 'Hello body.' , self crlf.
	c := self clientOn: (String streamContents: [ :s |
		s nextPutAll: '* 1 FETCH (UID 7 BODY[] {'.
		s print: body size. s nextPutAll: '}'; nextPutAll: self crlf.
		s nextPutAll: body.
		s nextPutAll: ')'; nextPutAll: self crlf.
		s nextPutAll: 'A0001 OK FETCH completed'; nextPutAll: self crlf ]).
	raw := c fetchMessage: '1'.
	self assert: (raw includesSubstring: 'Hello body.')""")

g.method("IMAPClientTest", """testQuoteEscapesSpecials
	| c |
	c := IMAPClient new.
	self assert: (c quote: 'a"b\\c') equals: '"a\\"b\\\\c"'""")

g.report()
