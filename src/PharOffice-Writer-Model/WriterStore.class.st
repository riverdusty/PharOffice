Class {
	#name : 'WriterStore',
	#superclass : 'Object',
	#instVars : [
		'documents'
	],
	#classVars : [
		'Default'
	],
	#category : 'PharOffice-Writer-Model',
	#package : 'PharOffice-Writer-Model'
}

{ #category : 'as yet unclassified' }
WriterStore class >> database [

	^ PharOfficeStorage databaseNamed: #docs
]

{ #category : 'as yet unclassified' }
WriterStore class >> default [

	^ Default ifNil: [ Default := self load ]
]

{ #category : 'as yet unclassified' }
WriterStore class >> documentsKey [

	^ #writerDocuments
]

{ #category : 'as yet unclassified' }
WriterStore class >> fallbackFile [

	^ Smalltalk imageDirectory / 'pharoffice-writer-docs.fuel'
]

{ #category : 'as yet unclassified' }
WriterStore class >> load [
	"Load the document library. Soil first; on failure fall back to the Fuel
	snapshot. Stored values are portable plain-data dicts -> decode each."

	| store portables loaded |
	store := self new.
	portables := nil.
	loaded := false.
	[
		portables := self database at: self documentsKey ifAbsent: [ #(  ) ].
		loaded := true ]
		on: Error
		do: [ :e |  ].
	(loaded not or: [ portables isNil ]) ifTrue: [ portables := self loadFallback ].
	(portables ifNil: [ #(  ) ]) do: [ :dict |
			[ store documents add: (WriterDocument fromPortable: dict) ]
				on: Error
				do: [ :e |  ] ].
	^ store
]

{ #category : 'as yet unclassified' }
WriterStore class >> loadFallback [

	| ref |
	ref := self fallbackFile.
	ref exists ifFalse: [ ^ #(  ) ].
	^ [ FLMaterializer materializeFromFileNamed: ref fullName ]
		  on: Error
		  do: [ :e | #(  ) ]
]

{ #category : 'as yet unclassified' }
WriterStore class >> reset [

	Default := nil
]

{ #category : 'as yet unclassified' }
WriterStore >> documentWithId: anId [

	^ documents detect: [ :d | d id = anId ] ifNone: [ nil ]
]

{ #category : 'as yet unclassified' }
WriterStore >> documents [

	^ documents
]

{ #category : 'as yet unclassified' }
WriterStore >> initialize [

	super initialize.
	documents := OrderedCollection new
]

{ #category : 'as yet unclassified' }
WriterStore >> persist [
	"Write to Soil; always also refresh the Fuel snapshot as a durable fallback."

	| portables |
	portables := self portables asArray.
	[ self class database at: self class documentsKey put: portables ]
		on: Error
		do: [ :e |  ].
	self persistFallback: portables
]

{ #category : 'as yet unclassified' }
WriterStore >> persistFallback: portables [

	[ FLSerializer serialize: portables toFileNamed: self class fallbackFile fullName ]
		on: Error
		do: [ :e |  ]
]

{ #category : 'as yet unclassified' }
WriterStore >> portables [

	^ documents collect: [ :d | d asPortable ]
]

{ #category : 'as yet unclassified' }
WriterStore >> remove: aDocument [

	documents removeAllSuchThat: [ :d | d id = aDocument id ].
	self persist
]

{ #category : 'as yet unclassified' }
WriterStore >> save: aDocument [
	"Upsert by id, then persist the whole library."

	| existing |
	existing := self documentWithId: aDocument id.
	existing
		ifNil: [ documents add: aDocument ]
		ifNotNil: [ existing == aDocument ifFalse: [ documents replaceAll: existing with: aDocument ] ].
	aDocument markClean.
	self persist.
	^ aDocument
]
