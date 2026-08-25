Class {
	#name : 'PharoHtmlTextRenderer',
	#superclass : 'Object',
	#instVars : [
		'stream',
		'linkHandler',
		'orderedCounters',
		'loadImages',
		'cidImages'
	],
	#category : 'PharOffice-Web',
	#package : 'PharOffice-Web'
}

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer class >> openExternally: aUrl [
	"Best-effort: open the URL in the system browser; never fail the render."

	[
	(Smalltalk globals at: #WebBrowser ifAbsent: [ nil ])
		ifNotNil: [ :wb | wb openOn: aUrl ]
		ifNil: [ Clipboard clipboardText: aUrl ] ]
		on: Error
		do: [ :e |  ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer class >> render: aHtmlString [

	^ self new render: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer class >> render: aHtmlString onLink: aBlock [

	^ self new
		  linkHandler: aBlock;
		  render: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer class >> render: aHtmlString onLink: aBlock loadImages: aFlag [

	^ self new
		  linkHandler: aBlock;
		  loadImages: aFlag;
		  render: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer class >> render: aHtmlString onLink: aBlock loadImages: aFlag cids: aDict [

	^ self new
		  linkHandler: aBlock;
		  loadImages: aFlag;
		  cidImages: aDict;
		  render: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> blankLine [
	"ensure a paragraph break, without piling up newlines"

	| s |
	s := stream contents asString.
	(s isEmpty or: [ s last = Character lf ]) ifFalse: [ stream nextPut: Character lf ].
	stream nextPut: Character lf
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> cidImages: aDict [

	cidImages := aDict
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> cleaned [

	| t |
	t := stream contents.
	[ t asString includesSubstring: (String with: Character lf with: Character lf with: Character lf) ] whileTrue: [
			t := t
				     copyReplaceAll: (String with: Character lf with: Character lf with: Character lf)
				     with: (String with: Character lf with: Character lf) ].
	^ t trimBoth
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> collapse: aString [

	| out lastWasSpace |
	out := String new writeStream.
	lastWasSpace := false.
	aString do: [ :c |
			| v |
			v := c asInteger.
			(self isIgnorableChar: v) ifFalse: [
					(c isSeparator or: [ v = 160 ])
						ifTrue: [
								lastWasSpace ifFalse: [
										out nextPut: Character space.
										lastWasSpace := true ] ]
						ifFalse: [
								out nextPut: c.
								lastWasSpace := false ] ] ].
	^ out contents
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> decodeDataUri: src [

	| comma |
	comma := src indexOf: $,.
	comma = 0 ifTrue: [ ^ nil ].
	^ [ ImageReadWriter formFromStream: (src copyFrom: comma + 1 to: src size) base64Decoded readStream ]
		  on: Error , UnrecognizedImageFormatError
		  do: [ :e | nil ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> emit: aString attributes: attrs [

	| t |
	(aString isNil or: [ aString isEmpty ]) ifTrue: [ ^ self ].
	t := aString asText.
	attrs do: [ :a | t addAttribute: a ].
	stream nextPutAll: t
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> emitInlineForm: aForm [

	| anchored |
	anchored := (String with: (Character value: 1)) asText.
	anchored addAttribute: (TextAnchor new anchoredMorph: aForm).
	stream nextPutAll: anchored
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> fetchImageForm: src [

	(src beginsWith: 'cid:') ifTrue: [ ^ self resolveCid: (src allButFirst: 4) ].
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [ ^ PharoWebImageCache formForUrl: src ].
	^ nil
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> headingFontFor: aName [

	| bump |
	bump := aName = 'h1'
		        ifTrue: [ 8 ]
		        ifFalse: [
				        aName = 'h2'
					        ifTrue: [ 5 ]
					        ifFalse: [
							        aName = 'h3'
								        ifTrue: [ 3 ]
								        ifFalse: [ 1 ] ] ].
	^ [
		  TextFontReference toFont:
			  (LogicalFont familyName: TextStyle defaultFont familyName pointSize: TextStyle defaultFont pointSize + bump) ]
		  on: Error
		  do: [ :e | TextEmphasis bold ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> isIgnorableChar: v [
	"invisible spacer/formatting chars marketing preheaders inject; keep tab/newline"

	^ (#( 847 173 6158 8203 8204 8205 8206 8207 8288 8290 8291 65279 ) includes: v) or: [ v < 32 and: [ v ~= 9 and: [ v ~= 10 ] ] ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> linkHandler: aBlock [

	linkHandler := aBlock
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> loadImages: aBoolean [

	loadImages := aBoolean
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> maxImageWidth [

	^ 680
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> monospaceAttribute [

	^ [ TextFontReference toFont: (LogicalFont familyName: 'Source Code Pro' pointSize: TextStyle defaultFont pointSize) ]
		  on: Error
		  do: [ :e | TextEmphasis normal ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> newline [

	stream nextPut: Character lf
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> onLink: aUrl [

	linkHandler ifNotNil: [ :h | ^ h value: aUrl ].
	self class openExternally: aUrl
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> render: aHtmlString [

	| doc |
	orderedCounters := OrderedCollection new.
	stream := Text new writeStream.
	doc := [ XMLHTMLParser parse: (aHtmlString ifNil: [ '' ]) ]
		       on: Error
		       do: [ :e | nil ].
	doc ifNil: [ ^ (aHtmlString ifNil: [ '' ]) asText ].
	self visit: doc root attributes: OrderedCollection new.
	^ self cleaned
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> resolveCid: anId [

	| key |
	cidImages ifNil: [ ^ nil ].
	key := anId trimBoth.
	^ cidImages at: key ifAbsent: [ "tolerate a domain suffix mismatch: cid:foo@host vs Content-ID: foo"
			  cidImages
				  at: (key copyUpTo: $@)
				  ifAbsent: [
				  cidImages keys detect: [ :k | (k copyUpTo: $@) = (key copyUpTo: $@) ] ifFound: [ :k | cidImages at: k ] ifNone: [ nil ] ] ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> scaleForm: aForm toWidth: w [

	aForm width <= w ifTrue: [ ^ aForm ].
	^ aForm scaledToSize: w @ (aForm height * w // aForm width)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visit: aNode attributes: attrs [

	(aNode isKindOf: XMLString) ifTrue: [ ^ self emit: (self collapse: aNode string) attributes: attrs ].
	(aNode isKindOf: XMLElement) ifFalse: [ ^ self ].
	self visitElement: aNode attributes: attrs
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visitChildrenOf: aNode attributes: attrs [

	aNode nodes do: [ :child | self visit: child attributes: attrs ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visitElement: el attributes: attrs [

	| name |
	name := el name asLowercase.
	(#( head style script title meta link base ) includes: name) ifTrue: [ ^ self ].
	name = 'br' ifTrue: [ ^ self newline ].
	name = 'hr' ifTrue: [
			^ self
				  blankLine;
				  emit: (String new: 40 withAll: $-) attributes: (attrs copyWith: (TextColor color: Color gray));
				  blankLine ].
	name = 'img' ifTrue: [ ^ self visitImage: el attributes: attrs ].
	(#( b strong ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) ].
	(#( i em ) includes: name) ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis italic) ].
	name = 'u' ifTrue: [ ^ self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis underlined) ].
	(#( code tt kbd samp ) includes: name) ifTrue: [
		^ self visitChildrenOf: el attributes: (attrs copyWith: self monospaceAttribute) ].
	name = 'a' ifTrue: [ ^ self visitLink: el attributes: attrs ].
	(#( h1 h2 h3 h4 ) includes: name) ifTrue: [
			self blankLine.
			self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold) , { (self headingFontFor: name) }.
			^ self blankLine ].
	(#( h5 h6 ) includes: name) ifTrue: [
			self blankLine.
			self visitChildrenOf: el attributes: (attrs copyWith: TextEmphasis bold).
			^ self blankLine ].
	(#( p div section article header footer ) includes: name) ifTrue: [
			self blankLine.
			self visitChildrenOf: el attributes: attrs.
			^ self blankLine ].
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
	self visitChildrenOf: el attributes: attrs
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visitImage: el attributes: attrs [

	| src alt |
	src := (el attributeAt: 'src' ifAbsent: [ '' ]) trimBoth.
	alt := (el attributeAt: 'alt' ifAbsent: [ '' ]) trimBoth.
	(loadImages == true and: [ src notEmpty ]) ifTrue: [
			| form |
			form := self fetchImageForm: src.
			form ifNotNil: [ ^ self emitInlineForm: (self scaleForm: form toWidth: self maxImageWidth) ] ].
	self
		emit: '[Image: ' , (alt notEmpty
				 ifTrue: [ alt ]
				 ifFalse: [
						 src notEmpty
							 ifTrue: [ src copyFrom: 1 to: (src size min: 60) ]
							 ifFalse: [ 'image' ] ]) , ']'
		attributes: (attrs copyWith: (TextColor color: Color gray))
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visitLink: el attributes: attrs [

	| href linkAttrs |
	href := el attributeAt: 'href' ifAbsent: [ nil ].
	linkAttrs := attrs copyWith: (TextColor color: Color blue).
	linkAttrs := linkAttrs copyWith: TextEmphasis underlined.
	href ifNotNil: [ linkAttrs := linkAttrs copyWith: (TextAction new actOnClickBlock: [ self onLink: href ]) ].
	self visitChildrenOf: el attributes: linkAttrs
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRenderer >> visitList: el ordered: isOrdered attributes: attrs [

	| index bullet |
	self blankLine.
	bullet := String with: (Character value: 8226) with: Character space.
	index := 0.
	el nodes do: [ :child |
			(child isElement and: [ child name asLowercase = 'li' ]) ifTrue: [
					index := index + 1.
					self
						emit: (isOrdered
								 ifTrue: [ index printString , '. ' ]
								 ifFalse: [ bullet ])
						attributes: attrs.
					self visitChildrenOf: child attributes: attrs.
					self newline ] ].
	self blankLine
]
