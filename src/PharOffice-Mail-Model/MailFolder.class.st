Class {
	#name : 'MailFolder',
	#superclass : 'Object',
	#instVars : [
		'name',
		'account',
		'items',
		'specialUse',
		'subfolders',
		'parent',
		'label',
		'loaded'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailFolder class >> named: aString account: anAccount [

	^ self new
		  name: aString;
		  account: anAccount;
		  yourself
]

{ #category : 'as yet unclassified' }
MailFolder >> account [

	^ account
]

{ #category : 'as yet unclassified' }
MailFolder >> account: anAccount [

	account := anAccount
]

{ #category : 'as yet unclassified' }
MailFolder >> addItem: aMailItem [

	aMailItem folder: self.
	items addFirst: aMailItem.
	^ aMailItem
]

{ #category : 'as yet unclassified' }
MailFolder >> addSubfolder: aFolder [

	aFolder parent: self.
	self subfolders addLast: aFolder.
	^ aFolder
]

{ #category : 'as yet unclassified' }
MailFolder >> allFoldersDo: aBlock [

	aBlock value: self.
	self subfolders do: [ :sub | sub allFoldersDo: aBlock ]
]

{ #category : 'as yet unclassified' }
MailFolder >> displayName [

	| base |
	base := self label.
	^ self unreadCount > 0
		  ifTrue: [ base , ' (' , self unreadCount printString , ')' ]
		  ifFalse: [ base ]
]

{ #category : 'as yet unclassified' }
MailFolder >> hasSubfolders [

	^ self subfolders notEmpty
]

{ #category : 'as yet unclassified' }
MailFolder >> initialize [

	super initialize.
	items := OrderedCollection new.
	subfolders := OrderedCollection new
]

{ #category : 'as yet unclassified' }
MailFolder >> items [

	^ items
]

{ #category : 'as yet unclassified' }
MailFolder >> items: aCollection [

	items := aCollection asOrderedCollection.
	items do: [ :i | i folder: self ]
]

{ #category : 'as yet unclassified' }
MailFolder >> label [

	^ label ifNil: [ name ]
]

{ #category : 'as yet unclassified' }
MailFolder >> label: aString [

	label := aString
]

{ #category : 'as yet unclassified' }
MailFolder >> loaded [

	^ loaded ifNil: [ false ]
]

{ #category : 'as yet unclassified' }
MailFolder >> loaded: aBoolean [

	loaded := aBoolean
]

{ #category : 'as yet unclassified' }
MailFolder >> name [

	^ name
]

{ #category : 'as yet unclassified' }
MailFolder >> name: aString [

	name := aString
]

{ #category : 'as yet unclassified' }
MailFolder >> parent [

	^ parent
]

{ #category : 'as yet unclassified' }
MailFolder >> parent: aFolder [

	parent := aFolder
]

{ #category : 'as yet unclassified' }
MailFolder >> removeItem: aMailItem [

	items remove: aMailItem ifAbsent: [ ]
]

{ #category : 'as yet unclassified' }
MailFolder >> size [

	^ items size
]

{ #category : 'as yet unclassified' }
MailFolder >> specialUse [

	^ specialUse
]

{ #category : 'as yet unclassified' }
MailFolder >> specialUse: aSymbol [

	specialUse := aSymbol
]

{ #category : 'as yet unclassified' }
MailFolder >> subfolders [

	^ subfolders ifNil: [ subfolders := OrderedCollection new ]
]

{ #category : 'as yet unclassified' }
MailFolder >> unreadCount [

	^ items count: [ :i | i seen not ]
]
