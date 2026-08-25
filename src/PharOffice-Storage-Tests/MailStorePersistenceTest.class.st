Class {
	#name : 'MailStorePersistenceTest',
	#superclass : 'TestCase',
	#instVars : [
		'dir',
		'db'
	],
	#category : 'PharOffice-Storage-Tests',
	#package : 'PharOffice-Storage-Tests'
}

{ #category : 'as yet unclassified' }
MailStorePersistenceTest >> sampleAccount [

	^ MailAccount new
		  name: 'Work';
		  email: 'me@here.org';
		  incomingProtocol: #imap;
		  incomingHost: 'imap.here.org';
		  incomingPort: 993;
		  incomingSecurity: #ssl;
		  incomingUser: 'me';
		  incomingPassword: 'pw';
		  outgoingHost: 'smtp.here.org';
		  outgoingPort: 465;
		  outgoingSecurity: #ssl;
		  yourself
]

{ #category : 'as yet unclassified' }
MailStorePersistenceTest >> setUp [
	"Use a private database instance, not the shared core, to stay isolated."

	super setUp.
	dir := (FileLocator temp / ('pharoffice-mailstore-' , 99 atRandom printString)) asFileReference.
	dir exists ifTrue: [ dir deleteAll ].
	db := (PharOfficeDatabase name: 'test' directory: dir) open
]

{ #category : 'as yet unclassified' }
MailStorePersistenceTest >> tearDown [

	db ifNotNil: [ db close ].
	dir ifNotNil: [ dir exists ifTrue: [ dir deleteAll ] ].
	super tearDown
]

{ #category : 'as yet unclassified' }
MailStorePersistenceTest >> testAccountRoundTrip [

	| a |
	db at: #accounts put: (OrderedCollection with: self sampleAccount).
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	a := (db at: #accounts) first.
	self assert: a name equals: 'Work'.
	self assert: a incomingPort equals: 993.
	self assert: a incomingSecurity equals: #ssl.
	self assert: a incomingPassword equals: 'pw'
]

{ #category : 'as yet unclassified' }
MailStorePersistenceTest >> testTransientRebuildsAfterLoad [

	| a |
	db at: #accounts put: (OrderedCollection with: self sampleAccount).
	db close.
	db := (PharOfficeDatabase name: 'test' directory: dir) open.
	a := (db at: #accounts) first.
	self assert: a announcer class equals: Announcer.
	self assert: a folders isEmpty.
	self assert: a inbox name equals: 'INBOX'
]
