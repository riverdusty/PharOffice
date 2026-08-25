Class {
	#name : 'TestImapBackend',
	#superclass : 'ImapBackend',
	#instVars : [
		'fakeClient'
	],
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
TestImapBackend >> fakeClient: aClient [

	fakeClient := aClient
]

{ #category : 'as yet unclassified' }
TestImapBackend >> openClient [

	^ fakeClient
]
