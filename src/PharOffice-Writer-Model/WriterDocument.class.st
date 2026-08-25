Class {
	#name : 'WriterDocument',
	#superclass : 'Object',
	#instVars : [
		'id',
		'title',
		'body',
		'filePath',
		'dirty'
	],
	#category : 'PharOffice-Writer-Model',
	#package : 'PharOffice-Writer-Model'
}

{ #category : 'as yet unclassified' }
WriterDocument class >> fromFile: aReference [

	| ref dict doc |
	ref := aReference asFileReference.
	dict := FLMaterializer materializeFromFileNamed: ref fullName.
	doc := self fromPortable: dict.
	doc filePath: ref.
	^ doc
]

{ #category : 'as yet unclassified' }
WriterDocument class >> fromPortable: aDict [

	| doc |
	doc := self new.
	doc setId: (aDict at: #id ifAbsent: [ nil ]).
	doc title: (aDict at: #title ifAbsent: [ 'Untitled' ]).
	doc setBody: (WriterTextCodec decode: aDict).
	doc markClean.
	^ doc
]

{ #category : 'as yet unclassified' }
WriterDocument class >> new [

	^ super new initialize
]

{ #category : 'as yet unclassified' }
WriterDocument class >> title: aString body: aText [

	^ self new
		  title: aString;
		  body: aText;
		  yourself
]

{ #category : 'as yet unclassified' }
WriterDocument >> asPortable [

	| dict |
	dict := WriterTextCodec encode: body.
	dict at: #id put: id.
	dict at: #title put: title.
	^ dict
]

{ #category : 'as yet unclassified' }
WriterDocument >> body [

	^ body
]

{ #category : 'as yet unclassified' }
WriterDocument >> body: aText [

	body := aText.
	self markDirty
]

{ #category : 'as yet unclassified' }
WriterDocument >> characterCount [

	^ body size
]

{ #category : 'as yet unclassified' }
WriterDocument >> displayName [

	^ title ifNil: [ 'Untitled' ]
]

{ #category : 'as yet unclassified' }
WriterDocument >> filePath [

	^ filePath
]

{ #category : 'as yet unclassified' }
WriterDocument >> filePath: aRefOrNil [

	filePath := aRefOrNil
]

{ #category : 'as yet unclassified' }
WriterDocument >> id [

	^ id
]

{ #category : 'as yet unclassified' }
WriterDocument >> initialize [

	super initialize.
	id := UUID new asString36.
	title := 'Untitled'.
	body := Text new.
	dirty := false
]

{ #category : 'as yet unclassified' }
WriterDocument >> isDirty [

	^ dirty
]

{ #category : 'as yet unclassified' }
WriterDocument >> markClean [

	dirty := false
]

{ #category : 'as yet unclassified' }
WriterDocument >> markDirty [

	dirty := true
]

{ #category : 'as yet unclassified' }
WriterDocument >> plainText [

	^ body string
]

{ #category : 'as yet unclassified' }
WriterDocument >> printOn: aStream [

	aStream
		nextPutAll: 'WriterDocument(';
		nextPutAll: self displayName;
		nextPut: $)
]

{ #category : 'as yet unclassified' }
WriterDocument >> saveToFile: aReference [
	"Write this document to a Fuel `.paw` file (plain-data portable form)."

	| ref |
	ref := aReference asFileReference.
	FLSerializer serialize: self asPortable toFileNamed: ref fullName.
	filePath := ref.
	self markClean.
	^ ref
]

{ #category : 'as yet unclassified' }
WriterDocument >> setBody: aText [
	"Set the body without marking dirty (used when loading)."

	body := aText
]

{ #category : 'as yet unclassified' }
WriterDocument >> setId: aString [

	aString ifNotNil: [ id := aString ]
]

{ #category : 'as yet unclassified' }
WriterDocument >> title [

	^ title
]

{ #category : 'as yet unclassified' }
WriterDocument >> title: aString [

	title := aString.
	self markDirty
]

{ #category : 'as yet unclassified' }
WriterDocument >> wordCount [

	^ (body string substrings: (String
			    with: Character space
			    with: Character tab
			    with: Character cr
			    with: Character lf)) size
]
