Class {
	#name : 'WriterTextCodecTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Writer-Tests',
	#package : 'PharOffice-Writer-Tests'
}

{ #category : 'as yet unclassified' }
WriterTextCodecTest >> sampleText [

	| t |
	t := 'Hello brave world' asText.
	t addAttribute: TextEmphasis bold from: 1 to: 5.
	t addAttribute: (TextColor color: Color red) from: 7 to: 11.
	t addAttribute: (TextFontReference toFont: (LogicalFont familyName: 'Source Sans Pro' pointSize: 18)) from: 13 to: 17.
	^ t
]

{ #category : 'as yet unclassified' }
WriterTextCodecTest >> testAlignmentRoundTrips [

	| t back |
	t := 'centered' asText.
	t addAttribute: TextAlignment centered from: 1 to: 8.
	back := WriterTextCodec decode: (WriterTextCodec encode: t).
	self assert: ((back attributesAt: 3) anySatisfy: [ :a | (a isKindOf: TextAlignment) and: [ a alignment = 2 ] ])
]

{ #category : 'as yet unclassified' }
WriterTextCodecTest >> testEmptyText [

	| back |
	back := WriterTextCodec decode: (WriterTextCodec encode: Text new).
	self assert: back string isEmpty
]

{ #category : 'as yet unclassified' }
WriterTextCodecTest >> testPortableIsPlainData [
	"The portable form must contain no live Text/font/colour objects."

	| dict |
	dict := WriterTextCodec encode: self sampleText.
	self assert: (dict at: #string) class equals: ByteString.
	(dict at: #runs) do: [ :spec |
			(spec at: 3) do: [ :desc |
					self assert: (desc first isKindOf: Symbol).
					desc do: [ :part | self assert: (part isString or: [ part isSymbol or: [ part isNumber ] ]) ] ] ]
]

{ #category : 'as yet unclassified' }
WriterTextCodecTest >> testRoundTripPreservesRuns [

	| t back |
	t := self sampleText.
	back := WriterTextCodec decode: (WriterTextCodec encode: t).
	self assert: back string equals: t string.
	self assert: back runs equals: t runs
]
