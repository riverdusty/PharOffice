#!/usr/bin/env python3
"""PharOffice-Writer model layer.

Key design decision (learned the hard way): a live Pharo `Text` carries
`TextFontReference`/`LogicalFont` and `TextColor` objects that Soil/Fuel cannot
safely materialise -- reading one back crashed the image. So we NEVER persist a
raw Text. `WriterTextCodec` converts Text <-> a portable plain-data form
(strings / ints / symbols / arrays only), and THAT is what Soil, Fuel and STON
store. Reconstruction rebuilds the attributes from the plain descriptors.

Portable form (a Dictionary):
  #string -> the raw String
  #runs   -> Array of { start. stop. { descriptor... } }
             descriptor is one of:
               #( #emph  <emphasisCode:Int> )
               #( #color <hex:String e.g. 'FF0000'> )
               #( #font  <family:String> <pointSize:Int> )
               #( #align <alignment:Int> )
"""
from genie import G

g = G()
PKG = "PharOffice-Writer-Model"

# ---------------------------------------------------------------- codec -------
g.klass("WriterTextCodec", "Object", PKG)

g.method("WriterTextCodec class", """encode: aText
	"Answer a portable, plain-data Dictionary describing aText."
	| specs |
	specs := OrderedCollection new.
	aText size > 0 ifTrue: [
		aText runs withStartStopAndValueDo: [ :start :stop :attrs |
			| descs |
			descs := OrderedCollection new.
			attrs do: [ :a | | d | d := self encodeAttribute: a. d ifNotNil: [ descs add: d ] ].
			descs ifNotEmpty: [ specs add: (Array with: start with: stop with: descs asArray) ] ] ].
	^ Dictionary new
		at: #string put: aText string asString;
		at: #runs put: specs asArray;
		yourself""")

g.method("WriterTextCodec class", """encodeAttribute: a
	(a isKindOf: TextEmphasis) ifTrue: [ ^ Array with: #emph with: a emphasisCode ].
	(a isKindOf: TextColor) ifTrue: [ ^ Array with: #color with: a color asHexString ].
	(a isKindOf: TextFontReference) ifTrue: [ ^ Array with: #font with: a font familyName asString with: a font pointSize ].
	(a isKindOf: TextAlignment) ifTrue: [ ^ Array with: #align with: a alignment ].
	^ nil""")

g.method("WriterTextCodec class", """decode: aDict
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
			(attr notNil and: [ start >= 1 and: [ start <= stop and: [ stop <= s size ] ] ])
				ifTrue: [ txt addAttribute: attr from: start to: stop ] ] ].
	^ txt""")

g.method("WriterTextCodec class", """decodeAttribute: d
	| tag |
	tag := d at: 1.
	tag = #emph ifTrue: [ ^ TextEmphasis new emphasisCode: (d at: 2) ].
	tag = #color ifTrue: [ ^ TextColor color: (Color fromHexString: (d at: 2)) ].
	tag = #font ifTrue: [ ^ TextFontReference toFont: (LogicalFont familyName: (d at: 2) pointSize: (d at: 3)) ].
	tag = #align ifTrue: [ ^ TextAlignment new alignment: (d at: 2) ].
	^ nil""")

# ------------------------------------------------------------- document -------
g.klass("WriterDocument", "Object", PKG,
        slots=["id", "title", "body", "filePath", "dirty"])

g.method("WriterDocument class", """new
	^ super new initialize""")

g.method("WriterDocument class", """title: aString body: aText
	^ self new title: aString; body: aText; yourself""")

g.method("WriterDocument class", """fromPortable: aDict
	| doc |
	doc := self new.
	doc setId: (aDict at: #id ifAbsent: [ nil ]).
	doc title: (aDict at: #title ifAbsent: [ 'Untitled' ]).
	doc setBody: (WriterTextCodec decode: aDict).
	doc markClean.
	^ doc""")

g.method("WriterDocument", """initialize
	super initialize.
	id := UUID new asString36.
	title := 'Untitled'.
	body := Text new.
	dirty := false""")

g.method("WriterDocument", """id
	^ id""")
g.method("WriterDocument", """setId: aString
	aString ifNotNil: [ id := aString ]""")
g.method("WriterDocument", """title
	^ title""")
g.method("WriterDocument", """title: aString
	title := aString.
	self markDirty""")
g.method("WriterDocument", """body
	^ body""")
g.method("WriterDocument", """body: aText
	body := aText.
	self markDirty""")
g.method("WriterDocument", """setBody: aText
	"Set the body without marking dirty (used when loading)."
	body := aText""")
g.method("WriterDocument", """filePath
	^ filePath""")
g.method("WriterDocument", """filePath: aRefOrNil
	filePath := aRefOrNil""")

g.method("WriterDocument", """isDirty
	^ dirty""")
g.method("WriterDocument", """markDirty
	dirty := true""")
g.method("WriterDocument", """markClean
	dirty := false""")

g.method("WriterDocument", """plainText
	^ body string""")
g.method("WriterDocument", """characterCount
	^ body size""")
g.method("WriterDocument", """wordCount
	^ (body string substrings: (String with: Character space with: Character tab with: Character cr with: Character lf)) size""")

g.method("WriterDocument", """asPortable
	| dict |
	dict := WriterTextCodec encode: body.
	dict at: #id put: id.
	dict at: #title put: title.
	^ dict""")

g.method("WriterDocument", """displayName
	^ title ifNil: [ 'Untitled' ]""")

g.method("WriterDocument", """printOn: aStream
	aStream nextPutAll: 'WriterDocument('; nextPutAll: self displayName; nextPut: $)""")

g.report()
