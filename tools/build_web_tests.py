#!/usr/bin/env python3
"""Tests for the HTML renderer and mail HTML extraction."""
from genie import G

g = G()

# ==================================================== PharOffice-Web-Tests
WP = "PharOffice-Web-Tests"
g.klass("PharoHtmlTextRendererTest", "TestCase", WP)
g.method("PharoHtmlTextRendererTest", """renderString: aHtml
	^ (PharoHtmlTextRenderer render: aHtml) asString""")
g.method("PharoHtmlTextRendererTest", """render: aHtml
	^ PharoHtmlTextRenderer render: aHtml""")
g.method("PharoHtmlTextRendererTest", """text: aText hasAttributeOfClass: aClass
	1 to: aText size do: [ :i |
		((aText attributesAt: i) anySatisfy: [ :a | a isKindOf: aClass ])
			ifTrue: [ ^ true ] ].
	^ false""")

g.method("PharoHtmlTextRendererTest", """testHeadingAndParagraph
	| s |
	s := self renderString: '<h1>Title</h1><p>Body text</p>'.
	self assert: (s includesSubstring: 'Title').
	self assert: (s includesSubstring: 'Body text')""")
g.method("PharoHtmlTextRendererTest", """testEntitiesDecoded
	self assert: ((self renderString: '<p>a &amp; b &lt; c</p>') includesSubstring: 'a & b < c')""")
g.method("PharoHtmlTextRendererTest", """testUnorderedList
	| s |
	s := self renderString: '<ul><li>alpha</li><li>beta</li></ul>'.
	self assert: (s includesSubstring: 'alpha').
	self assert: (s includesSubstring: 'beta').
	self assert: (s includes: (Character value: 8226))""")
g.method("PharoHtmlTextRendererTest", """testOrderedList
	| s |
	s := self renderString: '<ol><li>one</li><li>two</li></ol>'.
	self assert: (s includesSubstring: '1. one').
	self assert: (s includesSubstring: '2. two')""")
g.method("PharoHtmlTextRendererTest", """testStripsScriptAndStyle
	| s |
	s := self renderString: '<p>visible</p><script>alert(1)</script><style>.x{}</style>'.
	self assert: (s includesSubstring: 'visible').
	self deny: (s includesSubstring: 'alert').
	self deny: (s includesSubstring: '.x{}')""")
g.method("PharoHtmlTextRendererTest", """testMalformedHtmlDoesNotError
	| s |
	s := self renderString: '<p>unclosed <b>bold <i>nested'.
	self assert: (s includesSubstring: 'unclosed').
	self assert: (s includesSubstring: 'bold').
	self assert: (s includesSubstring: 'nested')""")
g.method("PharoHtmlTextRendererTest", """testBoldProducesEmphasis
	self assert: (self text: (self render: '<b>strong</b>') hasAttributeOfClass: TextEmphasis)""")
g.method("PharoHtmlTextRendererTest", """testLinkProducesClickableAction
	| t |
	t := PharoHtmlTextRenderer render: '<a href="http://x.org">click</a>' onLink: [ :u | ].
	self assert: (t asString includesSubstring: 'click').
	self assert: (self text: t hasAttributeOfClass: TextAction)""")
g.method("PharoHtmlTextRendererTest", """testNilAndEmptyAreSafe
	self assert: (PharoHtmlTextRenderer render: nil) asString isEmpty.
	self assert: (PharoHtmlTextRenderer render: '') asString isEmpty""")

# ==================================================== mail HTML extraction
TP = "PharOffice-Mail-Tests"
g.klass("MailItemHtmlTest", "TestCase", TP)
g.method("MailItemHtmlTest", """crlf\n\t^ String crlf""")
g.method("MailItemHtmlTest", """multipartWithQpHtml
	^ String crlf join: {
		'Content-Type: multipart/alternative; boundary="BND"'. ''.
		'--BND'. 'Content-Type: text/plain'. ''. 'plain fallback'. ''.
		'--BND'. 'Content-Type: text/html; charset=utf-8'. 'Content-Transfer-Encoding: quoted-printable'. ''.
		'<p>Caf=C3=A9 =3D <b>x</b></p>'. '--BND--' }""")

g.method("MailItemHtmlTest", """testSimpleHtmlDetected
	| item |
	item := MailItem fromRawSource: (self crlf join: { 'Content-Type: text/html'. 'Subject: S'. ''. '<p>hi</p>' }).
	self assert: item isHtml.
	self assert: (item htmlBody includesSubstring: '<p>hi</p>')""")
g.method("MailItemHtmlTest", """testPlainNotHtml
	| item |
	item := MailItem fromRawSource: (self crlf join: { 'Subject: S'. ''. 'just text' }).
	self deny: item isHtml.
	self assert: item htmlBody isNil""")
g.method("MailItemHtmlTest", """testMultipartHtmlExtracted
	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	self assert: item isHtml.
	self assert: (item htmlBody includesSubstring: '<b>x</b>')""")
g.method("MailItemHtmlTest", """testQuotedPrintableDecoded
	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	"=3D decodes to = and is present in the html"
	self assert: (item htmlBody includesSubstring: '= <b>x</b>')""")
g.method("MailItemHtmlTest", """testUtf8Decoded
	| item |
	item := MailItem fromRawSource: self multipartWithQpHtml.
	self assert: (item htmlBody includesSubstring: (String with: (Character value: 233)))""")
g.method("MailItemHtmlTest", """testPlainTextAsHtmlEscapes
	| item html |
	item := MailItem fromRawSource: (self crlf join: { 'Subject: S'. ''. 'a <tag> & more' }).
	html := item displayBodyHtml.
	self assert: (html includesSubstring: '&lt;tag>').
	self assert: (html includesSubstring: '&amp;')""")

g.report()
