Class {
	#name : 'MailItemParsingTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailItemParsingTest >> rawMessage [

	^ String crlf join:
		  { 'From: Alice <alice@example.com>'. 'To: bob@example.com, carol@example.com'. 'Subject: Hi there'. 'Date: Mon, 27 Jul 2026 10:00:00 +0000'.
		  ''. 'Line one.'. 'Line two.' }
]

{ #category : 'as yet unclassified' }
MailItemParsingTest >> testBody [

	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: (item bodyText includesSubstring: 'Line one.').
	self assert: (item bodyText includesSubstring: 'Line two.')
]

{ #category : 'as yet unclassified' }
MailItemParsingTest >> testDisplayFallbacks [

	| item |
	item := MailItem fromRawSource: (String crlf join: { 'From: '. 'Subject: '. ''. 'body' }).
	self assert: item displaySubject equals: '(no subject)'.
	self assert: item displayFrom equals: '(unknown)'
]

{ #category : 'as yet unclassified' }
MailItemParsingTest >> testFrom [

	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: (item fromField includesSubstring: 'alice@example.com')
]

{ #category : 'as yet unclassified' }
MailItemParsingTest >> testSeenDefaultsFalse [

	self deny: (MailItem fromRawSource: self rawMessage) seen
]

{ #category : 'as yet unclassified' }
MailItemParsingTest >> testSubject [

	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: item subject equals: 'Hi there'
]
