Class {
	#name : 'PharoHtmlTextRendererTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Web-Tests',
	#package : 'PharOffice-Web-Tests'
}

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> hasAnchor: aText [

	^ (1 to: aText size) anySatisfy: [ :i | (aText attributesAt: i) anySatisfy: [ :a | a isKindOf: TextAnchor ] ]
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> pngDataUri [

	| form |
	form := Form extent: 6 @ 6 depth: 32.
	^ 'data:image/png;base64,' , (ByteArray streamContents: [ :s | PNGReadWriter putForm: form onStream: s ]) base64Encoded
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> render: aHtml [

	^ PharoHtmlTextRenderer render: aHtml
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> renderString: aHtml [

	^ (PharoHtmlTextRenderer render: aHtml) asString
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testBoldProducesEmphasis [

	self assert: (self text: (self render: '<b>strong</b>') hasAttributeOfClass: TextEmphasis)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testCidImageResolvedFromMap [

	| form cids t |
	form := Form extent: 5 @ 5 depth: 32.
	cids := Dictionary new
		        at: 'abc123' put: form;
		        yourself.
	t := PharoHtmlTextRenderer
		     render: '<img src="cid:abc123">'
		     onLink: [ :u |  ]
		     loadImages: true
		     cids: cids.
	self assert: (self hasAnchor: t)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testEntitiesDecoded [

	self assert: ((self renderString: '<p>a &amp; b &lt; c</p>') includesSubstring: 'a & b < c')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testHeadingAndParagraph [

	| s |
	s := self renderString: '<h1>Title</h1><p>Body text</p>'.
	self assert: (s includesSubstring: 'Title').
	self assert: (s includesSubstring: 'Body text')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testImageLoadedEmbedsInlineAnchor [

	| t |
	t := PharoHtmlTextRenderer render: '<p>x <img src="' , self pngDataUri , '"></p>' onLink: [ :u |  ] loadImages: true.
	self assert: (self hasAnchor: t)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testImagePlaceholderUsesAltOrSrc [

	| s |
	s := self renderString: '<img src="http://x/a.png" alt="Logo"><img src="http://y/b.gif">'.
	self assert: (s includesSubstring: '[Image: Logo]').
	self assert: (s includesSubstring: '[Image: http://y/b.gif]')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testImageWithoutLoadingIsPlaceholder [

	| t |
	t := PharoHtmlTextRenderer render: '<img src="http://x/a.png" alt="Logo">' onLink: [ :u |  ] loadImages: false.
	self assert: (t asString includesSubstring: '[Image: Logo]').
	self deny: (self hasAnchor: t)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testLinkProducesClickableAction [

	| t |
	t := PharoHtmlTextRenderer render: '<a href="http://x.org">click</a>' onLink: [ :u |  ].
	self assert: (t asString includesSubstring: 'click').
	self assert: (self text: t hasAttributeOfClass: TextAction)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testMalformedHtmlDoesNotError [

	| s |
	s := self renderString: '<p>unclosed <b>bold <i>nested'.
	self assert: (s includesSubstring: 'unclosed').
	self assert: (s includesSubstring: 'bold').
	self assert: (s includesSubstring: 'nested')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testNilAndEmptyAreSafe [

	self assert: (PharoHtmlTextRenderer render: nil) asString isEmpty.
	self assert: (PharoHtmlTextRenderer render: '') asString isEmpty
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testOrderedList [

	| s |
	s := self renderString: '<ol><li>one</li><li>two</li></ol>'.
	self assert: (s includesSubstring: '1. one').
	self assert: (s includesSubstring: '2. two')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testStripsCombiningGraphemeJoiner [

	| s |
	s := (PharoHtmlTextRenderer render: (String withAll: {
				       $a.
				       (Character value: 847).
				       (Character value: 173).
				       $b })) asString.
	self assert: s equals: 'ab'
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testStripsScriptAndStyle [

	| s |
	s := self renderString: '<p>visible</p><script>alert(1)</script><style>.x{}</style>'.
	self assert: (s includesSubstring: 'visible').
	self deny: (s includesSubstring: 'alert').
	self deny: (s includesSubstring: '.x{}')
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testStripsZeroWidthChars [

	| s |
	s := (PharoHtmlTextRenderer render: (String withAll: {
				       $a.
				       (Character value: 8203).
				       (Character value: 8204).
				       $b })) asString.
	self assert: s equals: 'ab'
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testUnknownCidIsPlaceholder [

	| t |
	t := PharoHtmlTextRenderer
		     render: '<img src="cid:missing" alt="Pic">'
		     onLink: [ :u |  ]
		     loadImages: true
		     cids: Dictionary new.
	self assert: (t asString includesSubstring: '[Image:').
	self deny: (self hasAnchor: t)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testUnorderedList [

	| s |
	s := self renderString: '<ul><li>alpha</li><li>beta</li></ul>'.
	self assert: (s includesSubstring: 'alpha').
	self assert: (s includesSubstring: 'beta').
	self assert: (s includes: (Character value: 8226))
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> testUnrecognizedImageFormatIsSafe [

	| uri t |
	uri := 'data:image/webp;base64,' , 'definitely not an image' asByteArray base64Encoded.
	t := PharoHtmlTextRenderer
		     render: '<img src="' , uri , '" alt="P">'
		     onLink: [ :u |  ]
		     loadImages: true
		     cids: nil.
	self assert: (t asString includesSubstring: '[Image:').
	self deny: (self hasAnchor: t)
]

{ #category : 'as yet unclassified' }
PharoHtmlTextRendererTest >> text: aText hasAttributeOfClass: aClass [

	1 to: aText size do: [ :i | ((aText attributesAt: i) anySatisfy: [ :a | a isKindOf: aClass ]) ifTrue: [ ^ true ] ].
	^ false
]
