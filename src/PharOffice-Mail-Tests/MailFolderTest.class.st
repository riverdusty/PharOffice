Class {
	#name : 'MailFolderTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailFolderTest >> testAddItemSetsFolderBackpointer [

	| f item |
	f := MailFolder named: 'INBOX' account: nil.
	item := MailItem fromRawSource: 'From: a@b.c
Subject: 1

x'.
	f addItem: item.
	self assert: item folder == f
]

{ #category : 'as yet unclassified' }
MailFolderTest >> testDisplayNameShowsUnread [

	| f |
	f := MailFolder named: 'INBOX' account: nil.
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 1

x').
	self assert: (f displayName includesSubstring: '(1)')
]

{ #category : 'as yet unclassified' }
MailFolderTest >> testUnreadCount [

	| f |
	f := MailFolder named: 'INBOX' account: nil.
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 1

x').
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 2

y').
	self assert: f unreadCount equals: 2.
	f items first seen: true.
	self assert: f unreadCount equals: 1
]
