#!/usr/bin/env python3
"""PharOffice-Web: a basic HTML renderer.

DOM comes from XMLHTMLParser (lenient HTML->DOM, the reusable browser base).
PharoHtmlTextRenderer walks the DOM into a styled Pharo Text; PharoWebPresenter
shows it in a scrollable read-only text pane with clickable links."""
from genie import G

g = G()
PKG = "PharOffice-Web"

# =========================================================== PharoHtmlTextRenderer
g.klass("PharoHtmlTextRenderer", "Object", PKG,
        ["stream", "linkHandler", "orderedCounters"])
g.method("PharoHtmlTextRenderer class", """render: aHtmlString
	^ self new render: aHtmlString""")
g.method("PharoHtmlTextRenderer class", """render: aHtmlString onLink: aBlock
	^ self new linkHandler: aBlock; render: aHtmlString""")
g.method("PharoHtmlTextRenderer", "linkHandler: aBlock\n\tlinkHandler := aBlock")
g.method("PharoHtmlTextRenderer", """onLink: aUrl
	linkHandler ifNotNil: [ :h | ^ h value: aUrl ].
	self class openExternally: aUrl""")
g.method("PharoHtmlTextRenderer class", """openExternally: aUrl
	"Best-effort: open the URL in the system browser; never fail the render."
	[ (Smalltalk globals at: #WebBrowser ifAbsent: [ nil ])
		ifNotNil: [ :wb | wb openOn: aUrl ]
		ifNil: [ Clipboard clipboardText: aUrl ] ]
	on: Error do: [ :e | ]""")

g.method("PharoHtmlTextRenderer", """render: aHtmlString
	| doc |
	orderedCounters := OrderedCollection new.
	stream := Text new writeStream.
	doc := [ XMLHTMLParser parse: (aHtmlString ifNil: [ '' ]) ]
		on: Error do: [ :e | nil ].
	doc ifNil: [ ^ (aHtmlString ifNil: [ '' ]) asText ].
	self visit: doc root attributes: OrderedCollection new.
	^ self cleaned""")

# collapse 3+ newlines to 2, trim ends
g.method("PharoHtmlTextRenderer", """cleaned
	| t |
	t := stream contents.
	[ t asString includesSubstring: (String with: Character lf with: Character lf with: Character lf) ]
		whileTrue: [ t := t copyReplaceAll: (String with: Character lf with: Character lf with: Character lf)
			with: (String with: Character lf with: Character lf) ].
	^ t trimBoth""")

# --- emit helpers -----------------------------------------------------------
g.method("PharoHtmlTextRenderer", """emit: aString attributes: attrs
	| t |
	(aString isNil or: [ aString isEmpty ]) ifTrue: [ ^ self ].
	t := aString asText.
	attrs do: [ :a | t addAttribute: a ].
	stream nextPutAll: t""")
g.method("PharoHtmlTextRenderer", """newline
	stream nextPut: Character lf""")
g.method("PharoHtmlTextRenderer", """blankLine
	"ensure a paragraph break, without piling up newlines"
	| s |
	s := stream contents asString.
	(s isEmpty or: [ s last = Character lf ])
		ifFalse: [ stream nextPut: Character lf ].
	stream nextPut: Character lf""")

# collapse runs of HTML whitespace to single spaces
g.method("PharoHtmlTextRenderer", """collapse: aString
	| out lastWasSpace |
	out := String new writeStream.
	lastWasSpace := false.
	aString do: [ :c |
		c isSeparator
			ifTrue: [ lastWasSpace ifFalse: [ out nextPut: Character space. lastWasSpace := true ] ]
			ifFalse: [ out nextPut: c. lastWasSpace := false ] ].
	^ out contents""")

# --- the visitor ------------------------------------------------------------
g.method("PharoHtmlTextRenderer", """visitChildrenOf: aNode attributes: attrs
	aNode nodes do: [ :child | self visit: child attributes: attrs ]""")

g.method("PharoHtmlTextRenderer", """visit: aNode attributes: attrs
	(aNode isKindOf: XMLString) ifTrue: [ ^ self emit: (self collapse: aNode string) attributes: attrs ].
	(aNode isKindOf: XMLElement) ifFalse: [ ^ self ].
	self visitElement: aNode attributes: attrs""")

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
	"default: transparent wrapper (span, font, table cells, etc.)"
	self visitChildrenOf: el attributes: attrs""")

g.method("PharoHtmlTextRenderer", """visitImage: el attributes: attrs
	| alt src label |
	alt := (el attributeAt: 'alt' ifAbsent: [ '' ]) trimBoth.
	src := (el attributeAt: 'src' ifAbsent: [ '' ]) trimBoth.
	label := alt notEmpty
		ifTrue: [ alt ]
		ifFalse: [ src notEmpty ifTrue: [ src copyFrom: 1 to: (src size min: 60) ] ifFalse: [ 'image' ] ].
	self emit: '[Image: ' , label , ']' attributes: (attrs copyWith: (TextColor color: Color gray))""")

g.method("PharoHtmlTextRenderer", """visitLink: el attributes: attrs
	| href linkAttrs |
	href := el attributeAt: 'href' ifAbsent: [ nil ].
	linkAttrs := attrs copyWith: (TextColor color: Color blue).
	linkAttrs := linkAttrs copyWith: TextEmphasis underlined.
	href ifNotNil: [
		linkAttrs := linkAttrs copyWith: (TextAction new actOnClickBlock: [ self onLink: href ]) ].
	self visitChildrenOf: el attributes: linkAttrs""")

g.method("PharoHtmlTextRenderer", """visitList: el ordered: isOrdered attributes: attrs
	| index bullet |
	self blankLine.
	bullet := String with: (Character value: 8226) with: Character space.
	index := 0.
	el nodes do: [ :child |
		(child isElement and: [ child name asLowercase = 'li' ]) ifTrue: [
			index := index + 1.
			self emit: (isOrdered ifTrue: [ index printString , '. ' ] ifFalse: [ bullet ]) attributes: attrs.
			self visitChildrenOf: child attributes: attrs.
			self newline ] ].
	self blankLine""")

g.method("PharoHtmlTextRenderer", """monospaceAttribute
	^ [ TextFontReference toFont: (LogicalFont familyName: 'Source Code Pro' pointSize: TextStyle defaultFont pointSize) ]
		on: Error do: [ :e | TextEmphasis normal ]""")
g.method("PharoHtmlTextRenderer", """headingFontFor: aName
	| bump |
	bump := aName = 'h1' ifTrue: [ 8 ] ifFalse: [ aName = 'h2' ifTrue: [ 5 ] ifFalse: [ aName = 'h3' ifTrue: [ 3 ] ifFalse: [ 1 ] ] ].
	^ [ TextFontReference toFont: (LogicalFont familyName: TextStyle defaultFont familyName pointSize: TextStyle defaultFont pointSize + bump) ]
		on: Error do: [ :e | TextEmphasis bold ]""")

g.report()
