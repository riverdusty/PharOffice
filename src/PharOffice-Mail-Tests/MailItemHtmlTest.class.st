Class {
	#name : 'MailItemHtmlTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> crlf [

	^ String crlf
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> multipartRelatedWithCidImage [

	| pngB64 |
	pngB64 := (ByteArray streamContents: [ :s | PNGReadWriter putForm: (Form extent: 4 @ 4 depth: 32) onStream: s ]) base64Encoded.
	^ String crlf join: {
			  'Content-Type: multipart/related; boundary="R"'.
			  ''.
			  '--R'.
			  'Content-Type: text/html; charset=utf-8'.
			  ''.
			  '<p>see <img src="cid:pic1"></p>'.
			  ''.
			  '--R'.
			  'Content-Type: image/png; name=x.png'.
			  'Content-Transfer-Encoding: base64'.
			  'Content-ID: <pic1>'.
			  ''.
			  pngB64.
			  '--R--' }
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> multipartWithQpHtml [

	^ String crlf join:
		  { 'Content-Type: multipart/alternative; boundary="BND"'. ''. '--BND'. 'Content-Type: text/plain'. ''. 'plain fallback'.
		  ''. '--BND'. 'Content-Type: text/html; charset=utf-8'. 'Content-Transfer-Encoding: quoted-printable'.
		  ''. '<p>Caf=C3=A9 =3D <b>x</b></p>'. '--BND--' }
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testDecodeAdjacentEncodedWordsDropWhitespace [

	self assert: (MailItem new decodeHeader: '=?utf-8?B?QUJD?= =?utf-8?B?REVG?=') equals: 'ABCDEF'
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testDecodeBase64Subject [

	self
		assert: (MailItem new decodeHeader: '=?UTF-8?B?V2hhdCBpZiBDcmVhdG9ycyBEcm92ZSA4MCUgb2YgWW91ciBTYWxlcz8=?=')
		equals: 'What if Creators Drove 80% of Your Sales?'
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testDecodeQEncodedSubject [

	self assert: (MailItem new decodeHeader: '=?utf-8?Q?Hello=20World?=') equals: 'Hello World'
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testInlineImagesEmptyWhenNone [

	| item |
	item := MailItem fromRawSource: (String crlf join: { 'Content-Type: text/plain'. ''. 'hi' }).
	self assert: item inlineImageForms isEmpty
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testInlineImagesExtracted [

	| item forms |
	item := MailItem fromRawSource: self multipartRelatedWithCidImage.
	forms := item inlineImageForms.
	self assert: (forms includesKey: 'pic1').
	self assert: ((forms at: 'pic1') isKindOf: Form)
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testMultipartHtmlExtracted [

	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	self assert: item isHtml.
	self assert: (item htmlBody includesSubstring: '<b>x</b>')
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testPlainNotHtml [

	| item |
	item := MailItem fromRawSource: (self crlf join: { 'Subject: S'. ''. 'just text' }).
	self deny: item isHtml.
	self assert: item htmlBody isNil
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testPlainSubjectUnchanged [

	self assert: (MailItem new decodeHeader: 'Just a plain subject') equals: 'Just a plain subject'
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testPlainTextAsHtmlEscapes [

	| item html |
	item := MailItem fromRawSource: (self crlf join: { 'Subject: S'. ''. 'a <tag> & more' }).
	html := item displayBodyHtml.
	self assert: (html includesSubstring: '&lt;tag>').
	self assert: (html includesSubstring: '&amp;')
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testQuotedPrintableDecoded [

	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	"=3D decodes to = and is present in the html"
	self assert: (item htmlBody includesSubstring: '= <b>x</b>')
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testSimpleHtmlDetected [

	| item |
	item := MailItem fromRawSource: (self crlf join: { 'Content-Type: text/html'. 'Subject: S'. ''. '<p>hi</p>' }).
	self assert: item isHtml.
	self assert: (item htmlBody includesSubstring: '<p>hi</p>')
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testSubjectFieldDecoded [

	| item |
	item := MailItem fromRawSource: (String crlf join: { 'Subject: =?UTF-8?B?Q2Fmw6k=?='. ''. 'body' }).
	self assert: (item subject includesSubstring: (String with: (Character value: 233)))
]

{ #category : 'as yet unclassified' }
MailItemHtmlTest >> testUtf8Decoded [

	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	self assert: (item htmlBody includesSubstring: (String with: (Character value: 233)))
]
