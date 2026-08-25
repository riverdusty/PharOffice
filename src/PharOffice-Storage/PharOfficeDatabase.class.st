Class {
	#name : 'PharOfficeDatabase',
	#superclass : 'Object',
	#instVars : [
		'name',
		'directory',
		'soil'
	],
	#category : 'PharOffice-Storage',
	#package : 'PharOffice-Storage'
}

{ #category : 'as yet unclassified' }
PharOfficeDatabase class >> name: aString directory: aRef [

	^ self new
		  name: aString;
		  directory: aRef;
		  yourself
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> assetExists: aFilename [

	^ (self assetReference: aFilename) exists
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> assetReference: aFilename [

	^ self assetsDirectory / aFilename
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> assetsDirectory [

	^ directory / 'assets'
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> at: aKey [

	^ self readOnlyDo: [ :root | root at: aKey ifAbsent: [ nil ] ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> at: aKey ifAbsent: aBlock [

	^ self readOnlyDo: [ :root | root at: aKey ifAbsent: aBlock ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> at: aKey ifAbsentPut: aBlock [

	^ self commitDo: [ :root | root at: aKey ifAbsentPut: aBlock ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> at: aKey put: aValue [

	self commitDo: [ :root | root at: aKey put: aValue ].
	^ aValue
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> close [
	"Best-effort: on Windows Soil close can fail flushing an already-durable
	buffer; committed data is safe, so never let close throw."

	soil ifNotNil: [
			[ soil close ]
				on: Error
				do: [ :e |  ] ].
	soil := nil
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> commitDo: aBlock [
	"Run aBlock with the persistent root, marking it dirty, then commit."

	| tx result root |
	self ensureOpen.
	tx := soil newTransaction.
	root := tx root.
	result := aBlock value: root.
	tx markDirty: root.
	tx commit.
	^ result
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> dbDirectory [

	^ directory / 'db'
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> deleteAsset: aFilename [

	| ref |
	ref := self assetReference: aFilename.
	ref exists ifTrue: [ ref delete ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> directory [

	^ directory
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> directory: aFileReference [

	directory := aFileReference asFileReference
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> ensureOpen [

	self isOpen ifFalse: [ self open ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> initializeRoot [

	| tx |
	tx := soil newTransaction.
	tx root: Dictionary new.
	tx commit
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> isOpen [

	^ soil notNil and: [ soil isOpen ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> name [

	^ name
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> name: aString [

	name := aString
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> open [

	| dbDir |
	dbDir := self dbDirectory.
	(dbDir exists and: [ dbDir hasChildren ])
		ifTrue: [ self openExisting ]
		ifFalse: [
				soil := Soil new
					        path: dbDir fullName;
					        yourself.
				soil initializeFilesystem.
				self initializeRoot ].
	self assetsDirectory ensureCreateDirectory.
	^ self
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> openExisting [
	"Reopening a Soil DB on Windows after an unclean shutdown can intermittently
	fail with a #flush: primitive error; retry a few times before giving up."

	| attempts lastError |
	attempts := 0.
	[ attempts < 6 ] whileTrue: [
			attempts := attempts + 1.
			[
				soil := Soil new
					        path: self dbDirectory fullName;
					        yourself.
				soil open.
				^ self ]
				on: Error
				do: [ :e |
						lastError := e.
						[ soil ifNotNil: [ soil close ] ]
							on: Error
							do: [ :e2 |  ].
						(Delay forMilliseconds: 200) wait ] ].
	^ lastError signal
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> printOn: aStream [

	aStream
		nextPutAll: 'PharOfficeDatabase(';
		nextPutAll: (name ifNil: [ '?' ]);
		nextPut: $)
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> readAssetBytes: aFilename [

	^ (self assetReference: aFilename) binaryReadStreamDo: [ :s | s upToEnd ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> readOnlyDo: aBlock [
	"Run aBlock with the persistent root; nothing is written."

	| tx result |
	self ensureOpen.
	tx := soil newTransaction.
	result := aBlock value: tx root.
	tx abort.
	^ result
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> removeKey: aKey [

	self commitDo: [ :root | root removeKey: aKey ifAbsent: [ ] ]
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> soil [

	^ soil
]

{ #category : 'as yet unclassified' }
PharOfficeDatabase >> writeAsset: aFilename bytes: aByteArray [

	| ref |
	self assetsDirectory ensureCreateDirectory.
	ref := self assetReference: aFilename.
	ref binaryWriteStreamDo: [ :s | s nextPutAll: aByteArray ].
	^ aFilename
]
