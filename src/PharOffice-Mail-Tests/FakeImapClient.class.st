Class {
	#name : 'FakeImapClient',
	#superclass : 'Object',
	#instVars : [
		'messages',
		'selectedName'
	],
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
FakeImapClient >> close [

	^ self
]

{ #category : 'as yet unclassified' }
FakeImapClient >> fetch: aRange items: anItems [

	| parts lo hi |
	parts := aRange substrings: ':'.
	lo := parts first asNumber.
	hi := parts last asNumber.
	^ (lo to: (hi min: messages size)) collect: [ :i | messages at: i ]
]

{ #category : 'as yet unclassified' }
FakeImapClient >> logout [

	^ self
]

{ #category : 'as yet unclassified' }
FakeImapClient >> messages: aColl [

	messages := aColl asOrderedCollection
]

{ #category : 'as yet unclassified' }
FakeImapClient >> select: aName [

	selectedName := aName.
	^ messages size
]

{ #category : 'as yet unclassified' }
FakeImapClient >> uidFetch: aRange items: anItems [

	| from matches |
	from := (aRange readStream upTo: $:) asNumber.
	matches := messages select: [ :m | m uid >= from ].
	"model the IMAP X:* quirk: if none qualify, the server returns the last message"
	^ matches
		  ifEmpty: [
				  messages isEmpty
					  ifTrue: [ #(  ) ]
					  ifFalse: [ { messages last } ] ]
		  ifNotEmpty: [ matches ]
]
