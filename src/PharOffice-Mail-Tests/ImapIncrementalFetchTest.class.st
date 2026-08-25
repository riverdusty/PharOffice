Class {
	#name : 'ImapIncrementalFetchTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> account [

	^ MailAccount new
		  incomingProtocol: #imap;
		  incomingHost: 'h';
		  incomingPort: 993;
		  incomingUser: 'u';
		  incomingPassword: 'p';
		  yourself
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> backendFor: anAccount messages: aColl [

	| b |
	b := TestImapBackend on: anAccount.
	b fakeClient: (FakeImapClient new
			 messages: aColl;
			 yourself).
	^ b
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> fr: uid [

	^ IMAPFetchResult new
		  uid: uid;
		  flags: #(  );
		  rawData: 'From: a@b.c' , String crlf , 'Subject: msg ' , uid printString , String crlf , String crlf , 'body';
		  yourself
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> testFirstFetchLoadsAll [

	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	self assert: folder items size equals: 3
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> testNoDuplicateUids [

	| acc folder uids |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2) }) fetchInto: folder.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	uids := folder items collect: [ :i | i uid ].
	self assert: uids asSet size equals: uids size
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> testRefetchNoNewAddsNothing [

	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	"click again, nothing new on server (exercises the X:* quirk + dedup)"
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	self assert: folder items size equals: 3
]

{ #category : 'as yet unclassified' }
ImapIncrementalFetchTest >> testSecondFetchAddsOnlyNew [

	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3) }) fetchInto: folder.
	"server now has two more messages"
	(self backendFor: acc messages: {
			 (self fr: 1).
			 (self fr: 2).
			 (self fr: 3).
			 (self fr: 4).
			 (self fr: 5) }) fetchInto: folder.
	self assert: folder items size equals: 5.
	self assert: (folder items collect: [ :i | i uid ]) asSortedCollection asArray equals: #( 1 2 3 4 5 )
]
