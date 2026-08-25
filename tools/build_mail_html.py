#!/usr/bin/env python3
"""MailItem HTML detection + extraction (works around the image's broken
MailMessage>>parseParts by splitting MIME parts from the raw source)."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

g.method("MailItem", """contentTypeString
	^ [ self message body contentType asLowercase ] on: Error do: [ :e | 'text/plain' ]""")

g.method("MailItem", """isHtml
	^ self htmlBody notNil""")

# Answer the HTML source of this message, or nil if it has none.
g.method("MailItem", """htmlBody
	| msg ct |
	msg := self message.
	ct := self contentTypeString.
	(ct includesSubstring: 'html') ifTrue: [ ^ self decodedBodyOf: msg ].
	(ct includesSubstring: 'multipart') ifTrue: [
		^ self htmlFrom: (self rawSource ifNil: [ '' ])
			boundary: ([ msg attachmentSeparator ] on: Error do: [ :e | nil ]) ].
	^ nil""")

# Best-effort plain-text-or-html body for display (used by the client).
g.method("MailItem", """displayBodyHtml
	"Answer HTML suitable for the web renderer: the message's HTML if any,
	otherwise its plain text escaped into a simple HTML paragraph."
	^ self htmlBody ifNil: [ self plainTextAsHtml ]""")
g.method("MailItem", """plainTextAsHtml
	| esc |
	esc := (self bodyText ifNil: [ '' ]) asString.
	esc := esc copyReplaceAll: '&' with: '&amp;'.
	esc := esc copyReplaceAll: '<' with: '&lt;'.
	esc := esc copyReplaceAll: (String with: Character lf) with: '<br>'.
	^ '<div>' , esc , '</div>'""")

# --- transfer decoding ------------------------------------------------------
g.method("MailItem", """decodedBodyOf: aMessage
	| te content |
	te := [ (aMessage fieldNamed: 'content-transfer-encoding' ifAbsent: [ nil ])
		ifNotNil: [ :f | f mainValue ] ] on: Error do: [ :e | nil ].
	content := [ aMessage body content ] on: Error do: [ :e | '' ].
	^ self decode: content transferEncoding: te""")
g.method("MailItem", """decode: aString transferEncoding: te
	| conv transferred |
	conv := (te isNil or: [ te trimBoth isEmpty ])
		ifTrue: [ nil ]
		ifFalse: [ MimeConverter forEncoding: te asLowercase trimBoth ].
	transferred := conv isNil
		ifTrue: [ aString ]
		ifFalse: [ [ conv mimeDecode: aString readStream as: String ] on: Error do: [ :e | aString ] ].
	^ [ transferred asByteArray utf8Decoded ] on: Error do: [ :e | transferred ]""")

# --- manual MIME part splitting ---------------------------------------------
g.method("MailItem", """splitString: aString on: aDelimiter
	| segments start idx |
	segments := OrderedCollection new.
	start := 1.
	[ idx := aString indexOfSubCollection: aDelimiter startingAt: start.
	  idx > 0 ] whileTrue: [
		segments add: (aString copyFrom: start to: idx - 1).
		start := idx + aDelimiter size ].
	segments add: (aString copyFrom: start to: aString size).
	^ segments""")

# Recursively search MIME parts of aRaw for a text/html part; answer its
# decoded HTML, or nil.
g.method("MailItem", """htmlFrom: aRaw boundary: aBoundary
	(aBoundary isNil or: [ aBoundary isEmpty ]) ifTrue: [ ^ nil ].
	(self splitString: aRaw on: '--' , aBoundary) do: [ :segment |
		| trimmed |
		trimmed := segment trimBoth.
		(trimmed notEmpty and: [ trimmed ~= '--' ]) ifTrue: [
			| headers body ct te |
			headers := self headersOf: segment.
			body := self bodyOf: segment.
			ct := (self headerValueIn: headers named: 'content-type') asLowercase.
			(ct includesSubstring: 'text/html') ifTrue: [
				te := self headerValueIn: headers named: 'content-transfer-encoding'.
				^ self decode: body transferEncoding: te ].
			(ct includesSubstring: 'multipart') ifTrue: [
				| nested |
				nested := self htmlFrom: body boundary: (self boundaryOf: ct).
				nested ifNotNil: [ ^ nested ] ] ] ].
	^ nil""")

# split a MIME part into its header block / body on the first blank line
g.method("MailItem", """blankLineIndexIn: aString
	| crlf lf |
	crlf := aString indexOfSubCollection: (String with: Character cr with: Character lf with: Character cr with: Character lf).
	lf := aString indexOfSubCollection: (String with: Character lf with: Character lf).
	(crlf > 0 and: [ lf = 0 or: [ crlf <= lf ] ]) ifTrue: [ ^ crlf -> 4 ].
	lf > 0 ifTrue: [ ^ lf -> 2 ].
	^ 0 -> 0""")
g.method("MailItem", """headersOf: aPart
	| split |
	split := self blankLineIndexIn: aPart.
	split key = 0 ifTrue: [ ^ aPart ].
	^ aPart copyFrom: 1 to: split key - 1""")
g.method("MailItem", """bodyOf: aPart
	| split |
	split := self blankLineIndexIn: aPart.
	split key = 0 ifTrue: [ ^ '' ].
	^ (aPart copyFrom: split key + split value to: aPart size) trimBoth""")

g.method("MailItem", """headerValueIn: aHeaderBlock named: aName
	| lower |
	lower := aName asLowercase.
	(aHeaderBlock lines) do: [ :line |
		(line asLowercase beginsWith: lower , ':') ifTrue: [
			^ (line copyFrom: (line indexOf: $:) + 1 to: line size) trimBoth ] ].
	^ ''""")
g.method("MailItem", """boundaryOf: aContentType
	| idx rest |
	idx := aContentType asLowercase indexOfSubCollection: 'boundary='.
	idx = 0 ifTrue: [ ^ nil ].
	rest := (aContentType copyFrom: idx + 9 to: aContentType size) trimBoth.
	(rest beginsWith: '\"') ifTrue: [
		rest := rest allButFirst.
		^ rest copyFrom: 1 to: ((rest indexOf: $\") - 1 max: 0) ].
	^ (rest substrings: '; ') ifEmpty: [ nil ] ifNotEmpty: [ :s | s first ]""")

g.report()
