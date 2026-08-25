#!/usr/bin/env python3
"""RFC 2047 encoded-word decoding for mail headers (garbled subjects/from),
plus a more useful image placeholder in the renderer."""
from genie import G

g = G()

# --- RFC 2047: decode =?charset?B/Q?text?= sequences in a header value -------
g.method("MailItem", """decodeHeader: s
	| out i n start lastWasEncoded |
	(s isNil or: [ (s includesSubstring: '=?') not ]) ifTrue: [ ^ s ].
	out := String new writeStream.
	i := 1. n := s size. lastWasEncoded := false.
	[ i <= n ] whileTrue: [
		start := s indexOfSubCollection: '=?' startingAt: i.
		start = 0 ifTrue: [ out nextPutAll: (s copyFrom: i to: n). ^ out contents ].
		self
			decodeWordIn: s from: start
			ifWord: [ :decoded :endIndex |
				| between |
				between := s copyFrom: i to: start - 1.
				(lastWasEncoded and: [ between trimBoth isEmpty ]) ifFalse: [ out nextPutAll: between ].
				out nextPutAll: decoded.
				i := endIndex. lastWasEncoded := true ]
			ifNotWord: [
				out nextPutAll: (s copyFrom: i to: start + 1).
				i := start + 2. lastWasEncoded := false ] ].
	^ out contents""")

g.method("MailItem", """decodeWordIn: s from: start ifWord: wordBlock ifNotWord: notBlock
	"Parse an encoded-word =?charset?enc?text?= at index start. On success call
	wordBlock with decodedString and the index just after the word."
	| p q1 q2 close charset enc text |
	p := start + 2.
	q1 := s indexOf: $? startingAt: p.
	q1 = 0 ifTrue: [ ^ notBlock value ].
	q2 := s indexOf: $? startingAt: q1 + 1.
	q2 = 0 ifTrue: [ ^ notBlock value ].
	close := s indexOfSubCollection: '?=' startingAt: q2 + 1.
	close = 0 ifTrue: [ ^ notBlock value ].
	charset := s copyFrom: p to: q1 - 1.
	enc := s copyFrom: q1 + 1 to: q2 - 1.
	text := s copyFrom: q2 + 1 to: close - 1.
	^ wordBlock
		value: (self decodeEncodedWordCharset: charset encoding: enc text: text)
		value: close + 2""")

g.method("MailItem", """decodeEncodedWordCharset: charset encoding: enc text: text
	| bytes |
	bytes := (enc asUppercase = 'B')
		ifTrue: [ [ text base64Decoded ] on: Error do: [ :e | text asByteArray ] ]
		ifFalse: [ self decodeQText: text ].
	^ self decodeBytes: bytes charset: charset""")

g.method("MailItem", """decodeQText: text
	| out i |
	out := WriteStream on: (ByteArray new: text size).
	i := 1.
	[ i <= text size ] whileTrue: [
		| c |
		c := text at: i.
		c = $_ ifTrue: [ out nextPut: 32. i := i + 1 ]
		ifFalse: [ (c = $= and: [ i + 2 <= text size ])
			ifTrue: [ out nextPut: ([ Integer readFrom: (text copyFrom: i + 1 to: i + 2) readStream base: 16 ] on: Error do: [ :e | 63 ]). i := i + 3 ]
			ifFalse: [ out nextPut: (c asInteger min: 255). i := i + 1 ] ] ].
	^ out contents""")

g.method("MailItem", """decodeBytes: aByteArray charset: aCharset
	| cs |
	cs := (aCharset ifNil: [ '' ]) asLowercase.
	(cs includesSubstring: 'utf-8') | (cs includesSubstring: 'utf8')
		ifTrue: [ ^ [ aByteArray utf8Decoded ] on: Error do: [ :e | aByteArray asString ] ].
	^ aByteArray asString""")

# --- apply decoding to the displayed header fields --------------------------
g.method("MailItem", """subject
	^ subject ifNil: [ subject := self decodeHeader: (self headerValue: 'subject') ]""")
g.method("MailItem", """fromField
	^ fromField ifNil: [ fromField := self decodeHeader: (self headerValue: 'from') ]""")
g.method("MailItem", """toField
	^ toField ifNil: [ toField := self decodeHeader: (self headerValue: 'to') ]""")

# --- a more useful image placeholder ----------------------------------------
g.method("PharoHtmlTextRenderer", """visitImage: el attributes: attrs
	| alt src label |
	alt := (el attributeAt: 'alt' ifAbsent: [ '' ]) trimBoth.
	src := (el attributeAt: 'src' ifAbsent: [ '' ]) trimBoth.
	label := alt notEmpty
		ifTrue: [ alt ]
		ifFalse: [ src notEmpty ifTrue: [ src copyFrom: 1 to: (src size min: 60) ] ifFalse: [ 'image' ] ].
	self emit: '[Image: ' , label , ']' attributes: (attrs copyWith: (TextColor color: Color gray))""")

g.report()
