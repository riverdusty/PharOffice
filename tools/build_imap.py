#!/usr/bin/env python3
"""IMAPClient for Pharo Core (Network-Protocols) — a ProtocolClient sibling of
POP3Client/SMTPClient. Tagged IMAP4rev1 with literal-aware response reading."""
from genie import G

g = G()
PKG = "Network-Protocols"

# ================================================================= IMAPMailbox
# One mailbox as returned by LIST: name, hierarchy delimiter, flags.
g.klass("IMAPMailbox", "Object", PKG, ["name", "delimiter", "flags"])
for slot in ["name", "delimiter", "flags"]:
    g.method("IMAPMailbox", f"{slot}\n\t^ {slot}")
    g.method("IMAPMailbox", f"{slot}: anObject\n\t{slot} := anObject")
g.method("IMAPMailbox", """hasFlag: aString
	^ (flags ifNil: [ #(  ) ]) anySatisfy: [ :f | f asLowercase = aString asLowercase ]""")
g.method("IMAPMailbox", """isSelectable
	^ (self hasFlag: '\\Noselect') not""")
g.method("IMAPMailbox", """pathComponents
	^ (delimiter isNil or: [ delimiter isEmpty ])
		ifTrue: [ { name } ]
		ifFalse: [ name substrings: delimiter ]""")
g.method("IMAPMailbox", """printOn: aStream
	aStream nextPutAll: 'IMAPMailbox('; nextPutAll: (name ifNil: [ '?' ]); nextPut: $)""")
g.method("IMAPMailbox class", """name: aName delimiter: aDelim flags: aFlags
	^ self new name: aName; delimiter: aDelim; flags: aFlags; yourself""")

# ================================================================ IMAPResponse
# The result of a tagged command: the completion status + all untagged lines.
g.klass("IMAPResponse", "Object", PKG, ["tag", "status", "text", "untagged"])
g.method("IMAPResponse", "initialize\n\tsuper initialize.\n\tuntagged := OrderedCollection new")
for slot in ["tag", "status", "text", "untagged"]:
    g.method("IMAPResponse", f"{slot}\n\t^ {slot}")
    g.method("IMAPResponse", f"{slot}: anObject\n\t{slot} := anObject")
g.method("IMAPResponse", "isOk\n\t^ status = #OK")
g.method("IMAPResponse", "isNo\n\t^ status = #NO")
g.method("IMAPResponse", "isBad\n\t^ status = #BAD")
g.method("IMAPResponse", """untaggedMatching: aBlock
	^ untagged select: aBlock""")
g.method("IMAPResponse", """printOn: aStream
	aStream nextPutAll: 'IMAPResponse('; print: status; nextPut: $)""")

# ================================================================== IMAPClient
g.klass("IMAPClient", "ProtocolClient", PKG, ["tagCounter", "capabilities", "selectedMailbox"])
g.method("IMAPClient", "initialize\n\tsuper initialize.\n\ttagCounter := 0")
g.method("IMAPClient class", "defaultPortNumber\n\t^ 143")
g.method("IMAPClient", "selectedMailbox\n\t^ selectedMailbox")
g.method("IMAPClient", "capabilities\n\t^ capabilities ifNil: [ #(  ) ]")

# --- tags
g.method("IMAPClient", """nextTag
	tagCounter := tagCounter + 1.
	^ 'A' , (tagCounter printPaddedWith: $0 to: 4)""")

# --- connection: IMAP greeting is untagged '* OK ...', no auto-login.
# Transport reads/writes go through readRawLine/readRawBytes:/writeCommand: and
# setupStream so the TLS subclass (ZdcSecureIMAPClient) can override them.
g.method("IMAPClient", """ensureConnection
	self isConnected ifTrue: [ ^ self ].
	self stream ifNotNil: [ self stream close ].
	self setupStream.
	self readGreeting""")
g.method("IMAPClient", """setupStream
	self stream: (SocketStream openConnectionToHost: self host port: self port)""")
g.method("IMAPClient", """readRawLine
	^ self stream nextLine""")
g.method("IMAPClient", """readRawBytes: anInteger
	^ self stream next: anInteger""")
g.method("IMAPClient", """writeCommand: aString
	self stream sendCommand: aString""")
g.method("IMAPClient", """readGreeting
	| line |
	line := self readRawLine.
	(line notNil and: [ line beginsWith: '* ' ]) ifFalse: [
		^ (TelnetProtocolError protocolInstance: self) signal: 'Unexpected IMAP greeting: ' , (line ifNil: [ '(nil)' ]) ].
	^ line""")

# --- literal-aware line reading: assembles one logical line, inlining {n} literals
g.method("IMAPClient", """literalLengthOf: aLine
	"If aLine ends with an IMAP literal spec {n}, answer n, else nil."
	| open digits |
	(aLine notEmpty and: [ aLine last = $} ]) ifFalse: [ ^ nil ].
	open := aLine lastIndexOf: ${.
	open = 0 ifTrue: [ ^ nil ].
	digits := aLine copyFrom: open + 1 to: aLine size - 1.
	(digits notEmpty and: [ digits allSatisfy: [ :c | c isDigit ] ])
		ifTrue: [ ^ digits asNumber ]
		ifFalse: [ ^ nil ]""")
g.method("IMAPClient", """readLogicalLine
	| line len literal |
	line := self readRawLine.
	line ifNil: [ ^ nil ].
	[ len := self literalLengthOf: line. len notNil ] whileTrue: [
		literal := self readBytes: len.
		line := line , literal , (self readRawLine ifNil: [ '' ]) ].
	^ line""")
g.method("IMAPClient", """readBytes: anInteger
	"Read exactly anInteger raw bytes as a String (literals may contain CRLFs)."
	| buffer |
	buffer := String new writeStream.
	[ buffer position < anInteger ] whileTrue: [
		| chunk |
		chunk := self readRawBytes: (anInteger - buffer position).
		(chunk isNil or: [ chunk isEmpty ]) ifTrue: [ ^ buffer contents ].
		buffer nextPutAll: chunk asString ].
	^ buffer contents""")

# --- send a tagged command and collect the response
g.method("IMAPClient", """command: aCommandString
	| tag |
	self ensureConnection.
	tag := self nextTag.
	self writeCommand: tag , ' ' , aCommandString.
	^ self readResponseForTag: tag""")
g.method("IMAPClient", """readResponseForTag: aTag
	| response line |
	response := IMAPResponse new tag: aTag; yourself.
	[ line := self readLogicalLine. line notNil ] whileTrue: [
		(line beginsWith: aTag , ' ')
			ifTrue: [
				| rest |
				rest := (line allButFirst: aTag size + 1) trimBoth.
				response status: (rest substrings: ' ') first asUppercase asSymbol.
				response text: rest.
				^ response ]
			ifFalse: [ (line beginsWith: '* ') ifTrue: [ response untagged add: (line allButFirst: 2) ] ] ].
	^ (TelnetProtocolError protocolInstance: self) signal: 'IMAP connection closed before tagged response ' , aTag""")

# --- checked command: raise on NO/BAD
g.method("IMAPClient", """checkedCommand: aCommandString
	| r |
	r := self command: aCommandString.
	r isOk ifFalse: [
		(TelnetProtocolError protocolInstance: self)
			signal: 'IMAP ' , r status , ': ' , (r text ifNil: [ aCommandString ]) ].
	^ r""")

g.report()
