Class {
	#name : 'PharOfficeStorage',
	#superclass : 'Object',
	#classVars : [
		'Databases'
	],
	#category : 'PharOffice-Storage',
	#package : 'PharOffice-Storage'
}

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> closeAll [

	Databases ifNotNil: [ Databases valuesDo: [ :db | db close ] ].
	Databases := nil
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> core [

	^ self databaseNamed: #core
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> dataDirectory [
	"Root folder that holds one subdirectory per database."

	^ (Smalltalk imageDirectory / 'pharoffice-data') ensureCreateDirectory
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> databaseNamed: aSymbol [

	^ self databases
		  at: aSymbol
		  ifAbsentPut: [ (PharOfficeDatabase name: aSymbol asString directory: self dataDirectory / aSymbol asString) open ]
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> databases [

	^ Databases ifNil: [ Databases := Dictionary new ]
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> mail [

	^ self databaseNamed: #mail
]

{ #category : 'as yet unclassified' }
PharOfficeStorage class >> reset [

	self closeAll
]
