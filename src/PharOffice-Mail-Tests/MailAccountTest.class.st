Class {
	#name : 'MailAccountTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailAccountTest >> sampleAccount [

	^ MailAccount new
		  name: 'Work';
		  email: 'me@here.org';
		  realName: 'Me';
		  incomingProtocol: #pop3;
		  incomingHost: 'pop.here.org';
		  incomingPort: 995;
		  incomingSecurity: #ssl;
		  incomingUser: 'me';
		  incomingPassword: 's3cret';
		  outgoingHost: 'smtp.here.org';
		  outgoingPort: 587;
		  outgoingSecurity: #starttls;
		  outgoingUser: 'me';
		  outgoingPassword: 's3cret';
		  yourself
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testBackendSelectionImap [

	| a |
	a := self sampleAccount
		     incomingProtocol: #imap;
		     yourself.
	self assert: (a backend isKindOf: ImapBackend)
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testBackendSelectionPop3 [

	self assert: (self sampleAccount backend isKindOf: Pop3Backend)
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testInboxCreatedOnce [

	| a |
	a := self sampleAccount.
	self assert: a inbox == a inbox.
	self assert: a inbox name equals: 'INBOX'
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testStatusAnnouncement [

	| a seen |
	a := self sampleAccount.
	seen := nil.
	a when: MailAccountStatusChanged send: #value: to: [ :ann | seen := ann status ].
	a announceStatus: 'Working' busy: true.
	self assert: seen equals: 'Working'
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testStonRoundTrip [

	| a b |
	a := self sampleAccount.
	b := MailAccount fromStonDictionary: a asStonDictionary.
	self assert: b name equals: 'Work'.
	self assert: b email equals: 'me@here.org'.
	self assert: b incomingPort equals: 995.
	self assert: b incomingSecurity equals: #ssl.
	self assert: b outgoingSecurity equals: #starttls
]

{ #category : 'as yet unclassified' }
MailAccountTest >> testStonTextRoundTrip [

	| a text b |
	a := self sampleAccount.
	text := STON toString: a asStonDictionary.
	b := MailAccount fromStonDictionary: (STON fromString: text).
	self assert: b incomingProtocol equals: #pop3.
	self assert: b outgoingPort equals: 587
]
