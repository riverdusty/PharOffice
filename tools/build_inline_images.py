#!/usr/bin/env python3
"""Unified renderer: one selectable Text document with inline images (TextAnchor)
+ clickable links, shown in a read-only SpTextPresenter. Images embed inline."""
from genie import G

g = G()
PKG = "PharOffice-Web"

# add a loadImages flag to the text renderer
g.klass("PharoHtmlTextRenderer", "Object", PKG,
        ["stream", "linkHandler", "orderedCounters", "loadImages"])
g.method("PharoHtmlTextRenderer", "loadImages: aBoolean\n\tloadImages := aBoolean")
g.method("PharoHtmlTextRenderer", "maxImageWidth\n\t^ 680")

g.method("PharoHtmlTextRenderer class", """render: aHtmlString onLink: aBlock loadImages: aFlag
	^ self new linkHandler: aBlock; loadImages: aFlag; render: aHtmlString""")

# image element: inline anchored Form when loading, else a text placeholder
g.method("PharoHtmlTextRenderer", """visitImage: el attributes: attrs
	| src alt |
	src := (el attributeAt: 'src' ifAbsent: [ '' ]) trimBoth.
	alt := (el attributeAt: 'alt' ifAbsent: [ '' ]) trimBoth.
	(loadImages == true and: [ src notEmpty ]) ifTrue: [
		| form |
		form := self fetchImageForm: src.
		form ifNotNil: [ ^ self emitInlineForm: (self scaleForm: form toWidth: self maxImageWidth) ] ].
	self emit: '[Image: ' , (alt notEmpty ifTrue: [ alt ] ifFalse: [ src notEmpty ifTrue: [ src copyFrom: 1 to: (src size min: 60) ] ifFalse: [ 'image' ] ]) , ']'
		attributes: (attrs copyWith: (TextColor color: Color gray))""")

g.method("PharoHtmlTextRenderer", """emitInlineForm: aForm
	| anchored |
	anchored := (String with: (Character value: 1)) asText.
	anchored addAttribute: (TextAnchor new anchoredMorph: aForm).
	stream nextPutAll: anchored""")

# --- image fetching (shared with the morph renderer's approach) -------------
g.method("PharoHtmlTextRenderer", """fetchImageForm: src
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [
		^ [ ImageReadWriter formFromStream:
			(ZnClient new beOneShot; url: src; get) readStream ]
		on: Error do: [ :e | nil ] ].
	^ nil""")
g.method("PharoHtmlTextRenderer", """decodeDataUri: src
	| comma |
	comma := src indexOf: $,.
	comma = 0 ifTrue: [ ^ nil ].
	^ [ ImageReadWriter formFromStream: (src copyFrom: comma + 1 to: src size) base64Decoded readStream ]
		on: Error do: [ :e | nil ]""")
g.method("PharoHtmlTextRenderer", """scaleForm: aForm toWidth: w
	aForm width <= w ifTrue: [ ^ aForm ].
	^ aForm scaledToSize: (w @ (aForm height * w // aForm width))""")

# route the img element through visitImage: (was inline placeholder before)
g.method("PharoHtmlTextRenderer", """visitElement: el attributes: attrs
	| name |
	name := el name asLowercase.
	(#( head style script title meta link base ) includes: name) ifTrue: [ ^ self ].
	name = 'br' ifTrue: [ ^ self newline ].
	name = 'hr' ifTrue: [ ^ self blankLine ; emit: (String new: 40 withAll: $-) attributes: (attrs copyWith: (TextColor color: Color gray)); blankLine ].
	name = 'img' ifTrue: [ ^ self visitImage: el attributes: attrs ].
	(#( b strong ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) ].
	(#( i em ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis italic) ].
	name = 'u' ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis underlined) ].
	(#( code tt kbd samp ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: self monospaceAttribute) ].
	name = 'a' ifTrue: [ ^ self visitLink: el attributes: attrs ].
	(#( h1 h2 h3 h4 ) includes: name) ifTrue: [
		self blankLine.
		self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) , { self headingFontFor: name }.
		^ self blankLine ].
	(#( h5 h6 ) includes: name) ifTrue: [
		self blankLine.
		self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold).
		^ self blankLine ].
	(#( p div section article header footer ) includes: name) ifTrue: [
		self blankLine. self visitChildrenOf: el attributes: attrs. ^ self blankLine ].
	name = 'blockquote' ifTrue: [
		self blankLine.
		self visitChildrenOf: el attributes: (attrs copyWith: (TextColor color: Color gray darker)).
		^ self blankLine ].
	name = 'pre' ifTrue: [
		self blankLine.
		self emit: el contentString attributes: (attrs copyWith: self monospaceAttribute).
		^ self blankLine ].
	name = 'ul' ifTrue: [ ^ self visitList: el ordered: false attributes: attrs ].
	name = 'ol' ifTrue: [ ^ self visitList: el ordered: true attributes: attrs ].
	name = 'li' ifTrue: [ ^ self visitChildrenOf: el attributes: attrs ].
	self visitChildrenOf: el attributes: attrs""")

# ================================================ PharoWebPresenter (Text, 2-phase)
g.klass("PharoWebPresenter", "SpPresenter", PKG, ["textPresenter", "linkHandler", "currentHtml"])
g.method("PharoWebPresenter", "linkHandler: aBlock\n\tlinkHandler := aBlock")
g.method("PharoWebPresenter", """initializePresenters
	textPresenter := self newText.
	textPresenter beNotEditable""")
g.method("PharoWebPresenter", """defaultLayout
	^ SpBoxLayout newTopToBottom add: textPresenter; yourself""")
g.method("PharoWebPresenter", """renderHtml: aHtmlString
	currentHtml := aHtmlString.
	"phase 1: instant, selectable text + links, image placeholders"
	textPresenter text: (PharoHtmlTextRenderer render: aHtmlString onLink: [ :u | self openLink: u ] loadImages: false).
	"phase 2: fetch images in the background, then swap in the version with inline images"
	self loadImagesFor: aHtmlString""")
g.method("PharoWebPresenter", """loadImagesFor: aHtmlString
	(aHtmlString isNil or: [ (aHtmlString includesSubstring: '<img') not ]) ifTrue: [ ^ self ].
	[ | full |
	  full := PharoHtmlTextRenderer render: aHtmlString onLink: [ :u | self openLink: u ] loadImages: true.
	  UIManager default defer: [
		currentHtml == aHtmlString ifTrue: [ textPresenter text: full ] ] ]
		forkAt: Processor userBackgroundPriority named: 'html images'""")
g.method("PharoWebPresenter", """openLink: aUrl
	linkHandler ifNotNil: [ :h | ^ h value: aUrl ].
	PharoHtmlTextRenderer openExternally: aUrl""")
g.method("PharoWebPresenter", """initializeWindow: aWindow
	aWindow title: 'PharOffice Web'; initialExtent: 800 @ 600""")
g.method("PharoWebPresenter class", """openOn: aHtmlString
	| p |
	p := self new.
	p open.
	p renderHtml: aHtmlString.
	^ p""")

g.report()
