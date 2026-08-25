from genie import G
g = G()
g.method("PharoHtmlTextRenderer", """visitElement: el attributes: attrs
	| name |
	name := el name asLowercase.
	(#( head style script title meta link base ) includes: name) ifTrue: [ ^ self ].
	name = 'br' ifTrue: [ ^ self newline ].
	name = 'hr' ifTrue: [ ^ self blankLine ; emit: (String new: 40 withAll: $-) attributes: (attrs copyWith: (TextColor color: Color gray)); blankLine ].
	name = 'img' ifTrue: [ ^ self emit: '[image: ' , (el attributeAt: 'alt' ifAbsent: [ el attributeAt: 'src' ifAbsent: [ 'image' ] ]) , ']' attributes: (attrs copyWith: (TextColor color: Color gray)) ].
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
g.report()
