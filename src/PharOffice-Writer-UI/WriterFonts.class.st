Class {
	#name : 'WriterFonts',
	#superclass : 'Object',
	#category : 'PharOffice-Writer-UI',
	#package : 'PharOffice-Writer-UI'
}

{ #category : 'as yet unclassified' }
WriterFonts class >> availableFamilies [

	self ensureLoaded.
	^ (FreeTypeFontProvider current families collect: [ :f | f familyName ]) asSet asSortedCollection asArray
]

{ #category : 'as yet unclassified' }
WriterFonts class >> defaultFamily [

	^ TextStyle defaultFont familyName
]

{ #category : 'as yet unclassified' }
WriterFonts class >> defaultSize [

	^ 12
]

{ #category : 'as yet unclassified' }
WriterFonts class >> ensureLoaded [
	"Scan OS fonts once so the family list isn't just the two embedded faces."

	FreeTypeFontProvider current families size < 10 ifTrue: [
			[ FreeTypeFontProvider current updateFromSystem ]
				on: Error
				do: [ :e |  ] ]
]

{ #category : 'as yet unclassified' }
WriterFonts class >> namedColors [
	"Ordered pairs name -> Color for the colour drop list."

	^ {
		  ('Automatic' -> Color black).
		  ('Black' -> Color black).
		  ('Gray' -> Color gray).
		  ('Red' -> Color red).
		  ('Orange' -> Color orange).
		  ('Yellow' -> (Color r: 0.85 g: 0.7 b: 0.0)).
		  ('Green' -> (Color r: 0.0 g: 0.55 b: 0.0)).
		  ('Teal' -> (Color r: 0.0 g: 0.5 b: 0.5)).
		  ('Blue' -> Color blue).
		  ('Navy' -> (Color r: 0.1 g: 0.1 b: 0.5)).
		  ('Purple' -> (Color r: 0.5 g: 0.0 b: 0.5)) }
]

{ #category : 'as yet unclassified' }
WriterFonts class >> sizes [

	^ #( 8 9 10 11 12 14 16 18 20 22 24 28 32 36 48 72 )
]
