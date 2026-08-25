#!/usr/bin/env python3
"""Tests for cid inline images + zero-width char stripping."""
from genie import G

g = G()

# --- renderer: zero-width stripping -----------------------------------------
g.method("PharoHtmlTextRendererTest", """testStripsZeroWidthChars
	| s |
	s := (PharoHtmlTextRenderer render: (String withAll: { $a. (Character value: 8203). (Character value: 8204). $b })) asString.
	self assert: s equals: 'ab'""")
g.method("PharoHtmlTextRendererTest", """testCidImageResolvedFromMap
	| form cids t |
	form := Form extent: 5 @ 5 depth: 32.
	cids := Dictionary new at: 'abc123' put: form; yourself.
	t := PharoHtmlTextRenderer render: '<img src="cid:abc123">' onLink: [ :u | ] loadImages: true cids: cids.
	self assert: (self hasAnchor: t)""")
g.method("PharoHtmlTextRendererTest", """testUnknownCidIsPlaceholder
	| t |
	t := PharoHtmlTextRenderer render: '<img src="cid:missing" alt="Pic">' onLink: [ :u | ] loadImages: true cids: Dictionary new.
	self assert: (t asString includesSubstring: '[Image:').
	self deny: (self hasAnchor: t)""")

# --- MailItem: extract cid image parts --------------------------------------
TP = "PharOffice-Mail-Tests"
g.method("MailItemHtmlTest", """multipartRelatedWithCidImage
	| pngB64 |
	pngB64 := (ByteArray streamContents: [ :s | PNGReadWriter putForm: (Form extent: 4 @ 4 depth: 32) onStream: s ]) base64Encoded.
	^ String crlf join: {
		'Content-Type: multipart/related; boundary="R"'. ''.
		'--R'. 'Content-Type: text/html; charset=utf-8'. ''. '<p>see <img src="cid:pic1"></p>'. ''.
		'--R'. 'Content-Type: image/png; name=x.png'. 'Content-Transfer-Encoding: base64'. 'Content-ID: <pic1>'. ''.
		pngB64. '--R--' }""")
g.method("MailItemHtmlTest", """testInlineImagesExtracted
	| item forms |
	item := MailItem fromRawSource: self multipartRelatedWithCidImage.
	forms := item inlineImageForms.
	self assert: (forms includesKey: 'pic1').
	self assert: ((forms at: 'pic1') isKindOf: Form)""")
g.method("MailItemHtmlTest", """testInlineImagesEmptyWhenNone
	| item |
	item := MailItem fromRawSource: (String crlf join: { 'Content-Type: text/plain'. ''. 'hi' }).
	self assert: item inlineImageForms isEmpty""")

g.report()
