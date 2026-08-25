Class {
	#name : 'WriterTextCodec',
	#superclass : 'Object',
	#category : 'PharOffice-Writer-Model',
	#package : 'PharOffice-Writer-Model'
}

{ #category : 'as yet unclassified' }
WriterTextCodec class >> decode: aDict [
	"Rebuild a live Text from a portable Dictionary."

	| s txt |
	s := (aDict at: #string ifAbsent: [ '' ]) asString.
	txt := s asText.
	(aDict at: #runs ifAbsent: [ #(  ) ]) do: [ :spec |
			| start stop |
			start := spec at: 1.
			stop := spec at: 2.
			(spec at: 3) do: [ :d |
					| attr |
					attr := self decodeAttribute: d.
					(attr notNil and: [ start >= 1 and: [ start <= stop and: [ stop <= s size ] ] ]) ifTrue: [
						txt addAttribute: attr from: start to: stop ] ] ].
	^ txt
]

{ #category : 'as yet unclassified' }
WriterTextCodec class >> decodeAttribute: d [

	| tag |
	tag := d at: 1.
	tag = #emph ifTrue: [ ^ TextEmphasis new emphasisCode: (d at: 2) ].
	tag = #color ifTrue: [ ^ TextColor color: (Color fromHexString: (d at: 2)) ].
	tag = #font ifTrue: [ ^ TextFontReference toFont: (LogicalFont familyName: (d at: 2) pointSize: (d at: 3)) ].
	tag = #align ifTrue: [ ^ TextAlignment new alignment: (d at: 2) ].
	^ nil
]

{ #category : 'as yet unclassified' }
WriterTextCodec class >> encode: aText [
	"Answer a portable, plain-data Dictionary describing aText."

	| specs |
	specs := OrderedCollection new.
	aText size > 0 ifTrue: [
			aText runs withStartStopAndValueDo: [ :start :stop :attrs |
					| descs |
					descs := OrderedCollection new.
					attrs do: [ :a |
							| d |
							d := self encodeAttribute: a.
							d ifNotNil: [ descs add: d ] ].
					descs ifNotEmpty: [ specs add: (Array with: start with: stop with: descs asArray) ] ] ].
	^ Dictionary new
		  at: #string put: aText string asString;
		  at: #runs put: specs asArray;
		  yourself
]

{ #category : 'as yet unclassified' }
WriterTextCodec class >> encodeAttribute: a [

	(a isKindOf: TextEmphasis) ifTrue: [ ^ Array with: #emph with: a emphasisCode ].
	(a isKindOf: TextColor) ifTrue: [ ^ Array with: #color with: a color asHexString ].
	(a isKindOf: TextFontReference) ifTrue: [ ^ Array with: #font with: a font familyName asString with: a font pointSize ].
	(a isKindOf: TextAlignment) ifTrue: [ ^ Array with: #align with: a alignment ].
	^ nil
]
