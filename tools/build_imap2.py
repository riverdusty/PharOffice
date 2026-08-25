#!/usr/bin/env python3
"""IMAPClient commands + LIST/FETCH parsing + IMAPFetchResult."""
from genie import G

g = G()
PKG = "Network-Protocols"

# ============================================================= IMAPFetchResult
g.klass("IMAPFetchResult", "Object", PKG, ["sequenceNumber", "uid", "flags", "rawData"])
for slot in ["sequenceNumber", "uid", "flags", "rawData"]:
    g.method("IMAPFetchResult", f"{slot}\n\t^ {slot}")
    g.method("IMAPFetchResult", f"{slot}: anObject\n\t{slot} := anObject")
g.method("IMAPFetchResult", """isSeen
	^ (flags ifNil: [ #(  ) ]) anySatisfy: [ :f | f asLowercase = '\\seen' ]""")
g.method("IMAPFetchResult", """printOn: aStream
	aStream nextPutAll: 'IMAPFetchResult(uid='; print: uid; nextPut: $)""")

# ===================================================== IMAPClient: quoting/parse
g.method("IMAPClient", """quote: aString
	^ String streamContents: [ :s |
		s nextPut: $".
		aString do: [ :c |
			(c = $" or: [ c = $\\ ]) ifTrue: [ s nextPut: $\\ ].
			s nextPut: c ].
		s nextPut: $" ]""")

# read the astring/quoted/NIL tokens out of a fragment like:  "." "INBOX.Sent"
g.method("IMAPClient", """tokensIn: aString
	| tokens stream |
	tokens := OrderedCollection new.
	stream := aString readStream.
	[ stream skipSeparators. stream atEnd ] whileFalse: [
		stream peek = $"
			ifTrue: [
				| buf |
				stream next.
				buf := String new writeStream.
				[ stream atEnd or: [ stream peek = $" ] ] whileFalse: [
					| c | c := stream next.
					c = $\\ ifTrue: [ c := stream next ].
					buf nextPut: c ].
				stream atEnd ifFalse: [ stream next ].
				tokens add: buf contents ]
			ifFalse: [
				| buf |
				buf := String new writeStream.
				[ stream atEnd or: [ stream peek isSeparator ] ] whileFalse: [ buf nextPut: stream next ].
				tokens add: buf contents ] ].
	^ tokens asArray""")

# extract the payload of the first {n} literal that readLogicalLine inlined
g.method("IMAPClient", """literalDataIn: aLine
	| brace close len dataStart |
	brace := aLine indexOf: ${.
	brace = 0 ifTrue: [ ^ nil ].
	close := aLine indexOf: $} startingAt: brace.
	close = 0 ifTrue: [ ^ nil ].
	len := (aLine copyFrom: brace + 1 to: close - 1) asNumber.
	dataStart := close + 1.
	^ aLine copyFrom: dataStart to: (dataStart + len - 1 min: aLine size)""")

# =============================================================== IMAPClient: auth
g.method("IMAPClient", """loginUser: userName password: password
	self user: userName.
	self password: password.
	^ self login""")
g.method("IMAPClient", """login
	self user ifNil: [ ^ self ].
	^ self checkedCommand: 'LOGIN ' , (self quote: self user) , ' ' , (self quote: self password)""")

# =========================================================== IMAPClient: commands
g.method("IMAPClient", """capability
	| r line |
	r := self checkedCommand: 'CAPABILITY'.
	line := (r untagged detect: [ :u | u asUppercase beginsWith: 'CAPABILITY' ] ifNone: [ '' ]).
	capabilities := (line substrings: ' ') allButFirst.
	^ capabilities""")

g.method("IMAPClient", """mailboxes
	"Answer all mailboxes via LIST as IMAPMailbox instances."
	| r |
	r := self checkedCommand: 'LIST "" "*"'.
	^ (r untagged
		select: [ :u | u asUppercase beginsWith: 'LIST ' ])
		collect: [ :u | self parseListLine: u ]""")

g.method("IMAPClient", """parseListLine: aLine
	| open close flags rest tokens delim name |
	open := aLine indexOf: $(.
	close := aLine indexOf: $) startingAt: open.
	flags := (aLine copyFrom: open + 1 to: close - 1) substrings: ' '.
	rest := (aLine copyFrom: close + 1 to: aLine size) trimBoth.
	tokens := self tokensIn: rest.
	delim := tokens at: 1 ifAbsent: [ '/' ].
	name := tokens at: 2 ifAbsent: [ '' ].
	delim = 'NIL' ifTrue: [ delim := '' ].
	^ IMAPMailbox name: name delimiter: delim flags: flags""")

g.method("IMAPClient", """select: aMailboxName
	"Open a mailbox read/write; answer the EXISTS message count."
	| r |
	r := self checkedCommand: 'SELECT ' , (self quote: aMailboxName).
	selectedMailbox := aMailboxName.
	^ self existsCountFrom: r""")
g.method("IMAPClient", """examine: aMailboxName
	"Open a mailbox read-only; answer the EXISTS message count."
	| r |
	r := self checkedCommand: 'EXAMINE ' , (self quote: aMailboxName).
	selectedMailbox := aMailboxName.
	^ self existsCountFrom: r""")
g.method("IMAPClient", """existsCountFrom: aResponse
	| line |
	line := aResponse untagged detect: [ :u | u asUppercase endsWith: 'EXISTS' ] ifNone: [ nil ].
	^ line isNil ifTrue: [ 0 ] ifFalse: [ (line substrings: ' ') first asNumber ]""")

g.method("IMAPClient", """fetch: aSequenceSet items: anItemString
	"Low-level FETCH; answer a collection of IMAPFetchResult."
	| r |
	r := self checkedCommand: 'FETCH ' , aSequenceSet , ' ' , anItemString.
	^ (r untagged select: [ :u | (u asUppercase includesSubstring: ' FETCH ') or: [ u asUppercase includesSubstring: 'FETCH (' ] ])
		collect: [ :u | self parseFetchLine: u ]""")
g.method("IMAPClient", """uidFetch: aSequenceSet items: anItemString
	| r |
	r := self checkedCommand: 'UID FETCH ' , aSequenceSet , ' ' , anItemString.
	^ (r untagged select: [ :u | u asUppercase includesSubstring: 'FETCH (' ])
		collect: [ :u | self parseFetchLine: u ]""")

g.method("IMAPClient", """parseFetchLine: aLine
	| result seqEnd uidIdx flagsIdx |
	result := IMAPFetchResult new.
	seqEnd := aLine indexOf: $  .
	result sequenceNumber: (aLine copyFrom: 1 to: seqEnd - 1) asNumber.
	uidIdx := aLine asUppercase indexOfSubCollection: 'UID '.
	uidIdx > 0 ifTrue: [
		| tail | tail := aLine copyFrom: uidIdx + 4 to: aLine size.
		result uid: (tail readStream upTo: $ ) asNumber ].
	flagsIdx := aLine asUppercase indexOfSubCollection: 'FLAGS ('.
	flagsIdx > 0 ifTrue: [
		| close | close := aLine indexOf: $) startingAt: flagsIdx.
		result flags: ((aLine copyFrom: flagsIdx + 7 to: close - 1) substrings: ' ') ].
	result rawData: (self literalDataIn: aLine).
	^ result""")

# --- convenience: headers / full message / flags -----------------------------
g.method("IMAPClient", """fetchHeaders: aSequenceSet
	^ self fetch: aSequenceSet items: '(UID FLAGS BODY.PEEK[HEADER])'""")
g.method("IMAPClient", """fetchMessage: aSequenceSet
	"Answer the raw RFC822 source of one message (BODY[] as PEEK)."
	| results |
	results := self fetch: aSequenceSet items: '(UID BODY.PEEK[])'.
	^ results isEmpty ifTrue: [ nil ] ifFalse: [ results first rawData ]""")
g.method("IMAPClient", """markSeen: aSequenceSet
	^ self checkedCommand: 'STORE ' , aSequenceSet , ' +FLAGS (\\Seen)'""")
g.method("IMAPClient", """deleteMessage: aSequenceSet
	self checkedCommand: 'STORE ' , aSequenceSet , ' +FLAGS (\\Deleted)'.
	^ self checkedCommand: 'EXPUNGE'""")

g.method("IMAPClient", """logout
	self isConnected ifFalse: [ ^ self ].
	[ self command: 'LOGOUT' ] on: Error do: [ :e | ]""")

g.report()
