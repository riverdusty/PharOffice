Class {
	#name : 'PharOfficeDatabaseTest',
	#superclass : 'TestCase',
	#instVars : [
		'db',
		'dir'
	],
	#category : 'PharOffice-Storage-Tests',
	#package : 'PharOffice-Storage-Tests'
}

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> setUp [

	super setUp.
	dir := (FileLocator temp / ('pharoffice-dbtest-' , 99 atRandom printString)) asFileReference.
	dir exists ifTrue: [ dir deleteAll ].
	db := (PharOfficeDatabase name: 'test' directory: dir) open
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> tearDown [

	db ifNotNil: [ db close ].
	dir ifNotNil: [ dir exists ifTrue: [ dir deleteAll ] ].
	super tearDown
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testAssetLivesUnderAssetsDir [

	db writeAsset: 'x.dat' bytes: #[ 9 ].
	self assert: (db assetReference: 'x.dat') parent basename equals: 'assets'
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testAssetWriteRead [

	| bytes |
	bytes := #[ 1 2 3 4 5 ].
	db writeAsset: 'a.bin' bytes: bytes.
	self assert: (db assetExists: 'a.bin').
	self assert: (db readAssetBytes: 'a.bin') asArray equals: bytes asArray
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testAtIfAbsent [

	self assert: (db at: #missing ifAbsent: [ #default ]) equals: #default
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testAtPutRoundTrip [

	db at: #k put: 'v'.
	self assert: (db at: #k) equals: 'v'
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testIncrementalCollectionEdit [

	db commitDo: [ :root | root at: #xs put: (OrderedCollection with: 'a') ].
	db commitDo: [ :root | (root at: #xs) add: 'b' ].
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	self assert: (db at: #xs) asArray equals: #( 'a' 'b' )
]

{ #category : 'as yet unclassified' }
PharOfficeDatabaseTest >> testPersistsAcrossReopen [

	db at: #k put: 42.
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	self assert: (db at: #k) equals: 42
]
