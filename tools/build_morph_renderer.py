#!/usr/bin/env python3
"""PharoHtmlMorphRenderer: DOM -> a column Morph of read-only rich-text blocks
and real images (fetched in the background). The browser-grade renderer."""
from genie import G

g = G()
PKG = "PharOffice-Web"

g.klass("PharoHtmlMorphRenderer", "Object", PKG,
        ["root", "paragraph", "linkHandler", "targetWidth"])

g.method("PharoHtmlMorphRenderer class", """render: aHtmlString width: aWidth onLink: aBlock
	^ self new targetWidth: aWidth; linkHandler: aBlock; render: aHtmlString""")
g.method("PharoHtmlMorphRenderer", "linkHandler: aBlock\n\tlinkHandler := aBlock")
g.method("PharoHtmlMorphRenderer", "targetWidth: anInteger\n\ttargetWidth := anInteger")
g.method("PharoHtmlMorphRenderer", "targetWidth\n\t^ targetWidth ifNil: [ 720 ]")
g.method("PharoHtmlMorphRenderer", """onLink: aUrl
	linkHandler ifNotNil: [ :h | ^ h value: aUrl ].
	PharoHtmlTextRenderer openExternally: aUrl""")

# --- top level --------------------------------------------------------------
g.method("PharoHtmlMorphRenderer", """render: aHtmlString
	| doc |
	root := Morph new
		changeTableLayout;
		listDirection: #topToBottom;
		hResizing: #spaceFill; vResizing: #shrinkWrap;
		color: Color white; layoutInset: 10; cellInset: 4;
		yourself.
	paragraph := Text new writeStream.
	doc := [ XMLHTMLParser parse: (aHtmlString ifNil: [ '' ]) ] on: Error do: [ :e | nil ].
	doc ifNotNil: [ self visit: doc root attributes: OrderedCollection new ].
	self flushParagraph.
	root submorphs isEmpty ifTrue: [ root addMorphBack: (self textMorphFor: '' asText) ].
	^ root""")

# --- paragraph accumulation + flushing --------------------------------------
g.method("PharoHtmlMorphRenderer", """emit: aString attributes: attrs
	| t |
	(aString isNil or: [ aString isEmpty ]) ifTrue: [ ^ self ].
	t := aString asText.
	attrs do: [ :a | t addAttribute: a ].
	paragraph nextPutAll: t""")
g.method("PharoHtmlMorphRenderer", """newline
	paragraph nextPut: Character lf""")
g.method("PharoHtmlMorphRenderer", """flushParagraph
	| text |
	text := paragraph contents.
	text asString trimBoth isEmpty ifFalse: [
		root addMorphBack: (self textMorphFor: text) ].
	paragraph := Text new writeStream""")
g.method("PharoHtmlMorphRenderer", """textMorphFor: aText
	| tm |
	tm := TextMorph new.
	tm contentsWrapped: aText.
	tm color: Color black.
	tm hResizing: #spaceFill; vResizing: #shrinkWrap.
	tm setProperty: #wordWrap toValue: true.
	tm width: self targetWidth.
	^ tm lock; yourself""")

# --- whitespace collapse ----------------------------------------------------
g.method("PharoHtmlMorphRenderer", """collapse: aString
	| out lastWasSpace |
	out := String new writeStream.
	lastWasSpace := false.
	aString do: [ :c |
		c isSeparator
			ifTrue: [ lastWasSpace ifFalse: [ out nextPut: Character space. lastWasSpace := true ] ]
			ifFalse: [ out nextPut: c. lastWasSpace := false ] ].
	^ out contents""")

# --- the visitor (mirrors the text renderer, but flushes blocks to morphs) ---
g.method("PharoHtmlMorphRenderer", """visitChildrenOf: aNode attributes: attrs
	aNode nodes do: [ :child | self visit: child attributes: attrs ]""")
g.method("PharoHtmlMorphRenderer", """visit: aNode attributes: attrs
	(aNode isKindOf: XMLString) ifTrue: [ ^ self emit: (self collapse: aNode string) attributes: attrs ].
	(aNode isKindOf: XMLElement) ifFalse: [ ^ self ].
	self visitElement: aNode attributes: attrs""")
g.method("PharoHtmlMorphRenderer", """visitElement: el attributes: attrs
	| name |
	name := el name asLowercase.
	(#( head style script title meta link base ) includes: name) ifTrue: [ ^ self ].
	name = 'br' ifTrue: [ ^ self newline ].
	name = 'hr' ifTrue: [ ^ self flushParagraph ].
	name = 'img' ifTrue: [ ^ self visitImage: el ].
	(#( b strong ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) ].
	(#( i em ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis italic) ].
	name = 'u' ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis underlined) ].
	(#( code tt kbd samp pre ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: (TextColor color: Color gray darker)) ].
	name = 'a' ifTrue: [ ^ self visitLink: el attributes: attrs ].
	(#( h1 h2 h3 h4 h5 h6 ) includes: name) ifTrue: [
		self flushParagraph.
		self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) , { self headingFontFor: name }.
		^ self flushParagraph ].
	(#( p div section article header footer blockquote ul ol li table tr ) includes: name) ifTrue: [
		self flushParagraph.
		self visitChildrenOf: el attributes: attrs.
		^ self flushParagraph ].
	self visitChildrenOf: el attributes: attrs""")
g.method("PharoHtmlMorphRenderer", """visitLink: el attributes: attrs
	| href a |
	href := el attributeAt: 'href' ifAbsent: [ nil ].
	a := attrs copyWith: (TextColor color: Color blue).
	a := a copyWith: TextEmphasis underlined.
	href ifNotNil: [ a := a copyWith: (TextAction new actOnClickBlock: [ self onLink: href ]) ].
	self visitChildrenOf: el attributes: a""")
g.method("PharoHtmlMorphRenderer", """headingFontFor: aName
	| bump |
	bump := aName = 'h1' ifTrue: [ 8 ] ifFalse: [ aName = 'h2' ifTrue: [ 5 ] ifFalse: [ 2 ] ].
	^ [ TextFontReference toFont: (LogicalFont familyName: TextStyle defaultFont familyName pointSize: TextStyle defaultFont pointSize + bump) ]
		on: Error do: [ :e | TextEmphasis bold ]""")

# --- images: placeholder now, real form fetched in the background -----------
g.method("PharoHtmlMorphRenderer", """visitImage: el
	| src holder |
	self flushParagraph.
	src := (el attributeAt: 'src' ifAbsent: [ '' ]) trimBoth.
	src isEmpty ifTrue: [ ^ self ].
	holder := ImageMorph new.
	holder form: (self placeholderForm: (el attributeAt: 'alt' ifAbsent: [ '' ])).
	root addMorphBack: holder.
	self fetchImageFor: src into: holder""")
g.method("PharoHtmlMorphRenderer", """placeholderForm: altText
	| f |
	f := Form extent: 160 @ 24 depth: 32.
	f fillColor: (Color gray: 0.9).
	^ f""")
g.method("PharoHtmlMorphRenderer", """fetchImageFor: src into: holder
	| w |
	w := self targetWidth.
	[ | form |
	  form := self fetchImageForm: src.
	  form ifNotNil: [
		| scaled |
		scaled := self scaleForm: form toWidth: w.
		UIManager default defer: [ [ holder form: scaled ] on: Error do: [ :e | ] ] ] ]
		forkAt: Processor userBackgroundPriority named: 'html image'""")
g.method("PharoHtmlMorphRenderer", """fetchImageForm: src
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [
		^ [ ImageReadWriter formFromStream:
			(ZnClient new beOneShot; url: src; get) readStream ]
		on: Error do: [ :e | nil ] ].
	^ nil""")
g.method("PharoHtmlMorphRenderer", """decodeDataUri: src
	| comma |
	comma := src indexOf: $,.
	comma = 0 ifTrue: [ ^ nil ].
	^ [ ImageReadWriter formFromStream: (src copyFrom: comma + 1 to: src size) base64Decoded readStream ]
		on: Error do: [ :e | nil ]""")
g.method("PharoHtmlMorphRenderer", """scaleForm: aForm toWidth: w
	aForm width <= w ifTrue: [ ^ aForm ].
	^ aForm scaledToSize: (w @ (aForm height * w // aForm width))""")

g.report()
