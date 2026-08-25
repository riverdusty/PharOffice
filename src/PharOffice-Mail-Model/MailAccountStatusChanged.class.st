Class {
	#name : 'MailAccountStatusChanged',
	#superclass : 'MailAnnouncement',
	#instVars : [
		'status',
		'busy'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailAccountStatusChanged class >> account: anAccount status: aString busy: aBoolean [

	^ self new
		  account: anAccount;
		  status: aString;
		  busy: aBoolean;
		  yourself
]

{ #category : 'as yet unclassified' }
MailAccountStatusChanged >> busy [

	^ busy ifNil: [ false ]
]

{ #category : 'as yet unclassified' }
MailAccountStatusChanged >> busy: aBoolean [

	busy := aBoolean
]

{ #category : 'as yet unclassified' }
MailAccountStatusChanged >> status [

	^ status
]

{ #category : 'as yet unclassified' }
MailAccountStatusChanged >> status: aString [

	status := aString
]
