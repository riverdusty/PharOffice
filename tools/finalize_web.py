#!/usr/bin/env python3
"""Remove the unused Morph renderer; add inline-image tests; tidy demo state."""
from genie import G

g = G()

# remove the Morph renderer + its tests (superseded by the unified Text+anchor renderer)
for cls in ["PharoHtmlMorphRendererTest", "PharoHtmlMorphRenderer"]:
    g.evp("remove " + cls, "(Smalltalk includesKey: #%s) ifTrue: [ (Smalltalk at: #%s) removeFromSystem ]. true" % (cls, cls))

# --- inline-image tests (offline; generate a valid PNG data URI) -------------
WP = "PharOffice-Web-Tests"
g.method("PharoHtmlTextRendererTest", """pngDataUri
	| form |
	form := Form extent: 6 @ 6 depth: 32.
	^ 'data:image/png;base64,' ,
		(ByteArray streamContents: [ :s | PNGReadWriter putForm: form onStream: s ]) base64Encoded""")
g.method("PharoHtmlTextRendererTest", """hasAnchor: aText
	^ (1 to: aText size) anySatisfy: [ :i | (aText attributesAt: i) anySatisfy: [ :a | a isKindOf: TextAnchor ] ]""")
g.method("PharoHtmlTextRendererTest", """testImageWithoutLoadingIsPlaceholder
	| t |
	t := PharoHtmlTextRenderer render: '<img src="http://x/a.png" alt="Logo">' onLink: [ :u | ] loadImages: false.
	self assert: (t asString includesSubstring: '[Image: Logo]').
	self deny: (self hasAnchor: t)""")
g.method("PharoHtmlTextRendererTest", """testImageLoadedEmbedsInlineAnchor
	| t |
	t := PharoHtmlTextRenderer render: '<p>x <img src="' , self pngDataUri , '"></p>' onLink: [ :u | ] loadImages: true.
	self assert: (self hasAnchor: t)""")

g.report()
