#!/usr/bin/env python3
"""Offline tests for incremental IMAP fetch (fake client, no network)."""
from genie import G

g = G()
TP = "PharOffice-Mail-Tests"

# fake in-memory IMAP server mailbox
g.klass("FakeImapClient", "Object", TP, ["messages", "selectedName"])
g.method("FakeImapClient", "messages: aColl\n\tmessages := aColl asOrderedCollection")
g.method("FakeImapClient", "select: aName\n\tselectedName := aName.\n\t^ messages size")
g.method("FakeImapClient", """fetch: aRange items: anItems
	| parts lo hi |
	parts := aRange substrings: ':'.
	lo := (parts first) asNumber.
	hi := (parts last) asNumber.
	^ (lo to: (hi min: messages size)) collect: [ :i | messages at: i ]""")
g.method("FakeImapClient", """uidFetch: aRange items: anItems
	| from matches |
	from := (aRange readStream upTo: $:) asNumber.
	matches := messages select: [ :m | m uid >= from ].
	"model the IMAP X:* quirk: if none qualify, the server returns the last message"
	^ matches ifEmpty: [ messages isEmpty ifTrue: [ #(  ) ] ifFalse: [ { messages last } ] ] ifNotEmpty: [ matches ]""")
g.method("FakeImapClient", "logout\n\t^ self")
g.method("FakeImapClient", "close\n\t^ self")

# backend that talks to the fake instead of the network
g.klass("TestImapBackend", "ImapBackend", TP, ["fakeClient"])
g.method("TestImapBackend", "fakeClient: aClient\n\tfakeClient := aClient")
g.method("TestImapBackend", "openClient\n\t^ fakeClient")

g.klass("ImapIncrementalFetchTest", "TestCase", TP)
g.method("ImapIncrementalFetchTest", """fr: uid
	^ IMAPFetchResult new
		uid: uid;
		flags: #(  );
		rawData: ('From: a@b.c' , String crlf , 'Subject: msg ' , uid printString , String crlf , String crlf , 'body');
		yourself""")
g.method("ImapIncrementalFetchTest", """account
	^ MailAccount new
		incomingProtocol: #imap; incomingHost: 'h'; incomingPort: 993;
		incomingUser: 'u'; incomingPassword: 'p'; yourself""")
g.method("ImapIncrementalFetchTest", """backendFor: anAccount messages: aColl
	| b |
	b := TestImapBackend on: anAccount.
	b fakeClient: (FakeImapClient new messages: aColl; yourself).
	^ b""")

g.method("ImapIncrementalFetchTest", """testFirstFetchLoadsAll
	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	self assert: folder items size equals: 3""")

g.method("ImapIncrementalFetchTest", """testSecondFetchAddsOnlyNew
	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	"server now has two more messages"
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3. self fr: 4. self fr: 5 }) fetchInto: folder.
	self assert: folder items size equals: 5.
	self assert: ((folder items collect: [ :i | i uid ]) asSortedCollection asArray) equals: #( 1 2 3 4 5 )""")

g.method("ImapIncrementalFetchTest", """testRefetchNoNewAddsNothing
	| acc folder |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	"click again, nothing new on server (exercises the X:* quirk + dedup)"
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	self assert: folder items size equals: 3""")

g.method("ImapIncrementalFetchTest", """testNoDuplicateUids
	| acc folder uids |
	acc := self account.
	folder := acc ensureFolderNamed: 'INBOX'.
	(self backendFor: acc messages: { self fr: 1. self fr: 2 }) fetchInto: folder.
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	(self backendFor: acc messages: { self fr: 1. self fr: 2. self fr: 3 }) fetchInto: folder.
	uids := folder items collect: [ :i | i uid ].
	self assert: uids asSet size equals: uids size""")

g.report()
