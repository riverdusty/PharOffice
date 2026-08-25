Class {
	#name : 'MailItem',
	#superclass : 'Object',
	#instVars : [
		'uid',
		'subject',
		'fromField',
		'toField',
		'date',
		'seen',
		'flagged',
		'size',
		'rawSource',
		'message',
		'folder',
		'inlineImages'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailItem class >> fromMailMessage: aMailMessage [

	^ self fromRawSource: aMailMessage text
]

{ #category : 'as yet unclassified' }
MailItem class >> fromRawSource: aString [

	^ self new
		  rawSource: aString;
		  yourself
]

{ #category : 'as yet unclassified' }
MailItem >> blankLineIndexIn: aString [

	| crlf lf |
	crlf := aString indexOfSubCollection: (String
			         with: Character cr
			         with: Character lf
			         with: Character cr
			         with: Character lf).
	lf := aString indexOfSubCollection: (String with: Character lf with: Character lf).
	(crlf > 0 and: [ lf = 0 or: [ crlf <= lf ] ]) ifTrue: [ ^ crlf -> 4 ].
	lf > 0 ifTrue: [ ^ lf -> 2 ].
	^ 0 -> 0
]

{ #category : 'as yet unclassified' }
MailItem >> bodyOf: aPart [

	| split |
	split := self blankLineIndexIn: aPart.
	split key = 0 ifTrue: [ ^ '' ].
	^ (aPart copyFrom: split key + split value to: aPart size) trimBoth
]

{ #category : 'as yet unclassified' }
MailItem >> bodyText [

	^ [ self message bodyTextFormatted asString ]
		  on: Error
		  do: [ :e |
				  [ self message bodyText ]
					  on: Error
					  do: [ :e2 | self rawSource ifNil: [ '' ] ] ]
]

{ #category : 'as yet unclassified' }
MailItem >> boundaryOf: aContentType [

	| idx rest |
	idx := aContentType asLowercase indexOfSubCollection: 'boundary='.
	idx = 0 ifTrue: [ ^ nil ].
	rest := (aContentType copyFrom: idx + 9 to: aContentType size) trimBoth.
	(rest beginsWith: '"') ifTrue: [
			rest := rest allButFirst.
			^ rest copyFrom: 1 to: ((rest indexOf: $") - 1 max: 0) ].
	^ (rest substrings: '; ') ifEmpty: [ nil ] ifNotEmpty: [ :s | s first ]
]

{ #category : 'as yet unclassified' }
MailItem >> collectInlineImagesFrom: aRaw boundary: aBoundary into: map [

	(aBoundary isNil or: [ aBoundary isEmpty ]) ifTrue: [ ^ self ].
	(self splitString: aRaw on: '--' , aBoundary) do: [ :segment |
			| headers ct |
			headers := self headersOf: segment.
			ct := (self headerValueIn: headers named: 'content-type') asLowercase.
			(ct includesSubstring: 'multipart') ifTrue: [
				self collectInlineImagesFrom: (self bodyOf: segment) boundary: (self boundaryOf: ct) into: map ].
			(ct beginsWith: 'image/') ifTrue: [
					| cid |
					cid := self stripAngleBrackets: (self headerValueIn: headers named: 'content-id').
					cid notEmpty ifTrue: [
							| form |
							form := self
								        imageFormFrom: (self bodyOf: segment)
								        transferEncoding: (self headerValueIn: headers named: 'content-transfer-encoding').
							form ifNotNil: [ map at: cid put: form ] ] ] ]
]

{ #category : 'as yet unclassified' }
MailItem >> contentTypeString [

	^ [ self message body contentType asLowercase ]
		  on: Error
		  do: [ :e | 'text/plain' ]
]

{ #category : 'as yet unclassified' }
MailItem >> date [

	^ date ifNil: [
			  date := [ self message date ]
				          on: Error
				          do: [ :e | nil ] ]
]

{ #category : 'as yet unclassified' }
MailItem >> date: aDate [

	date := aDate
]

{ #category : 'as yet unclassified' }
MailItem >> decode: aString transferEncoding: te [

	| conv transferred |
	conv := (te isNil or: [ te trimBoth isEmpty ])
		        ifTrue: [ nil ]
		        ifFalse: [ MimeConverter forEncoding: te asLowercase trimBoth ].
	transferred := conv isNil
		               ifTrue: [ aString ]
		               ifFalse: [
				               [ conv mimeDecode: aString readStream as: String ]
					               on: Error
					               do: [ :e | aString ] ].
	^ [ transferred asByteArray utf8Decoded ]
		  on: Error
		  do: [ :e | transferred ]
]

{ #category : 'as yet unclassified' }
MailItem >> decodeBytes: aByteArray charset: aCharset [

	| cs |
	cs := (aCharset ifNil: [ '' ]) asLowercase.
	(cs includesSubstring: 'utf-8') | (cs includesSubstring: 'utf8') ifTrue: [
			^ [ aByteArray utf8Decoded ]
				  on: Error
				  do: [ :e | aByteArray asString ] ].
	^ aByteArray asString
]

{ #category : 'as yet unclassified' }
MailItem >> decodeEncodedWordCharset: charset encoding: enc text: text [

	| bytes |
	bytes := enc asUppercase = 'B'
		         ifTrue: [
				         [ text base64Decoded ]
					         on: Error
					         do: [ :e | text asByteArray ] ]
		         ifFalse: [ self decodeQText: text ].
	^ self decodeBytes: bytes charset: charset
]

{ #category : 'as yet unclassified' }
MailItem >> decodeHeader: s [

	| out i n start lastWasEncoded |
	(s isNil or: [ (s includesSubstring: '=?') not ]) ifTrue: [ ^ s ].
	out := String new writeStream.
	i := 1.
	n := s size.
	lastWasEncoded := false.
	[ i <= n ] whileTrue: [
			start := s indexOfSubCollection: '=?' startingAt: i.
			start = 0 ifTrue: [
					out nextPutAll: (s copyFrom: i to: n).
					^ out contents ].
			self
				decodeWordIn: s
				from: start
				ifWord: [ :decoded :endIndex |
						| between |
						between := s copyFrom: i to: start - 1.
						(lastWasEncoded and: [ between trimBoth isEmpty ]) ifFalse: [ out nextPutAll: between ].
						out nextPutAll: decoded.
						i := endIndex.
						lastWasEncoded := true ]
				ifNotWord: [
						out nextPutAll: (s copyFrom: i to: start + 1).
						i := start + 2.
						lastWasEncoded := false ] ].
	^ out contents
]

{ #category : 'as yet unclassified' }
MailItem >> decodeQText: text [

	| out i |
	out := WriteStream on: (ByteArray new: text size).
	i := 1.
	[ i <= text size ] whileTrue: [
			| c |
			c := text at: i.
			c = $_
				ifTrue: [
						out nextPut: 32.
						i := i + 1 ]
				ifFalse: [
						(c = $= and: [ i + 2 <= text size ])
							ifTrue: [
									out nextPut: ([ Integer readFrom: (text copyFrom: i + 1 to: i + 2) readStream base: 16 ]
											 on: Error
											 do: [ :e | 63 ]).
									i := i + 3 ]
							ifFalse: [
									out nextPut: (c asInteger min: 255).
									i := i + 1 ] ] ].
	^ out contents
]

{ #category : 'as yet unclassified' }
MailItem >> decodeWordIn: s from: start ifWord: wordBlock ifNotWord: notBlock [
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
	^ wordBlock value: (self decodeEncodedWordCharset: charset encoding: enc text: text) value: close + 2
]

{ #category : 'as yet unclassified' }
MailItem >> decodedBodyOf: aMessage [

	| te content |
	te := [ (aMessage fieldNamed: 'content-transfer-encoding' ifAbsent: [ nil ]) ifNotNil: [ :f | f mainValue ] ]
		      on: Error
		      do: [ :e | nil ].
	content := [ aMessage body content ]
		           on: Error
		           do: [ :e | '' ].
	^ self decode: content transferEncoding: te
]

{ #category : 'as yet unclassified' }
MailItem >> displayBodyHtml [
	"Answer HTML suitable for the web renderer: the message's HTML if any,
	otherwise its plain text escaped into a simple HTML paragraph."

	^ self htmlBody ifNil: [ self plainTextAsHtml ]
]

{ #category : 'as yet unclassified' }
MailItem >> displayFrom [

	| f |
	f := self fromField.
	^ (f isNil or: [ f isEmpty ])
		  ifTrue: [ '(unknown)' ]
		  ifFalse: [ f ]
]

{ #category : 'as yet unclassified' }
MailItem >> displaySubject [

	| s |
	s := self subject.
	^ (s isNil or: [ s isEmpty ])
		  ifTrue: [ '(no subject)' ]
		  ifFalse: [ s ]
]

{ #category : 'as yet unclassified' }
MailItem >> extractInlineImages [

	| map |
	map := Dictionary new.
	(self contentTypeString includesSubstring: 'multipart') ifTrue: [
			self
				collectInlineImagesFrom: (self rawSource ifNil: [ '' ])
				boundary: ([ self message attachmentSeparator ]
						 on: Error
						 do: [ :e | nil ])
				into: map ].
	^ map
]

{ #category : 'as yet unclassified' }
MailItem >> flagged [

	^ flagged ifNil: [ false ]
]

{ #category : 'as yet unclassified' }
MailItem >> flagged: aBoolean [

	flagged := aBoolean
]

{ #category : 'as yet unclassified' }
MailItem >> folder [

	^ folder
]

{ #category : 'as yet unclassified' }
MailItem >> folder: aFolder [

	folder := aFolder
]

{ #category : 'as yet unclassified' }
MailItem >> fromField [

	^ fromField ifNil: [ fromField := self decodeHeader: (self headerValue: 'from') ]
]

{ #category : 'as yet unclassified' }
MailItem >> headerValue: aName [

	^ [ (self message fieldNamed: aName ifAbsent: [ nil ]) ifNil: [ '' ] ifNotNil: [ :f | f mainValue ] ]
		  on: Error
		  do: [ :e | '' ]
]

{ #category : 'as yet unclassified' }
MailItem >> headerValueIn: aHeaderBlock named: aName [

	| lower |
	lower := aName asLowercase.
	aHeaderBlock lines do: [ :line |
		(line asLowercase beginsWith: lower , ':') ifTrue: [ ^ (line copyFrom: (line indexOf: $:) + 1 to: line size) trimBoth ] ].
	^ ''
]

{ #category : 'as yet unclassified' }
MailItem >> headersOf: aPart [

	| split |
	split := self blankLineIndexIn: aPart.
	split key = 0 ifTrue: [ ^ aPart ].
	^ aPart copyFrom: 1 to: split key - 1
]

{ #category : 'as yet unclassified' }
MailItem >> htmlBody [

	| msg ct |
	msg := self message.
	ct := self contentTypeString.
	(ct includesSubstring: 'html') ifTrue: [ ^ self decodedBodyOf: msg ].
	(ct includesSubstring: 'multipart') ifTrue: [
			^ self htmlFrom: (self rawSource ifNil: [ '' ]) boundary: ([ msg attachmentSeparator ]
					   on: Error
					   do: [ :e | nil ]) ].
	^ nil
]

{ #category : 'as yet unclassified' }
MailItem >> htmlFrom: aRaw boundary: aBoundary [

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
	^ nil
]

{ #category : 'as yet unclassified' }
MailItem >> imageFormFrom: body transferEncoding: te [

	| bytes |
	bytes := (te notNil and: [ te asLowercase trimBoth = 'base64' ])
		         ifTrue: [
				         [ body base64Decoded ]
					         on: Error
					         do: [ :e | nil ] ]
		         ifFalse: [ body asByteArray ].
	bytes ifNil: [ ^ nil ].
	^ [ ImageReadWriter formFromStream: bytes readStream ]
		  on: Error , UnrecognizedImageFormatError
		  do: [ :e | nil ]
]

{ #category : 'as yet unclassified' }
MailItem >> inlineImageForms [
	"Answer a Dictionary of content-id -> Form for the email's inline images."

	^ inlineImages ifNil: [ inlineImages := self extractInlineImages ]
]

{ #category : 'as yet unclassified' }
MailItem >> isHtml [

	^ self htmlBody notNil
]

{ #category : 'as yet unclassified' }
MailItem >> message [

	^ message ifNil: [
			  message := rawSource ifNil: [ MailMessage empty ] ifNotNil: [
					             [ MailMessage fromRfc822: rawSource ]
						             on: Error
						             do: [ :e | MailMessage empty ] ] ]
]

{ #category : 'as yet unclassified' }
MailItem >> plainTextAsHtml [

	| esc |
	esc := (self bodyText ifNil: [ '' ]) asString.
	esc := esc copyReplaceAll: '&' with: '&amp;'.
	esc := esc copyReplaceAll: '<' with: '&lt;'.
	esc := esc copyReplaceAll: (String with: Character lf) with: '<br>'.
	^ '<div>' , esc , '</div>'
]

{ #category : 'as yet unclassified' }
MailItem >> rawSource [

	^ rawSource
]

{ #category : 'as yet unclassified' }
MailItem >> rawSource: aString [

	rawSource := aString.
	message := nil
]

{ #category : 'as yet unclassified' }
MailItem >> seen [

	^ seen ifNil: [ false ]
]

{ #category : 'as yet unclassified' }
MailItem >> seen: aBoolean [

	seen := aBoolean
]

{ #category : 'as yet unclassified' }
MailItem >> size [

	^ size ifNil: [ rawSource ifNil: [ 0 ] ifNotNil: [ rawSource size ] ]
]

{ #category : 'as yet unclassified' }
MailItem >> size: anInteger [

	size := anInteger
]

{ #category : 'as yet unclassified' }
MailItem >> splitString: aString on: aDelimiter [

	| segments start idx |
	segments := OrderedCollection new.
	start := 1.
	[
		idx := aString indexOfSubCollection: aDelimiter startingAt: start.
		idx > 0 ] whileTrue: [
			segments add: (aString copyFrom: start to: idx - 1).
			start := idx + aDelimiter size ].
	segments add: (aString copyFrom: start to: aString size).
	^ segments
]

{ #category : 'as yet unclassified' }
MailItem >> stripAngleBrackets: aString [

	| t |
	t := aString trimBoth.
	(t beginsWith: '<') ifTrue: [ t := t allButFirst ].
	(t endsWith: '>') ifTrue: [ t := t allButLast ].
	^ t trimBoth
]

{ #category : 'as yet unclassified' }
MailItem >> subject [

	^ subject ifNil: [ subject := self decodeHeader: (self headerValue: 'subject') ]
]

{ #category : 'as yet unclassified' }
MailItem >> toField [

	^ toField ifNil: [ toField := self decodeHeader: (self headerValue: 'to') ]
]

{ #category : 'as yet unclassified' }
MailItem >> uid [

	^ uid
]

{ #category : 'as yet unclassified' }
MailItem >> uid: anObject [

	uid := anObject
]
